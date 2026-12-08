"""Pipeline orchestrator.

One entry point that runs the stages in the right order: Extract -> Transform
-> Load. That sequencing is the whole job of an orchestrator. Later we will
add a data-quality gate between Transform and Load, and schedule this file to
run on a timer with cron.
"""
from __future__ import annotations

from extract import fetch_prices
from load import load
from transform import transform


def run() -> None:
    raw = fetch_prices()
    rows = transform(raw)
    inserted = load(rows)
    print(f"Pipeline run complete: {len(rows)} rows processed, {inserted} new.")


if __name__ == "__main__":
    run()
