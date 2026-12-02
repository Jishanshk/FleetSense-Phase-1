
from pathlib import Path

import duckdb
import pytest

from pipeline.schema_validation import validate_parquet_schema


ROOT = Path(__file__).resolve().parents[1]
VALID_FILE = ROOT / "data" / "clean" / "clean_2025-01.parquet"


def test_valid_parquet_schema_is_accepted():
    con = duckdb.connect()

    try:
        result = validate_parquet_schema(con, VALID_FILE)
        assert result is True
    finally:
        con.close()


def test_invalid_parquet_schema_is_rejected(tmp_path):
    invalid_file = tmp_path / "invalid_schema.parquet"

    con = duckdb.connect()

    try:
        con.execute(
            """
            COPY (
                SELECT 1 AS unexpected_column
            )
            TO ?
            (FORMAT PARQUET)
            """,
            [str(invalid_file)]
        )

        with pytest.raises(ValueError, match="Invalid Parquet schema"):
            validate_parquet_schema(con, invalid_file)

    finally:
        con.close()
