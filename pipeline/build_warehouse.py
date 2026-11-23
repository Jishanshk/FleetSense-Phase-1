"""Build a DuckDB warehouse from validated clean Parquet files."""
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
DB = ROOT / "data" / "warehouse" / "fleetsense.duckdb"

def main():
    paths = sorted(CLEAN.glob("clean_*.parquet"))
    if not paths:
        raise FileNotFoundError("No clean Parquet files. Run validation first.")
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB))
    files_sql = "[" + ",".join("'" + p.as_posix().replace("'", "''") + "'" for p in paths) + "]"
    con.execute(f"CREATE OR REPLACE TABLE trips AS SELECT * FROM read_parquet({files_sql})")
    con.execute("""
        CREATE OR REPLACE TABLE hourly_demand AS
        SELECT CAST(tpep_pickup_datetime AS DATE) AS pickup_date,
               EXTRACT(hour FROM tpep_pickup_datetime)::INTEGER AS pickup_hour,
               pickup_zone, airport_type, COUNT(*) AS trip_count
        FROM trips
        GROUP BY 1,2,3,4
    """)
    con.execute("""
        CREATE OR REPLACE TABLE zone_summary AS
        SELECT pickup_zone, airport_type, COUNT(*) AS trips,
               SUM(fare_amount) AS fare_revenue,
               AVG(fare_amount) AS average_fare,
               AVG(duration_minutes) AS average_duration_minutes
        FROM trips
        GROUP BY 1,2
    """)
    print(f"Warehouse built: {DB}")
    print(con.execute("SELECT COUNT(*) FROM trips").fetchone()[0], "rows")
    con.close()

if __name__ == "__main__":
    main()
