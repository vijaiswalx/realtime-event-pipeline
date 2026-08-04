# Known limitations

Be honest in interviews — claim only what this repo wires.

## Streaming / Kafka

- Local single-node Redpanda (not HA); Docker path needs RAM
- At-least-once end-to-end — idempotent producer + `event_id` keys; **not** exactly-once
- Live producer samples funnel events independently (not a strict multi-step session replay)
- No event-time watermarks / late-data handling in Spark yet (micro-batch drain)

## Warehouse

- Default demo uses **DuckDB + seeds** (low RAM)
- Postgres + Spark is optional full stack
- **Snowflake is documented as production target only** — not connected

## Analytics / BI

- Demo window is small seed data (~3 days) unless you regenerate / run the live pipeline
- Power BI `.pbix` may be built locally; repo ships CSVs + HTML demo report as evidence
- Conversion rate uses **session** grain (not user grain) — see `docs/metrics.md`

## Ops

- No alerting / on-call integration
- Checkpoint reset + truncate required for clean Spark re-demos
- CI not required for this portfolio slice
