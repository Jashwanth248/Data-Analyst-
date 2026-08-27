# Analytics Runbook

## Build the warehouse

```bash
python -m src.airline_ops.pipeline --days 30 --flights-per-day 900
```

## Validate data

```bash
python -m src.airline_ops.quality
```

## Build and test dbt models

```bash
dbt --project-dir dbt --profiles-dir dbt build
```

## Start the dashboard

```bash
streamlit run dashboard/app.py
```

## Start real-time events

```bash
python -m src.airline_ops.realtime --interval 2 --batch-size 12
```

## Export analyst-facing datasets

```bash
python scripts/export_bi.py
```

## Failure handling

1. If warehouse quality fails, stop downstream refresh and inspect the failing check.
2. If the dashboard has no data, rebuild the warehouse and verify `data/warehouse.duckdb` exists.
3. If dbt tests fail, inspect the failing model/test before publishing refreshed marts.
4. For streaming deployments, keep malformed events outside curated tables and preserve validation reasons.
5. Reprocess recent date partitions when late flight-status updates arrive.
