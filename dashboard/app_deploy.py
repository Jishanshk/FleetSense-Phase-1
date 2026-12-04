
"""FleetSense - Lightweight Deployment Dashboard."""

from pathlib import Path

import duckdb
import pandas as pd
import altair as alt
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "deployment_data"
DAILY_FILE = DATA_DIR / "daily_zone.parquet"
HOURLY_FILE = DATA_DIR / "hourly_demand.parquet"
ZONE_FILE = ROOT / "data" / "reference" / "taxi_zone_lookup.csv"


st.set_page_config(
    page_title="FleetSense Operations Dashboard",
    page_icon="🚕",
    layout="wide",
)

st.title("FleetSense - Operations Analytics Dashboard")
st.caption("Kestrel Gate Transfers | 2025 Operations Analytics")


if not DAILY_FILE.exists() or not HOURLY_FILE.exists():
    st.error("Deployment data files are missing. Please check the deployment_data folder.")
    st.stop()

if not ZONE_FILE.exists():
    st.error("Taxi zone lookup file is missing.")
    st.stop()


@st.cache_resource
def get_connection():
    return duckdb.connect(database=":memory:")


con = get_connection()

daily_path = DAILY_FILE.as_posix().replace("'", "''")
hourly_path = HOURLY_FILE.as_posix().replace("'", "''")


@st.cache_data
def load_date_range(path):
    connection = get_connection()
    return connection.execute(
        f"""
        SELECT MIN(pickup_date), MAX(pickup_date)
        FROM read_parquet('{path}')
        """
    ).fetchone()


@st.cache_data
def load_zones(path):
    connection = get_connection()
    return connection.execute(
        f"""
        SELECT DISTINCT pickup_zone
        FROM read_parquet('{path}')
        WHERE pickup_zone IS NOT NULL
        ORDER BY pickup_zone
        """
    ).fetchdf()["pickup_zone"].tolist()


date_min, date_max = load_date_range(daily_path)
zones = load_zones(daily_path)

if date_min is None or date_max is None:
    st.error("No deployment records were found.")
    st.stop()


st.sidebar.header("Dashboard Filters")

date_range = st.sidebar.date_input(
    "Pickup date range",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max,
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
    start_date = end_date = date_range[0]
else:
    start_date = end_date = date_range

zone_options = ["All pickup zones"] + [int(z) for z in zones]

selected_zone = st.sidebar.selectbox(
    "Pickup zone",
    options=zone_options,
)

zone_filter = ""
hourly_zone_filter = ""

if selected_zone != "All pickup zones":
    zone_filter = f" AND pickup_zone = {int(selected_zone)}"
    hourly_zone_filter = f" AND pickup_zone = {int(selected_zone)}"


date_filter = f"""
    pickup_date BETWEEN DATE '{start_date}' AND DATE '{end_date}'
"""


# ---------------------------------------------------------
# 1. OPERATIONS OVERVIEW
# ---------------------------------------------------------

st.header("1. Operations Overview")

overview = con.execute(
    f"""
    SELECT
        airport_type,
        SUM(trips) AS total_trips,
        SUM(fare_sum) AS fare_revenue,
        SUM(fare_sum) / NULLIF(SUM(fare_count), 0) AS average_fare,
        SUM(duration_sum) / NULLIF(SUM(duration_count), 0)
            AS average_duration_minutes
    FROM read_parquet('{daily_path}')
    WHERE {date_filter}
    {zone_filter}
    GROUP BY airport_type
    ORDER BY airport_type
    """
).fetchdf()

if overview.empty:
    st.info("No records found for the selected filters.")
    st.stop()

total_trips = int(overview["total_trips"].sum())
airport_trips = int(
    overview.loc[
        overview["airport_type"].str.lower() == "airport",
        "total_trips"
    ].sum()
)
non_airport_trips = total_trips - airport_trips

col1, col2, col3 = st.columns(3)

col1.metric("Total Trips", f"{total_trips:,}")
col2.metric("Airport Trips", f"{airport_trips:,}")
col3.metric("Non-Airport Trips", f"{non_airport_trips:,}")

st.subheader("Operations Summary")
st.dataframe(overview, width="stretch", hide_index=True)

st.subheader("Trip Distribution by Airport Type")

trip_chart = alt.Chart(overview).mark_bar().encode(
    x=alt.X("airport_type:N", title="Airport Type"),
    y=alt.Y("total_trips:Q", title="Total Trips"),
    tooltip=["airport_type", "total_trips"],
).properties(height=350)

st.altair_chart(trip_chart, width="stretch")


# ---------------------------------------------------------
# 2. HOURLY DEMAND ANALYSIS
# ---------------------------------------------------------

st.header("2. Hourly Demand Analysis")

hourly = con.execute(
    f"""
    SELECT
        pickup_hour,
        airport_type,
        SUM(trip_count) AS trip_count
    FROM read_parquet('{hourly_path}')
    WHERE pickup_date BETWEEN DATE '{start_date}' AND DATE '{end_date}'
    {hourly_zone_filter}
    GROUP BY pickup_hour, airport_type
    ORDER BY pickup_hour, airport_type
    """
).fetchdf()

if not hourly.empty:
    hourly_chart = alt.Chart(hourly).mark_line(
        point=True
    ).encode(
        x=alt.X("pickup_hour:O", title="Pickup Hour"),
        y=alt.Y("trip_count:Q", title="Trip Count"),
        color=alt.Color("airport_type:N", title="Airport Type"),
        tooltip=["pickup_hour", "airport_type", "trip_count"],
    ).properties(height=400)

    st.altair_chart(hourly_chart, width="stretch")
else:
    st.info("No hourly demand records found for these filters.")


# ---------------------------------------------------------
# 3. ZONE-LEVEL OPERATIONS ANALYSIS
# ---------------------------------------------------------

st.header("3. Zone-Level Operations Analysis")

zone_summary = con.execute(
    f"""
    SELECT
        pickup_zone,
        airport_type,
        SUM(trips) AS trips,
        SUM(fare_sum) AS fare_revenue,
        SUM(fare_sum) / NULLIF(SUM(fare_count), 0) AS average_fare,
        SUM(duration_sum) / NULLIF(SUM(duration_count), 0)
            AS average_duration_minutes
    FROM read_parquet('{daily_path}')
    WHERE {date_filter}
    {zone_filter}
    GROUP BY pickup_zone, airport_type
    ORDER BY trips DESC
    """
).fetchdf()

zone_lookup = pd.read_csv(ZONE_FILE)

zone_lookup = zone_lookup.rename(
    columns={
        "LocationID": "pickup_zone",
        "Zone": "zone_name",
        "Borough": "borough",
        "service_zone": "service_zone",
    }
)

zone_summary["pickup_zone"] = zone_summary["pickup_zone"].astype("int64")
zone_lookup["pickup_zone"] = zone_lookup["pickup_zone"].astype("int64")

zone_summary = zone_summary.merge(
    zone_lookup,
    on="pickup_zone",
    how="left",
)

st.subheader("Top 15 Pickup Zones by Trips")

top_zones = (
    zone_summary.groupby(
        ["pickup_zone", "zone_name", "borough"],
        dropna=False,
        as_index=False,
    )["trips"]
    .sum()
    .sort_values("trips", ascending=False)
    .head(15)
)

zone_chart = alt.Chart(top_zones).mark_bar().encode(
    x=alt.X("trips:Q", title="Total Trips"),
    y=alt.Y("zone_name:N", sort="-x", title="Pickup Zone"),
    tooltip=["pickup_zone", "zone_name", "borough", "trips"],
).properties(height=450)

st.altair_chart(zone_chart, width="stretch")

st.subheader("Zone-Level Details")
st.dataframe(zone_summary, width="stretch", hide_index=True)


# ---------------------------------------------------------
# 4. CR-1 REVENUE ANALYSIS
# ---------------------------------------------------------

st.header("4. CR-1 Revenue Analysis")

revenue_summary = con.execute(
    f"""
    SELECT
        airport_type,
        SUM(trips) AS trips,
        SUM(revenue_excluding_tolls_surcharges)
            AS revenue_excluding_tolls_surcharges,
        SUM(revenue_difference) AS revenue_difference,
        SUM(revenue_inclusive) AS revenue_inclusive
    FROM read_parquet('{daily_path}')
    WHERE {date_filter}
    {zone_filter}
    GROUP BY airport_type
    ORDER BY airport_type
    """
).fetchdf()

st.subheader("Revenue Summary by Airport Type")
st.dataframe(
    revenue_summary,
    width="stretch",
    hide_index=True,
)

revenue_zones = con.execute(
    f"""
    SELECT
        pickup_zone,
        airport_type,
        SUM(trips) AS trips,
        SUM(revenue_excluding_tolls_surcharges)
            AS revenue_excluding_tolls_surcharges,
        SUM(revenue_difference) AS revenue_difference,
        SUM(revenue_inclusive) AS revenue_inclusive
    FROM read_parquet('{daily_path}')
    WHERE {date_filter}
    {zone_filter}
    GROUP BY pickup_zone, airport_type
    ORDER BY revenue_difference DESC
    """
).fetchdf()

revenue_zones["pickup_zone"] = revenue_zones["pickup_zone"].astype("int64")

revenue_zones = revenue_zones.merge(
    zone_lookup,
    on="pickup_zone",
    how="left",
)

st.subheader("CR-1 Revenue Analysis by Pickup Zone")
st.dataframe(
    revenue_zones,
    width="stretch",
    hide_index=True,
)

st.success("FleetSense dashboard loaded successfully using compact deployment data.")
