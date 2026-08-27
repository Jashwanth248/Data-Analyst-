# GCP Production Mapping

The local implementation uses DuckDB so the analytical workflow is reproducible. The same logical layers map directly to a GCP deployment.

1. **Pub/Sub** receives flight-status events.
2. **Dataflow** validates, normalizes, deduplicates, and routes malformed events to a dead-letter stream.
3. **BigQuery** stores event-grain operations data in partitioned and clustered tables.
4. **dbt or Dataform** builds staging models, governed metrics, and analytical marts.
5. **Looker, Power BI, Tableau, or Looker Studio** consumes only curated datasets.
6. Monitoring covers freshness, failed records, duplicate IDs, late events, and abnormal metric changes.

`bigquery_marts.sql` contains BigQuery-native examples of the same KPI logic used locally.
