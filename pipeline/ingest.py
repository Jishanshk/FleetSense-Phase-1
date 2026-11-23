"""Download monthly NYC TLC Yellow Taxi Parquet files."""
from pathlib import Path
import argparse
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
TLC_BASE = "https://d37ci6vzurychx.cloudfront.net/trip-data"

def download_month(month: str) -> Path:
    # month format YYYY-MM
    year, mm = month.split("-")
    path = RAW / f"yellow_tripdata_{month}.parquet"
    if path.exists() and path.stat().st_size > 0:
        print(f"Already downloaded: {path.name}")
        return path
    url = f"{TLC_BASE}/yellow_tripdata_{year}-{mm}.parquet"
    RAW.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {url}")
    response = requests.get(url, stream=True, timeout=120)
    response.raise_for_status()
    temp = path.with_suffix(".parquet.tmp")
    with temp.open("wb") as f:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)
    temp.replace(path)
    print(f"Saved: {path} ({path.stat().st_size:,} bytes)")
    return path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--months", nargs="+", required=True, help="Months, e.g. 2025-01 2025-02")
    args = parser.parse_args()
    for month in args.months:
        try:
            download_month(month)
        except Exception as exc:
            print(f"ERROR for {month}: {exc}")
            raise

if __name__ == "__main__":
    main()
