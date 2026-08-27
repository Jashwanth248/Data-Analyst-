# Architecture

## Local analytical environment

The local stack is intentionally runnable without cloud credentials while preserving production-style separation of concerns.

```text
simulated operational events
        ↓
Python ingestion + contract validation
        ↓
DuckDB raw/event-grain warehouse
        ↓
dbt staging
        ↓
dbt marts / governed metrics
        ↓
Streamlit + BI exports
```

DuckDB acts as the local OLAP warehouse. dbt provides model dependency management, reusable SQL transformations, tests, and documentation. The dashboard consumes curated data rather than embedding all business logic in visualization code.

## Production GCP mapping

```text
flight-status / operations source
        ↓
Google Pub/Sub
        ↓
Dataflow streaming pipeline
        ├── validation
        ├── normalization
        └── dead-letter output
        ↓
BigQuery event-grain fact table
        ↓
dbt / Dataform transformation layer
        ↓
partitioned analytical marts
        ↓
Looker / Power BI / Tableau
```

### Warehouse design

For BigQuery, partition the flight fact table by operational/event date and cluster by commonly filtered dimensions such as carrier, origin, and destination. Keep the event grain intact and derive reusable marts rather than storing dashboard-specific aggregates in the raw layer.

### Streaming design

- retain event time and ingestion time separately,
- use stable flight/event identifiers for idempotent processing,
- allow late-arriving status updates,
- dead-letter malformed records,
- monitor duplicate rates and freshness,
- rebuild recent partitions when operational records change.

### Governance

Metric definitions are kept in the transformation layer and documented in `docs/METRICS.md`. Data contract rules are documented in `docs/DATA_CONTRACT.md`. CI runs Python tests, warehouse quality checks, and dbt model tests before changes are considered healthy.

### Security

Production credentials belong in Secret Manager or workload identity, not in the repository. Service accounts should be scoped to the minimum required Pub/Sub, Dataflow, GCS, and BigQuery permissions.
