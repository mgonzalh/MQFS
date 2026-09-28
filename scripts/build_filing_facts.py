from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.filing_facts import build_facts_response, write_facts_snapshot


INPUT = ROOT / "data_packs" / "mbrx" / "filings.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "filing_facts.json"


def main() -> None:
    filings_payload = json.loads(INPUT.read_text())
    response = build_facts_response(
        security_id="mbrx",
        cik="1659617",
        snapshot_version=filings_payload["snapshot_version"],
        as_of_time=filings_payload["as_of_time"],
        filings_payload=filings_payload,
        max_docs=20,
    )
    write_facts_snapshot(OUTPUT, response)
    print(f"Wrote {len(response.facts)} filing facts to {OUTPUT}")


if __name__ == "__main__":
    main()
