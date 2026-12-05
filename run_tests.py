"""One-click test runner for ChartEval-Synth (runs pytest with verbose output)."""

import sys
from pathlib import Path

import pytest

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    sys.exit(pytest.main([str(root / "tests"), "-v"]))
