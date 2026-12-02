from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse" / "incremental_fleetsense_test.duckdb"

con = duckdb.connect(str(DB))

try:
    before = con.execute(
        "SELECT COUNT(*) FROM trips"
    ).fetchone()[0]

    con.execute("BEGIN TRANSACTION")

    try:
        con.execute("INSERT INTO trips SELECT * FROM trips LIMIT 1")

        # Deliberately cause an error.
        con.execute("INSERT INTO table_that_does_not_exist VALUES (1)")

        con.execute("COMMIT")

    except Exception as error:
        con.execute("ROLLBACK")
        print("EXPECTED TEST ERROR:", error)

    after = con.execute(
        "SELECT COUNT(*) FROM trips"
    ).fetchone()[0]

    print("Trips before:", before)
    print("Trips after:", after)

    if before == after:
        print("ROLLBACK TEST PASSED")
    else:
        print("ROLLBACK TEST FAILED")

finally:
    con.close()