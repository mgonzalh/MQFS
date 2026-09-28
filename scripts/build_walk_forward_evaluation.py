from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.walk_forward_evaluation import (
    build_walk_forward_evaluation,
    write_walk_forward_evaluation,
)


TRAINING_DATASET_INPUT = ROOT / "data_packs" / "mbrx" / "training_dataset.json"
TRAINED_MODEL_INPUT = ROOT / "data_packs" / "mbrx" / "trained_model.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "walk_forward_evaluation.json"


def main() -> None:
    training_dataset_payload = json.loads(TRAINING_DATASET_INPUT.read_text())
    trained_model_payload = json.loads(TRAINED_MODEL_INPUT.read_text())
    response = build_walk_forward_evaluation(training_dataset_payload, trained_model_payload)
    write_walk_forward_evaluation(OUTPUT, response)
    print(f"Wrote walk-forward evaluation to {OUTPUT}")


if __name__ == "__main__":
    main()
