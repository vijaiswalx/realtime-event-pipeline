#!/usr/bin/env python3
"""Peek messages from a Kafka topic (debug / demo)."""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from confluent_kafka import Consumer, KafkaException
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Peek Kafka topic messages")
    p.add_argument("--topic", required=True)
    p.add_argument("--max", type=int, default=10)
    p.add_argument("--from-beginning", action="store_true")
    p.add_argument("--timeout", type=float, default=10.0)
    return p.parse_args()


def main() -> int:
    load_dotenv(ROOT / ".env")
    args = parse_args()
    bootstrap = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    consumer = Consumer(
        {
            "bootstrap.servers": bootstrap,
            "group.id": f"peek-{args.topic.replace('.', '-')}",
            "auto.offset.reset": "earliest" if args.from_beginning else "latest",
            "enable.auto.commit": False,
        }
    )
    consumer.subscribe([args.topic])
    print(f"peeking topic={args.topic} bootstrap={bootstrap} max={args.max}", flush=True)
    seen = 0
    idle_started = None
    try:
        while seen < args.max:
            msg = consumer.poll(1.0)
            if msg is None:
                if idle_started is None:
                    idle_started = time.monotonic()
                elif time.monotonic() - idle_started >= args.timeout:
                    print("timeout waiting for messages", flush=True)
                    break
                continue
            idle_started = None
            if msg.error():
                raise KafkaException(msg.error())
            key = msg.key().decode("utf-8") if msg.key() else None
            try:
                body = json.dumps(json.loads(msg.value().decode("utf-8")), indent=2)
            except Exception:
                body = msg.value().decode("utf-8", errors="replace")
            print(f"\n--- {msg.topic()}[{msg.partition()}]@{msg.offset()} key={key} ---", flush=True)
            print(body, flush=True)
            seen += 1
    finally:
        consumer.close()
    print(f"\nprinted {seen} message(s)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
