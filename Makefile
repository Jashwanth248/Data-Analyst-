setup:
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt

build:
	python -m src.airline_ops.pipeline --days 30 --flights-per-day 900

quality:
	python -m src.airline_ops.quality

dbt:
	dbt --project-dir dbt --profiles-dir dbt build

test:
	pytest -q

dashboard:
	streamlit run dashboard/app.py

realtime:
	python -m src.airline_ops.realtime --interval 2

export:
	python scripts/export_bi.py
