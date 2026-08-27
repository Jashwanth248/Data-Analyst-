from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
import plotly.express as px
import streamlit as st

from src.airline_ops.config import DB_PATH
from src.airline_ops.warehouse import query_df

st.set_page_config(page_title="Airline Operations Command Center", page_icon="✈️", layout="wide")
st.title("✈️ Airline Operations Command Center")
st.caption("Near-real-time operational analytics • SQL marts • DuckDB • Python")

if not DB_PATH.exists():
    st.warning("Warehouse not found. Run `python -m src.airline_ops.pipeline --days 30 --flights-per-day 900` first.")
    st.stop()

with st.sidebar:
    st.header("Controls")
    if st.button("Refresh data", use_container_width=True):
        st.rerun()
    bounds = query_df("SELECT MIN(flight_date) min_date, MAX(flight_date) max_date FROM mart_flight_performance").iloc[0]
    date_range = st.date_input(
        "Flight date",
        value=(pd.to_datetime(bounds.min_date).date(), pd.to_datetime(bounds.max_date).date()),
        min_value=pd.to_datetime(bounds.min_date).date(),
        max_value=pd.to_datetime(bounds.max_date).date(),
    )
    carriers = query_df("SELECT DISTINCT carrier FROM fact_flights ORDER BY carrier")["carrier"].tolist()
    selected_carriers = st.multiselect("Carriers", carriers, default=carriers)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = date_range

carrier_sql = ",".join(f"'{c}'" for c in selected_carriers) or "''"
where = f"flight_date BETWEEN DATE '{start_date}' AND DATE '{end_date}' AND carrier IN ({carrier_sql})"

kpi = query_df(f"""
SELECT COUNT(*) flights,
ROUND(100 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min < 15 THEN 1 ELSE 0 END), 1) on_time_rate,
ROUND(AVG(CASE WHEN NOT cancelled THEN arrival_delay_min END), 1) avg_delay,
ROUND(100 * AVG(CASE WHEN cancelled THEN 1 ELSE 0 END), 1) cancel_rate,
ROUND(100 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min >= 60 THEN 1 ELSE 0 END), 1) severe_rate
FROM mart_flight_performance WHERE {where}
""").iloc[0]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Scheduled flights", f"{int(kpi.flights):,}")
c2.metric("On-time rate", f"{kpi.on_time_rate:.1f}%")
c3.metric("Avg arrival delay", f"{kpi.avg_delay:.1f} min")
c4.metric("Cancellation rate", f"{kpi.cancel_rate:.1f}%")
c5.metric("Severe delay rate", f"{kpi.severe_rate:.1f}%")
st.divider()

daily = query_df(f"""
SELECT flight_date, COUNT(*) flights,
ROUND(100 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min < 15 THEN 1 ELSE 0 END), 1) on_time_rate,
ROUND(AVG(CASE WHEN NOT cancelled THEN arrival_delay_min END), 1) avg_delay
FROM mart_flight_performance WHERE {where}
GROUP BY flight_date ORDER BY flight_date
""")

left, right = st.columns(2)
with left:
    st.subheader("On-time performance trend")
    st.plotly_chart(px.line(daily, x="flight_date", y="on_time_rate", markers=True, labels={"on_time_rate":"On-time %"}), use_container_width=True)
with right:
    st.subheader("Average arrival delay")
    st.plotly_chart(px.bar(daily, x="flight_date", y="avg_delay", labels={"avg_delay":"Minutes"}), use_container_width=True)

airport = query_df(f"""
SELECT origin airport, COUNT(*) flights,
ROUND(AVG(CASE WHEN NOT cancelled THEN arrival_delay_min END),1) avg_delay,
ROUND(100 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min < 15 THEN 1 ELSE 0 END),1) on_time_rate,
ROUND(100 * AVG(CASE WHEN cancelled THEN 1 ELSE 0 END),1) cancellation_rate
FROM mart_flight_performance WHERE {where}
GROUP BY origin HAVING COUNT(*) >= 20
ORDER BY avg_delay DESC LIMIT 15
""")

route = query_df(f"""
SELECT route, COUNT(*) flights,
ROUND(SUM(CASE WHEN NOT cancelled THEN GREATEST(arrival_delay_min,0) ELSE 0 END),0) total_delay_minutes,
ROUND(AVG(CASE WHEN NOT cancelled THEN arrival_delay_min END),1) avg_delay
FROM mart_flight_performance WHERE {where}
GROUP BY route HAVING COUNT(*) >= 10
ORDER BY total_delay_minutes DESC LIMIT 15
""")

left, right = st.columns(2)
with left:
    st.subheader("Most delayed airports")
    st.plotly_chart(px.bar(airport.sort_values("avg_delay"), x="avg_delay", y="airport", orientation="h"), use_container_width=True)
with right:
    st.subheader("Routes with highest delay burden")
    st.plotly_chart(px.bar(route.sort_values("total_delay_minutes"), x="total_delay_minutes", y="route", orientation="h"), use_container_width=True)

cause = query_df(f"""
SELECT delay_cause, COUNT(*) affected_flights
FROM mart_flight_performance
WHERE {where} AND delay_cause <> 'none'
GROUP BY delay_cause ORDER BY affected_flights DESC
""")
hourly = query_df(f"""
SELECT departure_hour, ROUND(AVG(arrival_delay_min),1) avg_delay
FROM mart_flight_performance
WHERE {where} AND NOT cancelled
GROUP BY departure_hour ORDER BY departure_hour
""")

left, right = st.columns(2)
with left:
    st.subheader("Delay drivers")
    st.plotly_chart(px.pie(cause, names="delay_cause", values="affected_flights", hole=0.55), use_container_width=True)
with right:
    st.subheader("Delay by departure hour")
    st.plotly_chart(px.line(hourly, x="departure_hour", y="avg_delay", markers=True), use_container_width=True)

st.subheader("Airport performance table")
st.dataframe(airport, use_container_width=True, hide_index=True)
st.caption("Portfolio demo uses reproducible simulated operations data. The same KPI layer can be connected to real flight-event feeds.")
