
"""Schema validation for FleetSense clean Parquet files."""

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
}


def validate_parquet_schema(connection, parquet_path):
    """Reject Parquet files with missing or unexpected columns."""

    result = connection.execute(
        "DESCRIBE SELECT * FROM read_parquet(?)",
        [str(parquet_path)]
    ).fetchall()

    actual_columns = {row[0] for row in result}

    missing = EXPECTED_COLUMNS - actual_columns
    unexpected = actual_columns - EXPECTED_COLUMNS

    if missing or unexpected:
        raise ValueError(
            f"Invalid Parquet schema. "
            f"Missing columns: {sorted(missing)}. "
            f"Unexpected columns: {sorted(unexpected)}."
        )

    return True
