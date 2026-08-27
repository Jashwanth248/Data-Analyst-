# Airline Operations Command Center

A portfolio-grade **Data Analyst / Analytics Engineering** project that turns airline operations data into decision-ready KPIs, SQL marts, anomaly alerts, and a near-real-time dashboard.

This repository demonstrates SQL analytics, Python/pandas data preparation, DuckDB, KPI design, data-quality checks, near-real-time processing, Streamlit/Plotly dashboards, CI, and a production GCP design.

## Business scenario

An airline operations team needs one place to answer:

1. Are flights operating on time today?
2. Which airports and routes are causing the most delay?
3. What are the main delay drivers?
4. Are cancellations increasing?
5. Which airports have abnormal performance right now?
6. How does current performance compare with recent behavior?

## Architecture

```text
Reference Airports ─┐
                    ├─> Python event generator / ingest
Flight events ──────┘              │
                                   ▼
                          validation + transform
                                   │
                                   ▼
                               DuckDB
                                   │
                 ┌─────────────────┼─────────────────┐
                 ▼                 ▼                 ▼
              SQL marts       quality checks    real-time refresh
                 └─────────────────┬─────────────────┘
                                   ▼
                         Streamlit dashboard

Production: Pub/Sub → Dataflow → BigQuery → Looker / BI
```

## Core KPIs

| KPI | Definition |
|---|---|
| On-time rate | % of completed flights arriving < 15 minutes late |
| Average arrival delay | Mean arrival delay among completed flights |
| Cancellation rate | Cancelled flights / scheduled flights |
| Severe delay rate | % of completed flights arriving ≥ 60 minutes late |
| Route delay burden | Total positive delay minutes by route |
| Airport disruption score | Weighted delay, severe-delay and cancellation measure |

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.airline_ops.pipeline --days 30 --flights-per-day 900
python -m src.airline_ops.quality
streamlit run dashboard/app.py
```

## Near-real-time demo

Terminal 1:

```bash
python -m src.airline_ops.realtime --interval 2
```

Terminal 2:

```bash
streamlit run dashboard/app.py
```

The simulator appends new operational events and refreshes the analytical warehouse incrementally.

## Project structure

```text
.
├── dashboard/app.py
├── data/reference/airports.csv
├── docs/
├── gcp/
├── sql/
├── src/airline_ops/
├── tests/
├── Makefile
├── pyproject.toml
└── requirements.txt
```

## Why this is portfolio-ready

This is not a notebook-only project. It separates ingestion, validation, analytical modeling, reusable SQL marts, quality checks, dashboard consumption, real-time simulation, documentation, and CI.

## Interview talking points

- Designed a dimensional analytics model for airline operational events.
- Built reproducible Python transformations and SQL KPI marts.
- Implemented near-real-time event simulation and incremental warehouse refresh.
- Added automated data-quality checks for duplicates, nulls, airport codes, timestamps, and metric ranges.
- Created an interactive operations dashboard for route, airport, delay-driver, and time-series analysis.
- Designed a scalable GCP production architecture using Pub/Sub, Dataflow, and BigQuery.
