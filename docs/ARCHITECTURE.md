# Architecture

## Local portfolio architecture

DuckDB makes the repository runnable without cloud credentials. The layers are:

1. airport reference dimension,
2. Python event generation / ingestion,
3. validation,
4. event-grain `fact_flights`,
5. reusable SQL marts,
6. Streamlit presentation.

## Production GCP architecture

```text
Flight status / operations events
            ↓
         Pub/Sub
            ↓
   Dataflow streaming pipeline
            ↓
   BigQuery partitioned fact table
            ↓
 scheduled SQL / Dataform/dbt
            ↓
 curated KPI marts
            ↓
        Looker / BI
```

### BigQuery recommendations

Partition `fact_flights` by flight/event date and cluster by `origin`, `destination`, and `carrier`. Most analyst queries filter by date and aggregate by airport or carrier, so partition pruning controls scan cost while clustering improves common route and airport slices.

### Streaming considerations

- use flight/event IDs for idempotency,
- preserve event time and ingestion time separately,
- route malformed events to a dead-letter topic,
- monitor freshness, duplicates, and late-arriving records,
- recompute recent partitions for flight-status updates.

### Production data quality

Monitor duplicate IDs, unknown IATA codes, impossible timestamps, negative distance, cancelled flights with actual-arrival values, stream freshness, and abnormal changes in cancellation/delay rates.

### Security

Keep credentials in Secret Manager, use least-privilege service accounts, never commit service-account JSON, and apply authorized views or row-level controls where appropriate.
