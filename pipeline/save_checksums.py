
"""Save SHA-256 baseline for existing clean FleetSense files."""

from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = ROOT / "data" / "clean"
OUTPUT = ROOT / "data" / "warehouse" / "file_checksums.json"


def sha256_file(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def main():
    files = sorted(CLEAN_DIR.glob("clean_*.parquet"))

    if not files:
        raise FileNotFoundError("No clean Parquet files found.")

    if OUTPUT.exists():
        raise FileExistsError(
            f"Manifest already exists: {OUTPUT}. "
            "Refusing to overwrite it."
        )

    manifest = {
        path.name: {
            "size_bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }
        for path in files
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )

    print(f"Saved checksum baseline for {len(manifest)} files.")
    print(f"Manifest: {OUTPUT}")


if __name__ == "__main__":
    main()
