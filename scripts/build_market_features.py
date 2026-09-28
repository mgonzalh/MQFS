from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.market_features import build_market_features, write_market_features


MARKET_HISTORY_INPUT = ROOT / "data_packs" / "mbrx" / "market_history.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "market_features.json"


def main() -> None:
    market_history_payload = json.loads(MARKET_HISTORY_INPUT.read_text())
    response = build_market_features(market_history_payload)
    write_market_features(OUTPUT, response)
    print(f"Wrote market features to {OUTPUT}")


if __name__ == "__main__":
    main()
