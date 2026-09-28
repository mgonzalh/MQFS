from __future__ import annotations

import json
import ssl
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    MarketBar,
    MarketHistoryResponse,
    QualitySeverity,
)


def fetch_yahoo_chart(symbol: str, *, range_window: str = "2y", interval: str = "1d") -> dict:
    query = urllib.parse.urlencode(
        {
            "range": range_window,
            "interval": interval,
            "includePrePost": "false",
            "events": "div,splits",
        }
    )
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?{query}"
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=20) as response:
        return json.load(response)


def build_market_history(security_id: str, ticker: str, snapshot_version: str, as_of_time: str) -> MarketHistoryResponse:
    payload = fetch_yahoo_chart(ticker.upper())
    result = payload["chart"]["result"][0]
    timestamps = result.get("timestamp", [])
    quote = result["indicators"]["quote"][0]

    bars: list[MarketBar] = []
    for i, ts in enumerate(timestamps):
        date = datetime.fromtimestamp(ts, tz=UTC).date().isoformat()
        bars.append(
            MarketBar(
                date=date,
                open=quote.get("open", [None])[i],
                high=quote.get("high", [None])[i],
                low=quote.get("low", [None])[i],
                close=quote.get("close", [None])[i],
                volume=quote.get("volume", [None])[i],
            )
        )

    return MarketHistoryResponse(
        security_id=security_id,
        ticker=ticker.upper(),
        snapshot_version=snapshot_version,
        as_of_time=as_of_time,
        source_name="Yahoo Finance chart API",
        source_classification="provisional_market_data",
        bars=bars,
        data_quality_flags=[
            DataQualityFlag(
                code="MARKET_DATA_SOURCE_PROVISIONAL",
                severity=QualitySeverity.WARNING,
                message="El histórico OHLCV procede de una fuente de mercado provisional y aún no forma parte de una integración validada de producción.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{security_id}/{snapshot_version}/market-history",
    )


def write_market_history(output_path: Path, response: MarketHistoryResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
