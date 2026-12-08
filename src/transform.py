"""Transform step (the T in ETL).

Turns the nested JSON from the source into a flat list of rows — one row per
coin — ready to be stored in a table. It also stamps each row with the moment
WE ingested it. That lets us tell two different times apart: when the price was
true at the source (source_updated_at) versus when our pipeline saw it
(ingested_at). Confusing those two is a classic data-engineering mistake.
"""
from __future__ import annotations

from datetime import datetime, timezone


def transform(raw: dict) -> list[dict]:
    """Flatten the raw API payload into one tidy row per coin."""
    # One ingestion timestamp for the whole batch, in UTC. Storing time in UTC
    # (not local time) is the norm: it is unambiguous across machines and zones.
    ingested_at = datetime.now(timezone.utc).isoformat()

    rows: list[dict] = []
    for coin_id, fields in raw.items():
        rows.append(
            {
                "coin_id": coin_id,
                "price_usd": fields["usd"],
                "market_cap_usd": fields["usd_market_cap"],
                "vol_24h_usd": fields["usd_24h_vol"],
                "change_24h_pct": fields["usd_24h_change"],
                "source_updated_at": fields["last_updated_at"],
                "ingested_at": ingested_at, 
            }
        )
    return rows


if __name__ == "__main__":
    # Chain extract -> transform so we can inspect the shaped rows.
    import json

    from extract import fetch_prices

    print(json.dumps(transform(fetch_prices()), indent=2))
