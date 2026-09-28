from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.warrant_state import build_warrant_state_response, write_warrant_state_snapshot


INPUT = ROOT / "data_packs" / "mbrx" / "filing_facts.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "warrant_state.json"


def main() -> None:
    facts_payload = json.loads(INPUT.read_text())
    response = build_warrant_state_response(facts_payload)
    write_warrant_state_snapshot(OUTPUT, response)
    print(f"Wrote warrant state to {OUTPUT}")


if __name__ == "__main__":
    main()
