# GCP Production Extension

The portfolio project runs locally by default. This folder shows how the same logical model maps to Google Cloud.

## Suggested deployment

1. Publish flight-status events to **Pub/Sub**.
2. Validate and normalize with **Dataflow**.
3. Write event-grain records to a date-partitioned **BigQuery** fact table.
4. Build scheduled marts with `bigquery_marts.sql`.
5. Connect Looker Studio / Looker to curated marts.
6. Monitor freshness, failed records, duplicate IDs, and late events.

The original learning material included Bigtable/Dataflow/BigQuery exercises. This project keeps the useful cloud-data concepts while presenting them as a coherent airline-operations business problem.
