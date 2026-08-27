# Airline Operations Command Center

An end-to-end **real-time airline operations analytics system** built around a realistic network-operations problem: monitor flight reliability, identify delay hot spots, measure route performance, and provide decision-ready metrics from continuously arriving operational events.

The project is organized like a small production analytics stack rather than a notebook. It separates event generation and ingestion, data validation, warehouse modeling, dbt transformations, reusable KPI definitions, dashboard consumption, BI exports, automated testing, and a cloud deployment path.

![Operational overview](docs/images/operations_overview.svg)

## What the system answers

- Is network on-time performance improving or deteriorating?
- Which airports contribute the most operational delay?
- Which routes are unreliable even when average delay looks acceptable?
- What share of disruption is associated with weather, carrier, NAS, late-aircraft, or security events?
- Are cancellation and severe-delay rates moving outside normal ranges?
- Is the analytical pipeline fresh, complete, and internally consistent?

## Analytics stack

| Layer | Technology | Purpose |
|---|---|---|
| Ingestion / simulation | Python, pandas | Create and process event-grain flight operations data |
| Local analytical warehouse | DuckDB | Fast reproducible OLAP environment |
| Transformation | SQL + dbt-duckdb | Staging, dimensional logic, documented marts and tests |
| Analysis | SQL, Python | KPI computation, reliability analysis, delay drivers |
| BI / visualization | Streamlit, Plotly | Interactive operational dashboard |
| BI handoff | CSV / Excel-ready exports | Curated analyst-facing tables |
| Production cloud design | Pub/Sub, Dataflow, BigQuery | Streaming ingestion and scalable warehouse pattern |
| Engineering workflow | GitHub Actions, Docker, pytest | CI, reproducibility, quality gates |

## Data flow

```text
Flight operation events
        │
        ▼
Python ingestion / simulation
        │
        ├── schema + business-rule validation
        ▼
DuckDB event-grain warehouse
        │
        ▼
dbt staging models
        │
        ▼
curated marts / governed metrics
        │
        ├── Streamlit dashboard
        ├── BI-ready exports
        └── operational analysis

Production equivalent:
Pub/Sub → Dataflow → BigQuery → dbt/Dataform → Looker / Power BI / Tableau
```

![Pipeline](docs/images/pipeline_health.svg)

## Core metrics

| Metric | Definition |
|---|---|
| On-time rate | Completed flights arriving less than 15 minutes late / completed flights |
| Average arrival delay | Mean arrival delay for completed flights |
| Cancellation rate | Cancelled flights / scheduled flights |
| Severe delay rate | Completed flights arriving at least 60 minutes late / completed flights |
| Route delay burden | Sum of positive arrival-delay minutes on a route |
| P90 route delay | 90th percentile arrival delay; captures tail risk hidden by averages |
| Route reliability score | Composite score using P90 delay, severe-delay rate and cancellations |
| Airport disruption score | Composite measure of delay severity and cancellation pressure |

The definitions are documented in [`docs/METRICS.md`](docs/METRICS.md) and implemented consistently across the SQL/dbt and dashboard layers.

## Repository structure

```text
.
├── dashboard/                 # Streamlit operational dashboard
├── data/reference/            # Airport reference dimension
├── dbt/
│   ├── models/staging/        # cleaned event-grain model
│   ├── models/marts/          # daily, airport and route marts
│   └── schema.yml             # model documentation + tests
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATA_CONTRACT.md
│   ├── DATA_DICTIONARY.md
│   ├── METRICS.md
│   ├── RUNBOOK.md
│   └── images/
├── gcp/                       # BigQuery / streaming production mapping
├── outputs/sample/            # checked-in examples of curated BI outputs
├── scripts/export_bi.py       # CSV / Excel-ready extract generation
├── sql/                       # warehouse schema, marts, analyst queries
├── src/airline_ops/           # ingestion, quality, warehouse, real-time simulator
├── tests/                     # Python data and warehouse tests
├── Dockerfile
├── docker-compose.yml
└── .github/workflows/ci.yml
```

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.airline_ops.pipeline --days 30 --flights-per-day 900
python -m src.airline_ops.quality
dbt --project-dir dbt --profiles-dir dbt build
streamlit run dashboard/app.py
```

## Run the near-real-time stream

Terminal 1:

```bash
python -m src.airline_ops.realtime --interval 2 --batch-size 12
```

Terminal 2:

```bash
streamlit run dashboard/app.py
```

The event process appends new flight-operation records while the analytical views remain queryable by the dashboard.

## Generate BI-ready outputs

```bash
python scripts/export_bi.py
```

This creates curated network, airport and route extracts under `outputs/generated/`. The tables are intentionally shaped for downstream Power BI, Tableau, Looker Studio, Excel, or ad-hoc SQL analysis.

## Docker

```bash
docker compose up --build
```

Then open `http://localhost:8501`.

## Production design

The local implementation is intentionally lightweight, but the data model maps directly to a cloud deployment: Pub/Sub for operational events, Dataflow for validation and streaming transforms, partitioned and clustered BigQuery tables for analytical storage, dbt/Dataform for governed marts, and a BI semantic layer for downstream reporting. See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and [`gcp/README.md`](gcp/README.md).

## Data note

The repository uses deterministic simulated operational events so the entire system is reproducible and can be run without external credentials. The airport reference data is used to create realistic route distances and network behavior. The ingestion and modeling layers are designed so a real flight-status feed can replace the simulator without changing the downstream KPI model.
