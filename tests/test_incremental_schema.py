
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse" / "incremental_fleetsense_test.duckdb"

EXPECTED_COLUMNS = {
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "passenger_count",
    "trip_distance",
    "RatecodeID",
    "store_and_fwd_flag",
    "pickup_zone",
    "dropoff_zone",
    "payment_type",
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "Airport_fee",
    "cbd_congestion_fee",
    "duration_minutes",
    "airport_flag",
    "airport_type",
    "quarantine_reason",
    "revenue_excluding_tolls_surcharges",
    "revenue_difference",
    "revenue_inclusive",
}


def test_incremental_test_database_schema():
    assert DB.exists(), "Test database does not exist."

    con = duckdb.connect(str(DB), read_only=True)

    try:
        result = con.execute("DESCRIBE trips").fetchall()
        actual_columns = {row[0] for row in result}

        missing = EXPECTED_COLUMNS - actual_columns
        unexpected = actual_columns - EXPECTED_COLUMNS

        assert not missing, f"Missing columns: {missing}"
        assert not unexpected, f"Unexpected columns: {unexpected}"
        assert len(actual_columns) == 27

    finally:
        con.close()
