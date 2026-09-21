"""Run syntax checks, unit tests, and model artifact checks."""

from __future__ import annotations

import compileall
import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    if not compileall.compile_dir(PROJECT_ROOT, quiet=1):
        print("Python compilation failed.")
        return 1

    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=PROJECT_ROOT,
        check=False,
    )
    if result.returncode:
        return result.returncode

    required = [
        PROJECT_ROOT / "models" / "diabetes_risk_pipeline.joblib",
        PROJECT_ROOT / "models" / "model_metadata.json",
        PROJECT_ROOT / "models" / "evaluation_metrics.json",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        print("Missing model artifacts:", json.dumps(missing, indent=2))
        return 1
    print("All quality checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
