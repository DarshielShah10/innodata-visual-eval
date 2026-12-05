"""One-click demo runner for ChartEval-Synth (no PYTHONPATH setup needed)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from charteval.cli import main

if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.argv.extend(["run-all", "--out", "outputs_demo", "--per-combo", "1", "--provider", "mock"])
    main()
