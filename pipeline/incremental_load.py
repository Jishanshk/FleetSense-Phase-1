
"""Checksum-based dry-run incremental file detection."""

from pathlib import Path
import hashlib
import json
import duckdb

ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = ROOT / "data" / "clean"
DB = ROOT / "data" / "warehouse" / "fleetsense.duckdb"
MANIFEST = ROOT / "data" / "warehouse" / "file_checksums.json"


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not DB.exists() or not MANIFEST.exists():
        raise FileNotFoundError("Database or checksum manifest missing.")

    baseline = json.loads(MANIFEST.read_text(encoding="utf-8"))

    con = duckdb.connect(str(DB), read_only=True)
    try:
        registered = {
            name: {"size_bytes": size, "row_count": rows}
            for name, size, rows in con.execute(
                "SELECT file_name, file_size_bytes, row_count "
                "FROM loaded_files"
            ).fetchall()
        }
    finally:
        con.close()

    new_files = []
    modified_files = []
    unchanged_files = []
    review_files = []

    print("\nFLEETSENSE CHECKSUM-BASED DRY RUN")
    print("=" * 60)

    for path in sorted(CLEAN_DIR.glob("clean_*.parquet")):
        size = path.stat().st_size
        checksum = sha256_file(path)
        old = baseline.get(path.name)
        registered_file = registered.get(path.name)

        if old is not None and (
            old["size_bytes"] != size or old["sha256"] != checksum
        ):
            status = "MODIFIED FILE - REVIEW REQUIRED"
            modified_files.append(path.name)

        elif registered_file is None:
            status = "NEW FILE - NOT REGISTERED"
            new_files.append(path.name)

        elif old is None:
            status = "NO CHECKSUM BASELINE - REVIEW"
            review_files.append(path.name)

        elif registered_file["size_bytes"] != size:
            status = "DATABASE METADATA MISMATCH"
            review_files.append(path.name)

        else:
            status = "UNCHANGED - ALREADY REGISTERED"
            unchanged_files.append(path.name)

        print(f"\n{path.name}")
        print(f"Status: {status}")

    print("\n" + "=" * 60)
    print("New files:", len(new_files))
    print("Modified files:", len(modified_files))
    print("Unchanged files:", len(unchanged_files))
    print("Review required:", len(review_files))
    print("\nDRY RUN ONLY - DATABASE NOT MODIFIED.")


if __name__ == "__main__":
    main()
