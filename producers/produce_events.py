#!/usr/bin/env python3
"""Simulate commerce events into Kafka topics.

Usage:
  python producers/produce_events.py
  python producers/produce_events.py --rate 10 --duration 30
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import signal
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from confluent_kafka import Producer
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from producers.catalog import NUM_USERS, PRODUCTS  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("produce_events")
_shutdown = False


def _handle_signal(signum, _frame) -> None:
    global _shutdown
    log.info("shutdown signal received (%s)", signum)
    _shutdown = True


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_config(args: argparse.Namespace) -> dict:
    load_dotenv(ROOT / ".env")
    return {
        "bootstrap": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"),
        "topics": {
            "page_view": os.getenv("TOPIC_PAGE_VIEW", "events.page_view"),
            "add_to_cart": os.getenv("TOPIC_ADD_TO_CART", "events.add_to_cart"),
            "order": os.getenv("TOPIC_ORDER", "events.order"),
        },
        "rate": args.rate if args.rate is not None else float(os.getenv("PRODUCER_EVENTS_PER_SEC", "5")),
        "duration": args.duration if args.duration is not None else int(os.getenv("PRODUCER_DURATION_SEC", "60")),
        "seed": args.seed if args.seed is not None else int(os.getenv("PRODUCER_SEED", "42")),
    }


def make_session_id(rng: random.Random) -> str:
    return f"sess_{uuid.UUID(int=rng.getrandbits(128)).hex[:8]}"


def make_user_id(rng: random.Random) -> str:
    return f"user_{rng.randint(1, NUM_USERS):05d}"


def build_page_view(rng: random.Random, user_id: str, session_id: str, product: dict) -> dict:
    return {
        "event_id": str(uuid.uuid4()),
        "event_type": "page_view",
        "user_id": user_id,
        "session_id": session_id,
        "product_id": product["product_id"],
        "category": product["category"],
        "ts": utc_now_iso(),
        "page": f"/p/{product['product_id']}",
    }


def build_add_to_cart(rng: random.Random, user_id: str, session_id: str, product: dict) -> dict:
    return {
        "event_id": str(uuid.uuid4()),
        "event_type": "add_to_cart",
        "user_id": user_id,
        "session_id": session_id,
        "product_id": product["product_id"],
        "category": product["category"],
        "quantity": rng.randint(1, 3),
        "unit_price": product["unit_price"],
        "ts": utc_now_iso(),
    }


def build_order(rng: random.Random, user_id: str, session_id: str, product: dict, quantity: int) -> dict:
    return {
        "event_id": str(uuid.uuid4()),
        "event_type": "order",
        "user_id": user_id,
        "session_id": session_id,
        "order_id": f"ord_{uuid.uuid4().hex[:8]}",
        "product_id": product["product_id"],
        "category": product["category"],
        "quantity": quantity,
        "amount": round(product["unit_price"] * quantity, 2),
        "currency": "USD",
        "ts": utc_now_iso(),
    }


def next_event(rng: random.Random) -> tuple[str, dict]:
    user_id = make_user_id(rng)
    session_id = make_session_id(rng)
    product = rng.choice(PRODUCTS)
    roll = rng.random()
    if roll < 0.70:
        return "page_view", build_page_view(rng, user_id, session_id, product)
    if roll < 0.90:
        return "add_to_cart", build_add_to_cart(rng, user_id, session_id, product)
    return "order", build_order(rng, user_id, session_id, product, rng.randint(1, 3))


def delivery_report(err, msg) -> None:
    if err is not None:
        log.error("delivery failed: %s", err)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Produce commerce events to Kafka")
    p.add_argument("--rate", type=float, default=None)
    p.add_argument("--duration", type=int, default=None)
    p.add_argument("--seed", type=int, default=None)
    return p.parse_args()


def main() -> int:
    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)
    args = parse_args()
    cfg = load_config(args)
    rng = random.Random(cfg["seed"])
    producer = Producer(
        {
            "bootstrap.servers": cfg["bootstrap"],
            "acks": "all",
            "enable.idempotence": True,
            "linger.ms": 20,
            "compression.type": "lz4",
        }
    )
    log.info(
        "starting producer bootstrap=%s rate=%s/s duration=%ss seed=%s",
        cfg["bootstrap"],
        cfg["rate"],
        cfg["duration"],
        cfg["seed"],
    )
    interval = 1.0 / cfg["rate"] if cfg["rate"] > 0 else 0.0
    started = time.monotonic()
    sent = {"page_view": 0, "add_to_cart": 0, "order": 0}
    try:
        while not _shutdown:
            if cfg["duration"] > 0 and (time.monotonic() - started) >= cfg["duration"]:
                break
            event_type, payload = next_event(rng)
            producer.produce(
                topic=cfg["topics"][event_type],
                key=payload["user_id"].encode("utf-8"),
                value=json.dumps(payload).encode("utf-8"),
                on_delivery=delivery_report,
            )
            producer.poll(0)
            sent[event_type] += 1
            if sum(sent.values()) % 25 == 0:
                log.info("progress sent=%s", sent)
            if interval:
                time.sleep(interval)
    finally:
        producer.flush(30)
    log.info("done totals=%s", sent)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
