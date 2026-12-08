"""Extract step (the E in ETL).

Its only job is to talk to the data source — the CoinGecko public API — and
return the raw response untouched. It does NOT clean, reshape or store
anything. Keeping each stage independent is what makes a pipeline debuggable:
if numbers look wrong later, you can run this file alone and see exactly what
the source actually sent.
"""
from __future__ import annotations

import requests

# Public CoinGecko endpoint. No API key required on the free tier.
API_URL = "https://api.coingecko.com/api/v3/simple/price"

# The coins we track. CoinGecko identifies coins by these string ids,
# not by their ticker symbol (e.g. "bitcoin", not "BTC").
COIN_IDS = ["bitcoin", "ethereum", "solana", "cardano"]


def fetch_prices(coin_ids: list[str] = COIN_IDS) -> dict:
    """Call the API and return the raw JSON as a Python dict.

    Raises on any HTTP or network error so the pipeline stops loudly
    instead of silently saving half-broken data.
    """
    params = {
        "ids": ",".join(coin_ids),
        "vs_currencies": "usd",
        "include_market_cap": "true",
        "include_24hr_vol": "true",
        "include_24hr_change": "true",
        "include_last_updated_at": "true",
    }
    response = requests.get(API_URL, params=params, timeout=10)
    response.raise_for_status()  # turn a 4xx/5xx HTTP status into an exception
    return response.json()


if __name__ == "__main__":
    # Running this file directly lets us eyeball the raw source data.
    import json

    data = fetch_prices()
    print(json.dumps(data, indent=2))
