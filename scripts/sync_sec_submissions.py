from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.sec_ingest import build_filings_response, fetch_submissions, write_filings_snapshot

OUTPUT = ROOT / "data_packs" / "mbrx" / "filings.json"
MANIFEST_INPUT = ROOT / "data_packs" / "mbrx" / "manifest.json"


def main() -> None:
    manifest = json.loads(MANIFEST_INPUT.read_text())
    snapshot_version = manifest["snapshot_version"]
    as_of_time = manifest["as_of_time"]
    cik = "1659617"
    submissions = fetch_submissions(cik)
    response = build_filings_response(
        security_id="mbrx",
        snapshot_version=snapshot_version,
        as_of_time=as_of_time,
        cik=cik,
        submissions=submissions,
        max_filings=120,
    )
    write_filings_snapshot(OUTPUT, response)
    print(f"Wrote {len(response.filings)} filings to {OUTPUT}")


if __name__ == "__main__":
    main()
