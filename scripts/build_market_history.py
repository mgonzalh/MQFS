from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from packages.pipelines.market_history import build_market_history, write_market_history


MANIFEST_INPUT = ROOT / "data_packs" / "mbrx" / "manifest.json"
OUTPUT = ROOT / "data_packs" / "mbrx" / "market_history.json"


def main() -> None:
    manifest = json.loads(MANIFEST_INPUT.read_text())
    response = build_market_history(
        security_id=manifest["security_id"],
        ticker=manifest["ticker"],
        snapshot_version=manifest["snapshot_version"],
        as_of_time=manifest["as_of_time"],
    )
    write_market_history(OUTPUT, response)
    print(f"Wrote market history to {OUTPUT}")


if __name__ == "__main__":
    main()
