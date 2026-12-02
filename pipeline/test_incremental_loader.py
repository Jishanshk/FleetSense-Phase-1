
from pathlib import Path
import hashlib
import duckdb
from pipeline.schema_validation import validate_parquet_schema

ROOT = Path(__file__).resolve().parents[1]

DB = ROOT / "data" / "warehouse" / "incremental_fleetsense_test.duckdb"
FIXTURE = ROOT / "data" / "test_fixtures" / "incremental_sample_2_backup.parquet"
def sha256_file(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def main():
    if not DB.exists() or not FIXTURE.exists():
        raise FileNotFoundError("Test database or fixture missing.")

    file_name = FIXTURE.name
    file_size = FIXTURE.stat().st_size
    checksum = sha256_file(FIXTURE)

    con = duckdb.connect(str(DB))

    try:
        con.execute("BEGIN TRANSACTION")

        existing = con.execute(
            "SELECT sha256 FROM loaded_files WHERE file_name = ?",
            [file_name]
        ).fetchone()

        if existing:
            if existing[0] == checksum:
                con.execute("ROLLBACK")
                print("DUPLICATE FILE - SKIPPED")
                return

            raise ValueError("File changed. Manual review required.")
        # Validate the Parquet schema before inserting data.
        validate_parquet_schema(con, FIXTURE)

        inserted = con.execute(
            "SELECT COUNT(*) FROM read_parquet(?)",
            [str(FIXTURE)]
        ).fetchone()[0]

        con.execute("""
            INSERT INTO trips
            SELECT
                *,
                COALESCE(fare_amount, 0)
                    + COALESCE(tip_amount, 0),
                COALESCE(tolls_amount, 0)
                    + COALESCE(extra, 0)
                    + COALESCE(mta_tax, 0)
                    + COALESCE(improvement_surcharge, 0)
                    + COALESCE(congestion_surcharge, 0)
                    + COALESCE(Airport_fee, 0)
                    + COALESCE(cbd_congestion_fee, 0),
                COALESCE(fare_amount, 0)
                    + COALESCE(tip_amount, 0)
                    + COALESCE(tolls_amount, 0)
                    + COALESCE(extra, 0)
                    + COALESCE(mta_tax, 0)
                    + COALESCE(improvement_surcharge, 0)
                    + COALESCE(congestion_surcharge, 0)
                    + COALESCE(Airport_fee, 0)
                    + COALESCE(cbd_congestion_fee, 0)
            FROM read_parquet(?)
        """, [str(FIXTURE)])

        # Rebuild test summaries from all trips.
        con.execute("DELETE FROM hourly_demand")
        con.execute("DELETE FROM zone_summary")
        con.execute("DELETE FROM revenue_summary")

        con.execute("""
            INSERT INTO hourly_demand
            SELECT
                CAST(tpep_pickup_datetime AS DATE),
                EXTRACT(hour FROM tpep_pickup_datetime)::INTEGER,
                pickup_zone,
                airport_type,
                COUNT(*)
            FROM trips
            GROUP BY 1, 2, 3, 4
        """)

        con.execute("""
            INSERT INTO zone_summary
            SELECT
                pickup_zone,
                airport_type,
                COUNT(*),
                SUM(fare_amount),
                AVG(fare_amount),
                AVG(duration_minutes),
                SUM(revenue_excluding_tolls_surcharges),
                SUM(revenue_difference),
                SUM(revenue_inclusive)
            FROM trips
            GROUP BY 1, 2
        """)

        con.execute("""
            INSERT INTO revenue_summary
            SELECT
                airport_type,
                COUNT(*),
                SUM(revenue_excluding_tolls_surcharges),
                SUM(revenue_difference),
                SUM(revenue_inclusive)
            FROM trips
            GROUP BY airport_type
        """)

        con.execute("""
            INSERT INTO loaded_files
                (file_name, file_size_bytes, row_count, sha256)
            VALUES (?, ?, ?, ?)
        """, [file_name, file_size, inserted, checksum])

        con.execute("COMMIT")

        print("TEST FILE LOADED SUCCESSFULLY")
        print("Inserted trips from this file:", inserted)
        print("\nRevenue summary:")
        print(con.execute(
            "SELECT * FROM revenue_summary ORDER BY airport_type"
        ).fetchdf().to_string(index=False))

    except Exception:
        con.execute("ROLLBACK")
        raise

    finally:
        con.close()


if __name__ == "__main__":
    main()
