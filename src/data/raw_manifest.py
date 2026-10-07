"""
Stage 0: Check that the raw input files are exactly the ones the results were produced from.

The raw data are not stored in git (they are large and belong to NISR, CHC and ECMWF).
To make the pipeline reproducible anyway, data/raw_manifest.csv (which IS in git)
records the size and SHA-256 checksum of every raw file. Before anything else runs,
the pipeline recomputes the checksums and stops if a file is missing or has changed.

Run from the project root:
    python -m src.data.raw_manifest            # check the raw files against the manifest
    python -m src.data.raw_manifest --write    # record the current raw files (only after
                                               # deliberately adding or replacing raw data)
"""

import argparse
import hashlib
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
MANIFEST_FILE = PROJECT_ROOT / "data" / "raw_manifest.csv"


def sha256(path, chunk_size=1 << 20):
    """SHA-256 checksum of a file, read in chunks so large files do not fill memory."""
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest():
    """One row per raw file: path relative to data/raw, size and checksum."""
    rows = []
    for path in sorted(p for p in RAW_DIR.rglob("*") if p.is_file()):
        if path.name.startswith("."):                       # .gitkeep and similar
            continue
        rows.append({
            "file": path.relative_to(RAW_DIR).as_posix(),
            "size_bytes": path.stat().st_size,
            "sha256": sha256(path),
        })
    return pd.DataFrame(rows, columns=["file", "size_bytes", "sha256"])


def write_manifest():
    manifest = build_manifest()
    manifest.to_csv(MANIFEST_FILE, index=False)
    print(f"Saved {MANIFEST_FILE.name} ({len(manifest)} raw files)")
    return manifest


def verify_manifest():
    """Stop with a clear message if a raw file is missing or differs from the manifest."""
    assert MANIFEST_FILE.exists(), (
        f"{MANIFEST_FILE.name} not found. Record the raw files first: "
        "python -m src.data.raw_manifest --write")
    expected = pd.read_csv(MANIFEST_FILE)
    current = build_manifest()

    merged = expected.merge(current, on="file", how="outer", suffixes=("_expected", "_found"),
                            indicator=True)
    missing = merged.loc[merged["_merge"] == "left_only", "file"].tolist()
    extra = merged.loc[merged["_merge"] == "right_only", "file"].tolist()
    both = merged[merged["_merge"] == "both"]
    changed = both.loc[both["sha256_expected"] != both["sha256_found"], "file"].tolist()

    for name in extra:
        print(f"Note: {name} is not in the manifest and is not checked")
    problems = [f"missing: {name}" for name in missing] + [f"changed: {name}" for name in changed]
    assert not problems, (
        "Raw data differ from data/raw_manifest.csv, so results may not be reproduced:\n  "
        + "\n  ".join(problems))
    print(f"All {len(both)} raw files match {MANIFEST_FILE.name}")
    return True


def main():
    return verify_manifest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--write", action="store_true",
                        help="record the current raw files instead of checking them")
    if parser.parse_args().write:
        write_manifest()
    else:
        verify_manifest()
