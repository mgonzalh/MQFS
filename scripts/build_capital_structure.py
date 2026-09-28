from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.capital_structure import build_capital_structure_summary, write_capital_structure_snapshot


INPUT = ROOT / "data_packs" / "mbrx" / "warrant_state.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "capital_structure_summary.json"


def main() -> None:
    payload = json.loads(INPUT.read_text())
    response = build_capital_structure_summary(payload)
    write_capital_structure_snapshot(OUTPUT, response)
    print(f"Wrote capital structure summary to {OUTPUT}")


if __name__ == "__main__":
    main()
