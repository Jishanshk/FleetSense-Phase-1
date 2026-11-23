"""Basic row validation and quarantine of invalid records."""

from pathlib import Path
import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
QUARANTINE = ROOT / "data" / "quarantine"

AIRPORT_ZONE_IDS = {1, 132, 138}


def main():
    files = sorted(RAW.glob("yellow_tripdata_*.parquet"))

    if not files:
        raise FileNotFoundError("No raw monthly Parquet files found. Run ingestion first.")

    CLEAN.mkdir(parents=True, exist_ok=True)
    QUARANTINE.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect()

    for file in files:
        df = con.execute(
            f"SELECT * FROM read_parquet('{file.as_posix()}')"
        ).df()

        if "PULocationID" in df.columns:
            df = df.rename(columns={"PULocationID": "pickup_zone"})

        if "DOLocationID" in df.columns:
            df = df.rename(columns={"DOLocationID": "dropoff_zone"})

        if "tpep_pickup_datetime" not in df.columns or "tpep_dropoff_datetime" not in df.columns:
            raise ValueError(f"Missing timestamp columns in {file.name}")

        for col in ["pickup_zone", "dropoff_zone"]:
            if col not in df.columns:
                df[col] = pd.NA

        if "fare_amount" not in df.columns:
            df["fare_amount"] = pd.NA

        df["pickup_zone"] = pd.to_numeric(df["pickup_zone"], errors="coerce")
        df["dropoff_zone"] = pd.to_numeric(df["dropoff_zone"], errors="coerce")
        df["fare_amount"] = pd.to_numeric(df["fare_amount"], errors="coerce")

        df["tpep_pickup_datetime"] = pd.to_datetime(
            df["tpep_pickup_datetime"], errors="coerce"
        )
        df["tpep_dropoff_datetime"] = pd.to_datetime(
            df["tpep_dropoff_datetime"], errors="coerce"
        )

        duration = (
            df["tpep_dropoff_datetime"] - df["tpep_pickup_datetime"]
        ).dt.total_seconds() / 60

        conditions = {
            "bad_pickup_datetime": df["tpep_pickup_datetime"].isna(),
            "bad_dropoff_datetime": df["tpep_dropoff_datetime"].isna(),
            "nonpositive_duration": duration <= 0,
            "missing_fare": df["fare_amount"].isna(),
            "negative_fare": df["fare_amount"] < 0,
            "missing_pickup_zone": df["pickup_zone"].isna(),
            "missing_dropoff_zone": df["dropoff_zone"].isna(),
        }

        if "trip_distance" in df.columns:
            distance = pd.to_numeric(df["trip_distance"], errors="coerce")
            conditions["invalid_trip_distance"] = distance <= 0

        reasons = pd.Series("", index=df.index, dtype="object")

        for code, condition in conditions.items():
            reasons.loc[condition] += code + ";"

        valid = reasons.eq("")

        df["duration_minutes"] = duration
        df["airport_flag"] = (
            df["pickup_zone"].isin(AIRPORT_ZONE_IDS)
            | df["dropoff_zone"].isin(AIRPORT_ZONE_IDS)
        )
        df["airport_type"] = df["airport_flag"].map(
            {True: "Airport", False: "Non-airport"}
        )
        df["quarantine_reason"] = reasons

        clean_df = df.loc[valid].copy()
        bad_df = df.loc[~valid].copy()

        month = file.stem.replace("yellow_tripdata_", "")

        clean_df.to_parquet(CLEAN / f"clean_{month}.parquet", index=False)
        bad_df.to_parquet(QUARANTINE / f"quarantine_{month}.parquet", index=False)

        print(
            f"{file.name}: input={len(df):,}, "
            f"clean={len(clean_df):,}, quarantined={len(bad_df):,}"
        )

        assert len(df) == len(clean_df) + len(bad_df)

    con.close()


if __name__ == "__main__":
    main()