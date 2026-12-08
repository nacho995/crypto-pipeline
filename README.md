# crypto-pipeline

A small, honest ETL pipeline that pulls live cryptocurrency prices from the
public CoinGecko API and loads them idempotently into a local SQLite database.
Built to practise data-engineering fundamentals end to end.

## What it does

Extract → Transform → Load, one stage per file, run by a single orchestrator:

- **`src/extract.py`** — calls the CoinGecko `simple/price` endpoint (no API key
  needed) for Bitcoin, Ethereum, Solana and Cardano, and returns the raw JSON
  untouched.
- **`src/transform.py`** — flattens the nested JSON into one tidy row per coin and
  stamps each row with the UTC ingestion time, kept separate from the source's
  own `last_updated_at`.
- **`src/load.py`** — writes the rows into SQLite with parameterised queries, a
  `UNIQUE (coin_id, source_updated_at)` constraint and `INSERT OR IGNORE`, so
  re-running never duplicates a reading — only genuinely new readings are stored
  (incremental load).
- **`src/pipeline.py`** — the orchestrator that runs Extract → Transform → Load in
  order.

## Data-engineering ideas it demonstrates

- Separation of concerns — each ETL stage is independently runnable and debuggable.
- Idempotent / incremental loading via a natural key + `INSERT OR IGNORE`.
- Source time vs ingestion time (`source_updated_at` vs `ingested_at`, in UTC).
- SQL-injection-safe writes with named placeholders.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/pipeline.py
```

The database is written to `data/crypto.db` (git-ignored — it is generated data).

## Stack

Python · requests · SQLite
