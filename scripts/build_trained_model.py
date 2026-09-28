from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.trained_model import build_trained_model, write_trained_model


TRAINING_DATASET_INPUT = ROOT / "data_packs" / "mbrx" / "training_dataset.json"
TRAINING_SPLIT_INPUT = ROOT / "data_packs" / "mbrx" / "training_split.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "trained_model.json"


def main() -> None:
    training_dataset_payload = json.loads(TRAINING_DATASET_INPUT.read_text())
    training_split_payload = json.loads(TRAINING_SPLIT_INPUT.read_text())
    response = build_trained_model(training_dataset_payload, training_split_payload)
    write_trained_model(OUTPUT, response)
    print(f"Wrote trained model to {OUTPUT}")


if __name__ == "__main__":
    main()
