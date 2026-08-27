# Interview Guide

## 30-second explanation

> I built an airline operations analytics platform that takes flight-level events, validates and models them into an analytical warehouse, calculates operational KPIs in SQL, and serves them through an interactive dashboard. I also built a near-real-time simulator for incremental ingestion. The local version uses DuckDB so anyone can run it, and I documented how to productionize it on GCP with Pub/Sub, Dataflow, and BigQuery.

## What to emphasize

**Business thinking:** I started from stakeholder decisions rather than charts: on-time performance, cancellations, severe delay, route impact, and airport disruption.

**SQL:** The project uses fact/dimension modeling and reusable marts rather than one-off notebook queries.

**Data quality:** The pipeline checks uniqueness, nulls, airport-code format, schedule ordering, and delay ranges before loading.

**Real-time design:** The simulator produces event batches incrementally; the production design maps the same event model to Pub/Sub/Dataflow/BigQuery.

## Resume bullets

- Built an end-to-end airline operations analytics platform using Python, SQL, DuckDB, Streamlit, and Plotly, modeling flight-level events into reusable KPI marts for on-time performance, cancellations, severe delays, route impact, and airport operations.
- Developed a near-real-time event pipeline with automated data-quality validation and incremental warehouse refresh; designed a production GCP architecture using Pub/Sub, Dataflow, partitioned/clustered BigQuery tables, and BI consumption.
- Created an interactive operations dashboard with date/carrier filtering, KPI scorecards, delay-driver analysis, airport/route rankings, and hourly trend analysis, backed by automated CI tests.
