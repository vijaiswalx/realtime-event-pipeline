# Known limitations

Scope notes for this implementation.

## Streaming / Kafka

- Local single-node Redpanda (not HA)
- At-least-once end-to-end — idempotent producer + `event_id` keys; **not** exactly-once
- Live producer samples funnel events independently (not a strict multi-step session replay)
- No event-time watermarks / late-data handling in Spark yet (micro-batch drain)

## Warehouse

- Default local path uses **DuckDB + seeds**
- Postgres + Spark is available via Docker Compose
- Snowflake is the documented production target; not connected in this repo

## Analytics / BI

- Seed dataset covers a short sample window (~3 days) unless regenerated or the live pipeline is run
- Repo ships Power BI CSVs + an HTML demo report; a `.pbix` can be built from the CSVs
- Conversion rate uses **session** grain (not user grain) — see `docs/metrics.md`

## Ops

- No alerting / on-call integration
- Checkpoint reset + truncate required for clean Spark re-runs
- CI is not included in this repository yet
