
"""FleetSense - Operations Analytics Dashboard."""

from pathlib import Path

import duckdb
import altair as alt
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse" / "fleetsense.duckdb"

st.set_page_config(
    page_title="FleetSense | Operations Analytics",
    layout="wide"
)

st.title("FleetSense - Operations Analytics")
st.caption("Kestrel Gate Transfers | Phase 1 | 2025")

if not DB.exists():
    st.error("Warehouse database not found.")
    st.stop()


@st.cache_data
def load_date_range():
    con = duckdb.connect(str(DB), read_only=True)
    result = con.execute("""
        SELECT
            MIN(CAST(tpep_pickup_datetime AS DATE)),
            MAX(CAST(tpep_pickup_datetime AS DATE))
        FROM trips
    """).fetchone()
    con.close()
    return result


@st.cache_data
def load_zones():
    con = duckdb.connect(str(DB), read_only=True)
    zones = con.execute("""
        SELECT DISTINCT pickup_zone
        FROM trips
        WHERE pickup_zone IS NOT NULL
        ORDER BY pickup_zone
    """).fetchdf()["pickup_zone"].tolist()
    con.close()
    return zones


date_min, date_max = load_date_range()
zones = load_zones()

st.sidebar.header("Dashboard Filters")

date_range = st.sidebar.date_input(
    "Select date range",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max
)

if isinstance(date_range, (tuple, list)):
    if len(date_range) == 2:
        start_date, end_date = date_range
    elif len(date_range) == 1:
        start_date = end_date = date_range[0]
    else:
        start_date, end_date = date_min, date_max
else:
    start_date = end_date = date_range

zone_options = ["All pickup zones"] + zones

selected_zone = st.sidebar.selectbox(
    "Select pickup zone",
    zone_options
)

# Build reusable filters.
where_clause = """
    WHERE CAST(tpep_pickup_datetime AS DATE)
    BETWEEN ? AND ?
"""

params = [start_date, end_date]

if selected_zone != "All pickup zones":
    where_clause += " AND pickup_zone = ?"
    params.append(selected_zone)


con = duckdb.connect(str(DB), read_only=True)

st.subheader("1. Operations Overview")

summary = con.execute(
    f"""
    SELECT
        airport_type,
        COUNT(*) AS trips,
        ROUND(SUM(fare_amount), 2) AS fare_revenue,
        ROUND(AVG(fare_amount), 2) AS average_fare,
        ROUND(AVG(duration_minutes), 2) AS average_duration_minutes
    FROM trips
    {where_clause}
    GROUP BY airport_type
    ORDER BY airport_type
    """,
    params
).fetchdf()

airport_trips = int(
    summary.loc[summary["airport_type"] == "Airport", "trips"].sum()
)

non_airport_trips = int(
    summary.loc[
        summary["airport_type"] == "Non-airport", "trips"
    ].sum()
)

total_trips = airport_trips + non_airport_trips

col1, col2, col3 = st.columns(3)

col1.metric("Total Trips", f"{total_trips:,}")
col2.metric("Airport Trips", f"{airport_trips:,}")
col3.metric("Non-Airport Trips", f"{non_airport_trips:,}")

st.subheader("Trip Summary by Airport Classification")
st.dataframe(summary, use_container_width=True, hide_index=True)


st.subheader("2. Hourly Demand Analysis")

hourly_where = """
    WHERE pickup_date BETWEEN ? AND ?
"""

hourly_params = [start_date, end_date]

if selected_zone != "All pickup zones":
    hourly_where += " AND pickup_zone = ?"
    hourly_params.append(selected_zone)

hourly = con.execute(
    f"""
    SELECT
        pickup_hour,
        airport_type,
        SUM(trip_count) AS trips
    FROM hourly_demand
    {hourly_where}
    GROUP BY pickup_hour, airport_type
    ORDER BY pickup_hour
    """,
    hourly_params
).fetchdf()

if not hourly.empty:
    hourly_chart = alt.Chart(hourly).mark_line(
        point=True
    ).encode(
        x=alt.X(
            "pickup_hour:Q",
            title="Pickup Hour (0-23)",
            scale=alt.Scale(domain=[0, 23], nice=False),
            axis=alt.Axis(values=list(range(24)), labelAngle=0)
        ),
        y= alt.Y(
            "trips:Q",
              title="Number of Trips",
              scale=alt.Scale(domainMin=0, zero=True)
        ),
        color=alt.Color(
            "airport_type:N",
            title="Airport Classification"
        ),
        tooltip=[
            alt.Tooltip("pickup_hour:Q", title="Hour"),
            alt.Tooltip("airport_type:N", title="Classification"),
            alt.Tooltip("trips:Q", title="Trips", format=",")
        ]
    )

    st.altair_chart(hourly_chart, width="stretch")
else:
    st.info("No hourly demand data for the selected filters.")


st.subheader("3. Zone-Level Operations Analysis")

zone_summary = con.execute(
    f"""
    SELECT
        pickup_zone,
        airport_type,
        COUNT(*) AS trips,
        ROUND(SUM(fare_amount), 2) AS fare_revenue,
        ROUND(AVG(fare_amount), 2) AS average_fare,
        ROUND(AVG(duration_minutes), 2) AS average_duration_minutes
    FROM trips
    {where_clause}
    GROUP BY pickup_zone, airport_type
    ORDER BY trips DESC
    """,
    params
).fetchdf()

zone_lookup = pd.read_csv(
    ROOT / "data" / "reference" / "taxi_zone_lookup.csv"
)

zone_summary = zone_summary.merge(
    zone_lookup[["LocationID", "Borough", "Zone"]],
    left_on="pickup_zone",
    right_on="LocationID",
    how="left"
)

zone_summary["zone_name"] = (
    zone_summary["Zone"].fillna("Unknown Zone")
    + " - "
    + zone_summary["Borough"].fillna("Unknown Borough")
)

if not zone_summary.empty:
    st.write("Ranked pickup zones, separated by airport classification.")

    display_columns = [
        "pickup_zone",
        "zone_name",
        "airport_type",
        "trips",
        "fare_revenue",
        "average_fare",
        "average_duration_minutes"
    ]

    st.dataframe(
        zone_summary[display_columns],
        width="stretch",
        hide_index=True
    )

    st.write("Top 15 pickup-zone demand groups")

    top_zones = zone_summary.head(15).copy()
    top_zones["zone_group"] = (
        top_zones["zone_name"]
        + " - "
        + top_zones["airport_type"]
    )

    st.bar_chart(
        top_zones.set_index("zone_group")["trips"],
        width="stretch"
    )
else:
    st.info("No zone data for the selected filters.")


st.subheader("4. CR-1 Revenue Analysis")

st.caption(
    "Revenue excluding tolls and surcharges = fare + tip. "
    "Revenue difference = additional taxes, tolls, surcharges and fees. "
    "Inclusive revenue = excluding revenue + difference."
)

revenue_summary = con.execute(
    f"""
    SELECT
        airport_type,
        COUNT(*) AS trips,
        ROUND(SUM(revenue_excluding_tolls_surcharges), 2)
            AS revenue_excluding_tolls_surcharges,
        ROUND(SUM(revenue_difference), 2)
            AS revenue_difference,
        ROUND(SUM(revenue_inclusive), 2)
            AS revenue_inclusive
    FROM trips
    {where_clause}
    GROUP BY airport_type
    ORDER BY airport_type
    """,
    params
).fetchdf()

st.write("Revenue comparison by airport classification")

st.dataframe(
    revenue_summary,
    use_container_width=True,
    hide_index=True
)

st.write("CR-1 revenue difference by pickup zone")

cr1_zones = con.execute(
    f"""
    SELECT
        pickup_zone,
        airport_type,
        COUNT(*) AS trips,
        ROUND(SUM(revenue_excluding_tolls_surcharges), 2)
            AS revenue_excluding_tolls_surcharges,
        ROUND(SUM(revenue_difference), 2)
            AS revenue_difference,
        ROUND(SUM(revenue_inclusive), 2)
            AS revenue_inclusive
    FROM trips
    {where_clause}
    GROUP BY pickup_zone, airport_type
    ORDER BY revenue_difference DESC
    """,
    params
).fetchdf()

st.dataframe(
    cr1_zones,
    use_container_width=True,
    hide_index=True
)

con.close()

st.divider()
st.caption(
    "FleetSense Phase 1 | Data Foundation and Operations Analytics"
)
