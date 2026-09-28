from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.baseline_evaluation import build_baseline_evaluation, write_baseline_evaluation


TRAINING_DATASET_INPUT = ROOT / "data_packs" / "mbrx" / "training_dataset.json"
TRAINING_SPLIT_INPUT = ROOT / "data_packs" / "mbrx" / "training_split.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "baseline_evaluation.json"


def main() -> None:
    training_dataset_payload = json.loads(TRAINING_DATASET_INPUT.read_text())
    training_split_payload = json.loads(TRAINING_SPLIT_INPUT.read_text())
    response = build_baseline_evaluation(training_dataset_payload, training_split_payload)
    write_baseline_evaluation(OUTPUT, response)
    print(f"Wrote baseline evaluation to {OUTPUT}")


if __name__ == "__main__":
    main()
