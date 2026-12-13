"""Run the shared contract and scoring tests on this battery."""
from pathlib import Path
from runpy import run_path

if __name__ == "__main__":
    battery = Path(__file__).resolve().parents[1]
    run_path(str(battery.parents[3] / "evals/test_selection.py"))["check"](battery)
