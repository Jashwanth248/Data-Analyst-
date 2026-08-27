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

# Local installation and setup

This section explains the complete setup from a new laptop. The commands are shown in the same order I use when setting up the project locally.

You only need to complete the installation steps once. After the project is installed, future runs are much shorter and are explained later in this README.

## 1. Install the required software

The project requires:

- Git
- Python 3.11 or newer
- pip
- a terminal
- a web browser

Docker is optional. It is only needed if you want to run the containerized version.

### Check whether Git is installed

Open Terminal on macOS/Linux or PowerShell on Windows and run:

```bash
git --version
```

A successful result looks similar to:

```text
git version 2.45.0
```

If the command is not found, install Git from the official Git website and reopen the terminal.

### Check whether Python is installed

macOS/Linux:

```bash
python3 --version
```

Windows:

```powershell
python --version
```

The project works best with Python 3.11 or 3.12.

Example:

```text
Python 3.12.5
```

Also confirm pip is available.

macOS/Linux:

```bash
python3 -m pip --version
```

Windows:

```powershell
python -m pip --version
```

## 2. Clone the GitHub repository

Choose a folder where you normally keep projects.

For example, on macOS/Linux:

```bash
cd ~/Documents
```

On Windows PowerShell:

```powershell
cd $HOME\Documents
```

Clone the repository:

```bash
git clone https://github.com/Jashwanth248/Data-Analyst-.git
```

Move into the project folder:

```bash
cd Data-Analyst-
```

Confirm that you are in the correct directory:

macOS/Linux:

```bash
pwd
```

Windows:

```powershell
Get-Location
```

You should be inside the `Data-Analyst-` repository.

You can also check the files:

macOS/Linux:

```bash
ls
```

Windows:

```powershell
dir
```

You should see files and folders such as:

```text
README.md
requirements.txt
dashboard/
src/
sql/
dbt/
data/
tests/
```

## 3. Create a Python virtual environment

A virtual environment keeps this project's Python packages separate from packages used by other projects on the laptop.

### macOS/Linux

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

### Windows PowerShell

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

When the environment is active, the terminal normally begins with something similar to:

```text
(.venv)
```

For example:

```text
(.venv) user@laptop Data-Analyst- %
```

## 4. Upgrade pip

With the virtual environment still active, run:

macOS/Linux:

```bash
python3 -m pip install --upgrade pip
```

Windows:

```powershell
python -m pip install --upgrade pip
```

## 5. Install the project dependencies

Run:

```bash
pip install -r requirements.txt
```

This installs the project's analytics stack, including:

- pandas
- NumPy
- DuckDB
- dbt-duckdb
- Streamlit
- Plotly
- pytest
- openpyxl

Installation can take a few minutes the first time because several Python packages need to be downloaded.

When it finishes, verify Streamlit:

```bash
streamlit --version
```

Verify dbt:

```bash
dbt --version
```

Verify DuckDB through Python:

```bash
python -c "import duckdb; print(duckdb.__version__)"
```

On some macOS systems where `python` is not available but `python3` is, use:

```bash
python3 -c "import duckdb; print(duckdb.__version__)"
```

## 6. Build the local analytical warehouse

The project contains a deterministic flight-event simulator so no API key or external account is required to run the complete local workflow.

Generate 30 days of operational data and build the warehouse:

```bash
python -m src.airline_ops.pipeline --days 30 --flights-per-day 900
```

If your machine uses `python3` instead of `python`, run:

```bash
python3 -m src.airline_ops.pipeline --days 30 --flights-per-day 900
```

This command performs several steps:

1. reads the airport reference data;
2. generates realistic flight-operation events;
3. creates scheduled and actual departure/arrival information;
4. generates delay and cancellation behavior;
5. loads the event data into DuckDB;
6. builds analytical tables and views used by the dashboard.

The local database is created under the project's `data/` area and is intentionally ignored by Git because it can always be rebuilt.

## 7. Run the data-quality checks

After the warehouse has been created, run:

```bash
python -m src.airline_ops.quality
```

or, if necessary:

```bash
python3 -m src.airline_ops.quality
```

These checks verify important analytical assumptions such as:

- flight IDs are unique;
- required fields are populated;
- airport codes are valid;
- delay values fall into reasonable ranges;
- warehouse records are internally consistent.

Do not continue to the dashboard if a quality check reports a failure. The quality layer exists to catch data problems before they reach reporting.

## 8. Run the automated Python tests

Run:

```bash
pytest
```

A normal successful run ends with a message similar to:

```text
passed
```

The exact number of tests can change as the project evolves.

## 9. Build the dbt transformation layer

The raw event-grain warehouse is transformed into cleaner analytical models using dbt.

First check that dbt can read the project configuration:

```bash
dbt --project-dir dbt --profiles-dir dbt debug
```

Then build all dbt models and run their tests:

```bash
dbt --project-dir dbt --profiles-dir dbt build
```

The dbt layer creates the staging and analytical marts used for daily network KPIs, airport performance, and route reliability analysis.

If you only want to run the models without running every test, use:

```bash
dbt --project-dir dbt --profiles-dir dbt run
```

## 10. Generate BI-ready output files

Run:

```bash
python scripts/export_bi.py
```

The generated files are written to:

```text
outputs/generated/
```

These extracts can be opened in:

- Excel
- Power BI
- Tableau
- Looker Studio
- Python
- another SQL/BI workflow

They provide curated network, airport, and route-level analytical datasets instead of requiring the BI tool to query raw event records directly.

## 11. Start the Streamlit dashboard

Run:

```bash
streamlit run dashboard/app.py
```

After Streamlit starts, the terminal should show a local URL similar to:

```text
Local URL: http://localhost:8501
```

Open the URL in a browser:

```text
http://localhost:8501
```

The dashboard reads the analytical warehouse and displays operational KPIs, airport performance, route reliability, delay patterns, and supporting visualizations.

Keep this terminal open while using the dashboard.

To stop Streamlit, return to the terminal and press:

```text
Control + C
```

## 12. Run the project in near-real-time mode

The real-time demonstration uses two terminal windows.

### Terminal 1 — event stream

Make sure the virtual environment is active, then run:

```bash
python -m src.airline_ops.realtime --interval 2 --batch-size 12
```

This continuously creates small batches of new operational flight events.

`--interval 2` means the simulator waits approximately two seconds between batches.

`--batch-size 12` means each batch contains 12 flight-operation events.

Keep Terminal 1 running.

### Terminal 2 — dashboard

Open another terminal window.

Move back into the repository:

macOS/Linux:

```bash
cd ~/Documents/Data-Analyst-
source .venv/bin/activate
```

Windows PowerShell:

```powershell
cd $HOME\Documents\Data-Analyst-
.\.venv\Scripts\Activate.ps1
```

Then start the dashboard:

```bash
streamlit run dashboard/app.py
```

Open:

```text
http://localhost:8501
```

The first terminal produces new events while the second terminal serves the analytical dashboard.

To stop the real-time process, press `Control + C` in Terminal 1.

To stop the dashboard, press `Control + C` in Terminal 2.

# Running the project after the first setup

After the first installation, you do **not** need to recreate the virtual environment or reinstall the dependencies every time.

A normal future session is much shorter.

## macOS/Linux

```bash
cd ~/Documents/Data-Analyst-
source .venv/bin/activate
python -m src.airline_ops.pipeline --days 30 --flights-per-day 900
python -m src.airline_ops.quality
dbt --project-dir dbt --profiles-dir dbt build
streamlit run dashboard/app.py
```

## Windows PowerShell

```powershell
cd $HOME\Documents\Data-Analyst-
.\.venv\Scripts\Activate.ps1
python -m src.airline_ops.pipeline --days 30 --flights-per-day 900
python -m src.airline_ops.quality
dbt --project-dir dbt --profiles-dir dbt build
streamlit run dashboard/app.py
```

# Updating the local copy from GitHub

If the repository has already been cloned and new changes were pushed to GitHub, do not clone it again.

Go into the existing repository:

```bash
cd Data-Analyst-
```

Pull the latest version:

```bash
git pull origin main
```

Activate the virtual environment again and update dependencies in case `requirements.txt` changed:

```bash
pip install -r requirements.txt
```

# Optional Docker setup

Docker provides another way to run the project without manually managing the Python environment.

First install Docker Desktop and make sure Docker is running.

Check it with:

```bash
docker --version
```

Then, from the repository root, run:

```bash
docker compose up --build
```

After the containers start, open:

```text
http://localhost:8501
```

To stop the containers:

```bash
docker compose down
```

# Common setup problems

## `python: command not found`

On macOS/Linux, try:

```bash
python3 --version
```

Then replace `python` with `python3` in the project commands.

## `pip: command not found`

Use Python to start pip directly:

```bash
python3 -m pip install -r requirements.txt
```

or on Windows:

```powershell
python -m pip install -r requirements.txt
```

## `streamlit: command not found`

First confirm the virtual environment is active.

Then reinstall the dependencies:

```bash
pip install -r requirements.txt
```

You can also start Streamlit through Python:

```bash
python -m streamlit run dashboard/app.py
```

## `dbt: command not found`

Confirm the virtual environment is active, then run:

```bash
pip install -r requirements.txt
```

Check again:

```bash
dbt --version
```

## PowerShell says script execution is disabled

Use this only for the current PowerShell session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again:

```powershell
.\.venv\Scripts\Activate.ps1
```

## Port 8501 is already in use

Start Streamlit on another port:

```bash
streamlit run dashboard/app.py --server.port 8502
```

Then open:

```text
http://localhost:8502
```

## I want to start over with a clean local database

Stop Streamlit and the real-time simulator first.

Delete the generated DuckDB database from the `data/` folder, then rerun:

```bash
python -m src.airline_ops.pipeline --days 30 --flights-per-day 900
```

The project is designed so the analytical warehouse can be rebuilt from the project code.

## The dashboard opens but no data appears

Run the pipeline first:

```bash
python -m src.airline_ops.pipeline --days 30 --flights-per-day 900
```

Then run the quality checks:

```bash
python -m src.airline_ops.quality
```

Then restart Streamlit:

```bash
streamlit run dashboard/app.py
```

# Recommended first run

For someone opening the project for the first time, I recommend running these commands in this exact order:

```bash
git clone https://github.com/Jashwanth248/Data-Analyst-.git
cd Data-Analyst-
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
pip install -r requirements.txt
python -m src.airline_ops.pipeline --days 30 --flights-per-day 900
python -m src.airline_ops.quality
pytest
dbt --project-dir dbt --profiles-dir dbt build
python scripts/export_bi.py
streamlit run dashboard/app.py
```

On Windows, use the Windows virtual-environment activation command shown earlier instead of `source .venv/bin/activate`.

## Production design

The local implementation is intentionally lightweight, but the data model maps directly to a cloud deployment: Pub/Sub for operational events, Dataflow for validation and streaming transforms, partitioned and clustered BigQuery tables for analytical storage, dbt/Dataform for governed marts, and a BI semantic layer for downstream reporting. See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and [`gcp/README.md`](gcp/README.md).

## Data note

The repository uses deterministic simulated operational events so the entire system is reproducible and can be run without external credentials. The airport reference data is used to create realistic route distances and network behavior. The ingestion and modeling layers are designed so a real flight-status feed can replace the simulator without changing the downstream KPI model.
