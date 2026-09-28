from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.forecast_package import build_forecast_package, write_forecast_package


CAPITAL_INPUT = ROOT / "data_packs" / "mbrx" / "capital_structure_summary.json"
TREASURY_INPUT = ROOT / "data_packs" / "mbrx" / "treasury_funding_summary.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "forecast_package.json"


def main() -> None:
    capital_payload = json.loads(CAPITAL_INPUT.read_text())
    treasury_payload = json.loads(TREASURY_INPUT.read_text())
    response = build_forecast_package(capital_payload, treasury_payload)
    write_forecast_package(OUTPUT, response)
    print(f"Wrote forecast package to {OUTPUT}")


if __name__ == "__main__":
    main()
