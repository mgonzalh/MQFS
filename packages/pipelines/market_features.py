from __future__ import annotations

import math
from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    MarketFeatureRow,
    MarketFeaturesResponse,
    QualitySeverity,
)


def _pct_change(current: float | None, previous: float | None) -> float | None:
    if current is None or previous in (None, 0):
        return None
    return round(((current / previous) - 1.0) * 100.0, 4)


def _sample_std(values: list[float]) -> float | None:
    if len(values) < 2:
        return None
    mean = sum(values) / len(values)
    variance = sum((v - mean) ** 2 for v in values) / (len(values) - 1)
    return math.sqrt(variance)


def _rolling_mean(values: list[float | None]) -> float | None:
    clean = [value for value in values if isinstance(value, (int, float))]
    if not clean:
        return None
    return sum(clean) / len(clean)


def _rolling_max(values: list[float | None]) -> float | None:
    clean = [value for value in values if isinstance(value, (int, float))]
    if not clean:
        return None
    return max(clean)


def build_market_features(market_history_payload: dict) -> MarketFeaturesResponse:
    bars = market_history_payload["bars"]
    closes = [bar.get("close") for bar in bars]
    volumes = [bar.get("volume") for bar in bars]
    rows: list[MarketFeatureRow] = []

    for idx, bar in enumerate(bars):
        close = closes[idx]
        ret_1d = _pct_change(close, closes[idx - 1]) if idx >= 1 else None
        ret_2d = _pct_change(close, closes[idx - 2]) if idx >= 2 else None
        ret_5d = _pct_change(close, closes[idx - 5]) if idx >= 5 else None
        ret_10d = _pct_change(close, closes[idx - 10]) if idx >= 10 else None
        ret_20d = _pct_change(close, closes[idx - 20]) if idx >= 20 else None
        ret_60d = _pct_change(close, closes[idx - 60]) if idx >= 60 else None

        trailing_returns_5d = [
            _pct_change(closes[j], closes[j - 1])
            for j in range(max(1, idx - 4), idx + 1)
            if _pct_change(closes[j], closes[j - 1]) is not None
        ]
        volatility_5d = round(_sample_std(trailing_returns_5d), 4) if _sample_std(trailing_returns_5d) is not None else None

        trailing_returns = [
            _pct_change(closes[j], closes[j - 1])
            for j in range(max(1, idx - 19), idx + 1)
            if _pct_change(closes[j], closes[j - 1]) is not None
        ]
        volatility_20d = round(_sample_std(trailing_returns), 4) if _sample_std(trailing_returns) is not None else None

        sma_10d = _rolling_mean(closes[max(0, idx - 9) : idx + 1])
        sma_20d = _rolling_mean(closes[max(0, idx - 19) : idx + 1])
        sma_gap_10d = _pct_change(close, sma_10d) if sma_10d not in (None, 0) else None
        sma_gap_20d = _pct_change(close, sma_20d) if sma_20d not in (None, 0) else None

        rolling_high_20d = _rolling_max(closes[max(0, idx - 19) : idx + 1])
        rolling_high_60d = _rolling_max(closes[max(0, idx - 59) : idx + 1])
        drawdown_20d = _pct_change(close, rolling_high_20d) if rolling_high_20d not in (None, 0) else None
        drawdown_60d = _pct_change(close, rolling_high_60d) if rolling_high_60d not in (None, 0) else None

        trailing_volumes = [v for v in volumes[max(0, idx - 19) : idx + 1] if isinstance(v, (int, float))]
        avg_volume_20d = round(sum(trailing_volumes) / len(trailing_volumes), 2) if trailing_volumes else None
        relative_volume_20d = round(volumes[idx] / avg_volume_20d, 4) if isinstance(volumes[idx], (int, float)) and avg_volume_20d not in (None, 0) else None

        rows.append(
            MarketFeatureRow(
                date=bar["date"],
                close=close,
                return_1d_pct=ret_1d,
                return_2d_pct=ret_2d,
                return_5d_pct=ret_5d,
                return_10d_pct=ret_10d,
                return_20d_pct=ret_20d,
                return_60d_pct=ret_60d,
                volatility_5d_pct=volatility_5d,
                volatility_20d_pct=volatility_20d,
                sma_gap_10d_pct=sma_gap_10d,
                sma_gap_20d_pct=sma_gap_20d,
                drawdown_20d_pct=drawdown_20d,
                drawdown_60d_pct=drawdown_60d,
                avg_volume_20d=avg_volume_20d,
                relative_volume_20d=relative_volume_20d,
            )
        )

    return MarketFeaturesResponse(
        security_id=market_history_payload["security_id"],
        ticker=market_history_payload["ticker"],
        snapshot_version=market_history_payload["snapshot_version"],
        as_of_time=market_history_payload["as_of_time"],
        feature_stage="market_features_v1",
        rows=rows,
        data_quality_flags=[
            DataQualityFlag(
                code="MARKET_FEATURES_V1",
                severity=QualitySeverity.WARNING,
                message="Las features de mercado v1 son descriptivas y todavía no están conectadas a etiquetas supervisadas ni backtesting.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{market_history_payload['security_id']}/{market_history_payload['snapshot_version']}/market-features",
    )


def write_market_features(output_path: Path, response: MarketFeaturesResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
