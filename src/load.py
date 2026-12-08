"""Load step (the L in ETL).

Stores the clean rows in a local SQLite database (a single file, no server to
install). The important idea here is IDEMPOTENCY: running the pipeline twice
must NOT create duplicate rows. We get that from two things working together:

  1. a UNIQUE constraint on (coin_id, source_updated_at) — "the same coin at
     the same source timestamp is the same reading, store it once";
  2. INSERT OR IGNORE — a second insert of a reading we already have is
     silently skipped instead of duplicated.

A new reading (a newer source_updated_at) is a genuinely new row and IS stored.
That combination — skip repeats, keep what is new — is an incremental load.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

# The database lives under data/. Path(__file__) makes this work no matter the
# current working directory you run the pipeline from.
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "crypto.db"

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS prices (
    coin_id           TEXT    NOT NULL,
    price_usd         REAL    NOT NULL,
    market_cap_usd    REAL,
    vol_24h_usd       REAL,
    change_24h_pct    REAL,
    source_updated_at INTEGER NOT NULL,
    ingested_at       TEXT    NOT NULL,
    UNIQUE (coin_id, source_updated_at)
);
"""

INSERT_ROW = """
INSERT OR IGNORE INTO prices
    (coin_id, price_usd, market_cap_usd, vol_24h_usd,
     change_24h_pct, source_updated_at, ingested_at)
VALUES
    (:coin_id, :price_usd, :market_cap_usd, :vol_24h_usd,
     :change_24h_pct, :source_updated_at, :ingested_at);
"""


def load(rows: list[dict]) -> int:
    """Insert rows idempotently. Returns how many rows were actually new.

    Using named placeholders (:coin_id, ...) instead of string formatting is
    not optional: it is the defence against SQL injection and the only safe
    way to pass values into a query.
    """
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(CREATE_TABLE)
        before = conn.total_changes
        conn.executemany(INSERT_ROW, rows)
        inserted = conn.total_changes - before
    return inserted


if __name__ == "__main__":
    from extract import fetch_prices
    from transform import transform

    n = load(transform(fetch_prices()))
    print(f"Rows inserted: {n}")
