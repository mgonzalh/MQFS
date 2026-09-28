from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.training_split import build_training_split, write_training_split


TRAINING_DATASET_INPUT = ROOT / "data_packs" / "mbrx" / "training_dataset.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "training_split.json"


def main() -> None:
    training_dataset_payload = json.loads(TRAINING_DATASET_INPUT.read_text())
    response = build_training_split(training_dataset_payload)
    write_training_split(OUTPUT, response)
    print(f"Wrote training split to {OUTPUT}")


if __name__ == "__main__":
    main()
