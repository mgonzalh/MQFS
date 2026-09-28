from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.training_dataset import build_training_dataset, write_training_dataset


MARKET_FEATURES_INPUT = ROOT / "data_packs" / "mbrx" / "market_features.json"
MARKET_LABELS_INPUT = ROOT / "data_packs" / "mbrx" / "market_labels.json"
FILING_SIGNALS_INPUT = ROOT / "data_packs" / "mbrx" / "filing_signals.json"
FORECAST_PACKAGE_INPUT = ROOT / "data_packs" / "mbrx" / "forecast_package.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "training_dataset.json"


def main() -> None:
    market_features_payload = json.loads(MARKET_FEATURES_INPUT.read_text())
    market_labels_payload = json.loads(MARKET_LABELS_INPUT.read_text())
    filing_signals_payload = json.loads(FILING_SIGNALS_INPUT.read_text())
    forecast_payload = json.loads(FORECAST_PACKAGE_INPUT.read_text())
    response = build_training_dataset(
        market_features_payload,
        market_labels_payload,
        filing_signals_payload,
        forecast_payload,
    )
    write_training_dataset(OUTPUT, response)
    print(f"Wrote training dataset to {OUTPUT}")


if __name__ == "__main__":
    main()
