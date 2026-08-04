#!/usr/bin/env python3
"""PySpark micro-batch: Kafka → validate → Postgres RAW (+ quarantine).

  python spark/consume_to_raw.py --mode once --reset-checkpoint
  python spark/consume_to_raw.py --mode streaming --interval 10

Requires Docker Compose (Postgres + Redpanda). For local analytics without Docker, use dbt DuckDB seeds.
"""
from __future__ import annotations

import argparse, logging, os, shutil
from pathlib import Path
from dotenv import load_dotenv
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql import types as T

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
log = logging.getLogger("consume_to_raw")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

SPARK_VERSION = "3.5.1"
PACKAGES = (
    f"org.apache.spark:spark-sql-kafka-0-10_2.12:{SPARK_VERSION},"
    "org.postgresql:postgresql:42.7.3"
)

PAGE_VIEW_SCHEMA = T.StructType([
    T.StructField("event_id", T.StringType()), T.StructField("event_type", T.StringType()),
    T.StructField("user_id", T.StringType()), T.StructField("session_id", T.StringType()),
    T.StructField("product_id", T.StringType()), T.StructField("category", T.StringType()),
    T.StructField("ts", T.StringType()), T.StructField("page", T.StringType()),
])
CART_SCHEMA = T.StructType([
    T.StructField("event_id", T.StringType()), T.StructField("event_type", T.StringType()),
    T.StructField("user_id", T.StringType()), T.StructField("session_id", T.StringType()),
    T.StructField("product_id", T.StringType()), T.StructField("category", T.StringType()),
    T.StructField("quantity", T.IntegerType()), T.StructField("unit_price", T.DoubleType()),
    T.StructField("ts", T.StringType()),
])
ORDER_SCHEMA = T.StructType([
    T.StructField("event_id", T.StringType()), T.StructField("event_type", T.StringType()),
    T.StructField("user_id", T.StringType()), T.StructField("session_id", T.StringType()),
    T.StructField("order_id", T.StringType()), T.StructField("product_id", T.StringType()),
    T.StructField("category", T.StringType()), T.StructField("quantity", T.IntegerType()),
    T.StructField("amount", T.DoubleType()), T.StructField("currency", T.StringType()),
    T.StructField("ts", T.StringType()),
])


def env(name: str, default: str | None = None) -> str:
    v = os.getenv(name, default)
    if v is None:
        raise SystemExit(f"missing env: {name}")
    return v


def jdbc_url() -> str:
    return f"jdbc:postgresql://{env('WAREHOUSE_HOST','localhost')}:{env('WAREHOUSE_PORT','5432')}/{env('WAREHOUSE_DB','event_analytics')}"


def write_jdbc(df: DataFrame, table: str) -> None:
    if df.rdd.isEmpty():
        return
    (df.write.format("jdbc").option("url", jdbc_url())
     .option("dbtable", table)
     .option("user", env("WAREHOUSE_USER", "rtp"))
     .option("password", env("WAREHOUSE_PASSWORD", "rtp"))
     .option("driver", "org.postgresql.Driver").mode("append").save())


def quarantine(df: DataFrame, reason: str) -> DataFrame:
    return df.select(
        F.col("event_id"), F.col("event_type"), F.col("raw_payload"),
        F.lit(reason).alias("error_reason"), F.current_timestamp().alias("_ingest_ts"),
        F.col("_topic"), F.col("_partition"), F.col("_offset"),
    )


def process_batch(batch_df: DataFrame, batch_id: int) -> None:
    if batch_df.rdd.isEmpty():
        log.info("batch=%s empty", batch_id); return
    log.info("batch=%s rows=%s", batch_id, batch_df.count())
    base = batch_df.select(
        F.col("topic").alias("_topic"), F.col("partition").alias("_partition"),
        F.col("offset").alias("_offset"), F.col("value").cast("string").alias("raw_payload"),
    )
    q_frames: list[DataFrame] = []
    topic_schema = {
        env("TOPIC_PAGE_VIEW", "events.page_view"): ("page_view", PAGE_VIEW_SCHEMA,
            ["event_id","user_id","session_id","product_id","category","ts","page"]),
        env("TOPIC_ADD_TO_CART", "events.add_to_cart"): ("add_to_cart", CART_SCHEMA,
            ["event_id","user_id","session_id","product_id","category","ts"]),
        env("TOPIC_ORDER", "events.order"): ("order", ORDER_SCHEMA,
            ["event_id","user_id","session_id","order_id","product_id","category","ts","currency"]),
    }
    outs = {}
    for topic, (etype, schema, required) in topic_schema.items():
        part = base.filter(F.col("_topic") == topic)
        if part.rdd.isEmpty():
            outs[etype] = None; continue
        parsed = part.withColumn("data", F.from_json("raw_payload", schema))
        bad = parsed.filter(F.col("data").isNull()).withColumn("event_id", F.lit(None).cast("string")).withColumn("event_type", F.lit(etype))
        if not bad.rdd.isEmpty():
            q_frames.append(quarantine(bad, f"schema_mismatch:{etype}"))
        flat = parsed.filter(F.col("data").isNotNull()).select("raw_payload","_topic","_partition","_offset","data.*")
        wrong = flat.filter((F.col("event_type").isNull()) | (F.col("event_type") != etype))
        if not wrong.rdd.isEmpty():
            q_frames.append(quarantine(wrong.select("event_id","event_type","raw_payload","_topic","_partition","_offset"), f"event_type_mismatch:{etype}"))
        ok = flat.filter(F.col("event_type") == etype)
        for c in required:
            miss = ok.filter(F.col(c).isNull() | (F.col(c).cast("string") == ""))
            if not miss.rdd.isEmpty():
                q_frames.append(quarantine(miss.select("event_id","event_type","raw_payload","_topic","_partition","_offset"), f"null_or_empty:{c}"))
                ok = ok.filter(F.col(c).isNotNull() & (F.col(c).cast("string") != ""))
        if etype == "add_to_cart":
            badq = ok.filter((F.col("quantity").isNull()) | (F.col("quantity") < 1) | (F.col("unit_price").isNull()) | (F.col("unit_price") < 0))
            if not badq.rdd.isEmpty():
                q_frames.append(quarantine(badq.select("event_id","event_type","raw_payload","_topic","_partition","_offset"), "invalid_cart_numeric"))
                ok = ok.filter((F.col("quantity") >= 1) & (F.col("unit_price") >= 0))
        if etype == "order":
            bado = ok.filter((F.col("quantity").isNull()) | (F.col("quantity") < 1) | (F.col("amount").isNull()) | (F.col("amount") < 0))
            if not bado.rdd.isEmpty():
                q_frames.append(quarantine(bado.select("event_id","event_type","raw_payload","_topic","_partition","_offset"), "invalid_order_numeric"))
                ok = ok.filter((F.col("quantity") >= 1) & (F.col("amount") >= 0))
        outs[etype] = ok

    ingest = F.current_timestamp()
    if outs.get("page_view") is not None:
        write_jdbc(outs["page_view"].select(
            "event_id","event_type","user_id","session_id","product_id","category",
            F.to_timestamp("ts").alias("ts"),"page", ingest.alias("_ingest_ts"),
            "_topic","_partition","_offset").filter(F.col("ts").isNotNull()).dropDuplicates(["event_id"]), "raw.page_views")
    if outs.get("add_to_cart") is not None:
        write_jdbc(outs["add_to_cart"].select(
            "event_id","event_type","user_id","session_id","product_id","category","quantity",
            F.col("unit_price").cast("decimal(12,2)").alias("unit_price"),
            F.to_timestamp("ts").alias("ts"), ingest.alias("_ingest_ts"),
            "_topic","_partition","_offset").filter(F.col("ts").isNotNull()).dropDuplicates(["event_id"]), "raw.cart_events")
    if outs.get("order") is not None:
        write_jdbc(outs["order"].select(
            "event_id","event_type","user_id","session_id","order_id","product_id","category","quantity",
            F.col("amount").cast("decimal(12,2)").alias("amount"),"currency",
            F.to_timestamp("ts").alias("ts"), ingest.alias("_ingest_ts"),
            "_topic","_partition","_offset").filter(F.col("ts").isNotNull()).dropDuplicates(["event_id"]), "raw.orders")
    if q_frames:
        q_all = q_frames[0]
        for f in q_frames[1:]:
            q_all = q_all.unionByName(f, allowMissingColumns=True)
        write_jdbc(q_all.select("event_id","event_type","raw_payload","error_reason","_ingest_ts","_topic","_partition","_offset"), "raw.quarantine")
        path = ROOT / "data" / "quarantine" / f"batch_{batch_id}"
        path.parent.mkdir(parents=True, exist_ok=True)
        q_all.write.mode("overwrite").json(str(path))
    log.info("batch=%s done quarantine_groups=%s", batch_id, len(q_frames))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["once","streaming"], default="once")
    p.add_argument("--interval", type=int, default=10)
    p.add_argument("--starting-offsets", default=os.getenv("SPARK_STARTING_OFFSETS","earliest"))
    p.add_argument("--reset-checkpoint", action="store_true")
    args = p.parse_args()
    checkpoint = ROOT / "data" / "checkpoints" / "consume_to_raw"
    if args.reset_checkpoint and checkpoint.exists():
        shutil.rmtree(checkpoint)
    spark = (SparkSession.builder.appName("rtp-consume-to-raw").master("local[*]")
             .config("spark.jars.packages", PACKAGES)
             .config("spark.sql.shuffle.partitions","4")
             .config("spark.sql.session.timeZone","UTC")
             .config("spark.ui.enabled","false").getOrCreate())
    spark.sparkContext.setLogLevel("WARN")
    topics = ",".join([
        env("TOPIC_PAGE_VIEW","events.page_view"),
        env("TOPIC_ADD_TO_CART","events.add_to_cart"),
        env("TOPIC_ORDER","events.order"),
    ])
    raw = (spark.readStream.format("kafka")
           .option("kafka.bootstrap.servers", env("KAFKA_BOOTSTRAP_SERVERS","localhost:9092"))
           .option("subscribe", topics)
           .option("startingOffsets", args.starting_offsets)
           .option("failOnDataLoss","false").load())
    q = raw.writeStream.foreachBatch(process_batch).option("checkpointLocation", str(checkpoint))
    q = q.trigger(availableNow=True) if args.mode == "once" else q.trigger(processingTime=f"{args.interval} seconds")
    q.start().awaitTermination()
    spark.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
