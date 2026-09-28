from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.predictive_readiness import build_predictive_readiness, write_predictive_readiness


CAPITAL_INPUT = ROOT / "data_packs" / "mbrx" / "capital_structure_summary.json"
TREASURY_INPUT = ROOT / "data_packs" / "mbrx" / "treasury_funding_summary.json"
FORECAST_INPUT = ROOT / "data_packs" / "mbrx" / "forecast_package.json"
TRAINED_MODEL_INPUT = ROOT / "data_packs" / "mbrx" / "trained_model.json"
WALK_FORWARD_INPUT = ROOT / "data_packs" / "mbrx" / "walk_forward_evaluation.json"
MODEL_COMPARISON_INPUT = ROOT / "data_packs" / "mbrx" / "model_comparison.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "predictive_readiness.json"


def main() -> None:
    capital_payload = json.loads(CAPITAL_INPUT.read_text())
    treasury_payload = json.loads(TREASURY_INPUT.read_text())
    forecast_payload = json.loads(FORECAST_INPUT.read_text())
    trained_model_payload = json.loads(TRAINED_MODEL_INPUT.read_text())
    walk_forward_payload = json.loads(WALK_FORWARD_INPUT.read_text())
    model_comparison_payload = json.loads(MODEL_COMPARISON_INPUT.read_text())
    response = build_predictive_readiness(
        capital_payload,
        treasury_payload,
        forecast_payload,
        trained_model_payload,
        walk_forward_payload,
        model_comparison_payload,
    )
    write_predictive_readiness(OUTPUT, response)
    print(f"Wrote predictive readiness to {OUTPUT}")


if __name__ == "__main__":
    main()
