from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.model_comparison import build_model_comparison, write_model_comparison


BASELINE_INPUT = ROOT / "data_packs" / "mbrx" / "baseline_evaluation.json"
TRAINED_MODEL_INPUT = ROOT / "data_packs" / "mbrx" / "trained_model.json"
TRAINING_SPLIT_INPUT = ROOT / "data_packs" / "mbrx" / "training_split.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "model_comparison.json"


def main() -> None:
    baseline_payload = json.loads(BASELINE_INPUT.read_text())
    trained_model_payload = json.loads(TRAINED_MODEL_INPUT.read_text())
    training_split_payload = json.loads(TRAINING_SPLIT_INPUT.read_text())
    response = build_model_comparison(baseline_payload, trained_model_payload, training_split_payload)
    write_model_comparison(OUTPUT, response)
    print(f"Wrote model comparison to {OUTPUT}")


if __name__ == "__main__":
    main()
