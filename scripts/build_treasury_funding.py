from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.treasury_funding import build_treasury_funding_summary, write_treasury_funding_snapshot


CAPITAL_INPUT = ROOT / "data_packs" / "mbrx" / "capital_structure_summary.json"
WARRANT_INPUT = ROOT / "data_packs" / "mbrx" / "warrant_state.json"
FACTS_INPUT = ROOT / "data_packs" / "mbrx" / "filing_facts.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "treasury_funding_summary.json"


def main() -> None:
    capital_payload = json.loads(CAPITAL_INPUT.read_text())
    warrant_payload = json.loads(WARRANT_INPUT.read_text())
    facts_payload = json.loads(FACTS_INPUT.read_text())
    response = build_treasury_funding_summary(capital_payload, warrant_payload, facts_payload)
    write_treasury_funding_snapshot(OUTPUT, response)
    print(f"Wrote treasury funding summary to {OUTPUT}")


if __name__ == "__main__":
    main()
