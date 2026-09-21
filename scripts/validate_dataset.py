"""Validate the complete dataset before model training."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import RAW_DATA_PATH  # noqa: E402
from src.data_loader import dataset_summary, load_dataset  # noqa: E402
from src.data_validator import validate_training_dataset  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=RAW_DATA_PATH)
    args = parser.parse_args()

    frame = load_dataset(args.dataset)
    report = validate_training_dataset(frame)
    print(json.dumps(dataset_summary(frame), indent=2))
    for warning in report.warnings:
        print(f"WARNING: {warning}")
    for error in report.errors:
        print(f"ERROR: {error}")
    print("VALID" if report.is_valid else "INVALID")
    return 0 if report.is_valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
