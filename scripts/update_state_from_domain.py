from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


STATE_PATH = ROOT / "data_packs" / "mbrx" / "state.json"
WARRANT_PATH = ROOT / "data_packs" / "mbrx" / "warrant_state.json"
CAPITAL_PATH = ROOT / "data_packs" / "mbrx" / "capital_structure_summary.json"
TREASURY_PATH = ROOT / "data_packs" / "mbrx" / "treasury_funding_summary.json"
FORECAST_PATH = ROOT / "data_packs" / "mbrx" / "forecast_package.json"


def main() -> None:
    state = json.loads(STATE_PATH.read_text())
    warrant = json.loads(WARRANT_PATH.read_text())
    capital = json.loads(CAPITAL_PATH.read_text())
    treasury = json.loads(TREASURY_PATH.read_text())
    forecast = json.loads(FORECAST_PATH.read_text())
    snapshot_version = forecast["snapshot_version"]
    as_of_time = forecast["as_of_time"]

    state["snapshot_version"] = snapshot_version
    state["as_of_time"] = as_of_time

    state["daily_state"]["warrant_state"] = {
        "semantic_status": "observed",
        "value": warrant["capital_structure_status"]["value"] if "capital_structure_status" in warrant else "warrant_state_available",
        "source_ref": f"lineage://mbrx/{snapshot_version}/warrant-state",
    }
    state["daily_state"]["capital_structure_status"] = capital["capital_structure_status"]
    state["daily_state"]["warrant_overhang_ratio"] = capital["warrant_overhang_ratio"]
    state["daily_state"]["common_stock_outstanding"] = capital["common_stock_outstanding"]
    state["daily_state"]["funding_pressure_status"] = treasury["funding_pressure_status"]
    state["daily_state"]["forecast_primary_bias"] = {
        "semantic_status": "inferred",
        "value": forecast["primary_bias"],
        "assumptions": forecast["horizon_1_20d"]["assumptions"],
        "confidence_score": 0.62,
    }

    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n")
    print(f"Updated {STATE_PATH}")


if __name__ == "__main__":
    main()
