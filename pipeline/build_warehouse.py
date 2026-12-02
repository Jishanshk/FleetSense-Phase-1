
"""Build the FleetSense DuckDB analytics warehouse."""
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
DB = ROOT / "data" / "warehouse" / "fleetsense.duckdb"


def main():
    paths = sorted(CLEAN.glob("clean_*.parquet"))

    if not paths:
        raise FileNotFoundError(
            "No clean Parquet files found. Run validation first."
        )

    DB.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(str(DB))

    files_sql = "[" + ",".join(
        "'" + p.as_posix().replace("'", "''") + "'"
        for p in paths
    ) + "]"

    # Build trips table with CR-1 revenue calculations.
    con.execute(f"""
        CREATE OR REPLACE TABLE trips AS
        SELECT *,
            COALESCE(fare_amount, 0)
                + COALESCE(tip_amount, 0)
                AS revenue_excluding_tolls_surcharges,

            COALESCE(tolls_amount, 0)
                + COALESCE(extra, 0)
                + COALESCE(mta_tax, 0)
                + COALESCE(improvement_surcharge, 0)
                + COALESCE(congestion_surcharge, 0)
                + COALESCE(Airport_fee, 0)
                + COALESCE(cbd_congestion_fee, 0)
                AS revenue_difference,

            COALESCE(fare_amount, 0)
                + COALESCE(tip_amount, 0)
                + COALESCE(tolls_amount, 0)
                + COALESCE(extra, 0)
                + COALESCE(mta_tax, 0)
                + COALESCE(improvement_surcharge, 0)
                + COALESCE(congestion_surcharge, 0)
                + COALESCE(Airport_fee, 0)
                + COALESCE(cbd_congestion_fee, 0)
                AS revenue_inclusive

        FROM read_parquet({files_sql})
    """)

    # Hourly demand analysis.
    con.execute("""
        CREATE OR REPLACE TABLE hourly_demand AS
        SELECT
            CAST(tpep_pickup_datetime AS DATE) AS pickup_date,
            EXTRACT(hour FROM tpep_pickup_datetime)::INTEGER
                AS pickup_hour,
            pickup_zone,
            airport_type,
            COUNT(*) AS trip_count
        FROM trips
        GROUP BY 1, 2, 3, 4
    """)

    # Zone-level operational and revenue analysis.
    con.execute("""
        CREATE OR REPLACE TABLE zone_summary AS
        SELECT
            pickup_zone,
            airport_type,
            COUNT(*) AS trips,
            SUM(fare_amount) AS fare_revenue,
            AVG(fare_amount) AS average_fare,
            AVG(duration_minutes) AS average_duration_minutes,
            SUM(revenue_excluding_tolls_surcharges)
                AS revenue_excluding_tolls_surcharges,
            SUM(revenue_difference) AS revenue_difference,
            SUM(revenue_inclusive) AS revenue_inclusive
        FROM trips
        GROUP BY 1, 2
    """)

    # Airport vs non-airport revenue comparison.
    con.execute("""
        CREATE OR REPLACE TABLE revenue_summary AS
        SELECT
            airport_type,
            COUNT(*) AS trips,
            SUM(revenue_excluding_tolls_surcharges)
                AS revenue_excluding_tolls_surcharges,
            SUM(revenue_difference) AS revenue_difference,
            SUM(revenue_inclusive) AS revenue_inclusive
        FROM trips
        GROUP BY airport_type
    """)

    print("FleetSense warehouse built successfully.")
    print("Database:", DB)
    print("Trips:", con.execute(
        "SELECT COUNT(*) FROM trips"
    ).fetchone()[0])
    print("Hourly demand rows:", con.execute(
        "SELECT COUNT(*) FROM hourly_demand"
    ).fetchone()[0])
    print("Zone summary rows:", con.execute(
        "SELECT COUNT(*) FROM zone_summary"
    ).fetchone()[0])
    print("Revenue summary:")
    print(con.execute(
        "SELECT * FROM revenue_summary ORDER BY airport_type"
    ).fetchdf().to_string(index=False))

    con.close()


if __name__ == "__main__":
    main()
