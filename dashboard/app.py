"""Starter dashboard for FleetSense."""
from pathlib import Path
import duckdb
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse" / "fleetsense.duckdb"

st.set_page_config(page_title="FleetSense | Operations Analytics", layout="wide")
st.title("FleetSense — Operations Analytics")
st.caption("Kestrel Gate Transfers · Phase 1 · Local analytics dashboard")

if not DB.exists():
    st.warning("Warehouse not found. Run ingestion, validation and warehouse build first.")
    st.code("python -m pipeline.ingest --months 2025-01\npython -m pipeline.validate\npython -m pipeline.build_warehouse")
    st.stop()

con = duckdb.connect(str(DB), read_only=True)
summary = con.execute("SELECT airport_type, trips, fare_revenue, average_fare, average_duration_minutes FROM zone_summary ORDER BY trips DESC").df()
st.subheader("Trip summary by pickup zone and airport classification")
st.dataframe(summary, use_container_width=True)
hourly = con.execute("SELECT pickup_hour, airport_type, SUM(trip_count) AS trips FROM hourly_demand GROUP BY 1,2 ORDER BY 1").df()
st.subheader("Hourly demand")
st.line_chart(hourly.pivot(index="pickup_hour", columns="airport_type", values="trips").fillna(0))
con.close()
