CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.page_views (
    event_id        TEXT PRIMARY KEY,
    event_type      TEXT NOT NULL,
    user_id         TEXT NOT NULL,
    session_id      TEXT NOT NULL,
    product_id      TEXT NOT NULL,
    category        TEXT NOT NULL,
    ts              TIMESTAMPTZ NOT NULL,
    page            TEXT NOT NULL,
    _ingest_ts      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    _topic          TEXT NOT NULL,
    _partition      INT NOT NULL,
    _offset         BIGINT NOT NULL
);

CREATE TABLE IF NOT EXISTS raw.cart_events (
    event_id        TEXT PRIMARY KEY,
    event_type      TEXT NOT NULL,
    user_id         TEXT NOT NULL,
    session_id      TEXT NOT NULL,
    product_id      TEXT NOT NULL,
    category        TEXT NOT NULL,
    quantity        INT NOT NULL,
    unit_price      NUMERIC(12, 2) NOT NULL,
    ts              TIMESTAMPTZ NOT NULL,
    _ingest_ts      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    _topic          TEXT NOT NULL,
    _partition      INT NOT NULL,
    _offset         BIGINT NOT NULL
);

CREATE TABLE IF NOT EXISTS raw.orders (
    event_id        TEXT PRIMARY KEY,
    event_type      TEXT NOT NULL,
    user_id         TEXT NOT NULL,
    session_id      TEXT NOT NULL,
    order_id        TEXT NOT NULL,
    product_id      TEXT NOT NULL,
    category        TEXT NOT NULL,
    quantity        INT NOT NULL,
    amount          NUMERIC(12, 2) NOT NULL,
    currency        TEXT NOT NULL,
    ts              TIMESTAMPTZ NOT NULL,
    _ingest_ts      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    _topic          TEXT NOT NULL,
    _partition      INT NOT NULL,
    _offset         BIGINT NOT NULL
);

CREATE TABLE IF NOT EXISTS raw.quarantine (
    quarantine_id   BIGSERIAL PRIMARY KEY,
    event_id        TEXT,
    event_type      TEXT,
    raw_payload     TEXT NOT NULL,
    error_reason    TEXT NOT NULL,
    _ingest_ts      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    _topic          TEXT,
    _partition      INT,
    _offset         BIGINT
);
