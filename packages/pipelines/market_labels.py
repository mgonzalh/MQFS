from __future__ import annotations

from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    MarketLabelRow,
    MarketLabelsResponse,
    QualitySeverity,
)


def _forward_return(current: float | None, future: float | None) -> float | None:
    if current in (None, 0) or future is None:
        return None
    return round(((future / current) - 1.0) * 100.0, 4)


def _bool_label(value: float | None) -> bool | None:
    if value is None:
        return None
    return value > 0


def build_market_labels(market_history_payload: dict) -> MarketLabelsResponse:
    bars = market_history_payload["bars"]
    closes = [bar.get("close") for bar in bars]
    rows: list[MarketLabelRow] = []

    for idx, bar in enumerate(bars):
        current_close = closes[idx]
        ret_1_5d = _forward_return(current_close, closes[idx + 5] if idx + 5 < len(closes) else None)
        ret_5_20d = _forward_return(closes[idx + 5] if idx + 5 < len(closes) else None, closes[idx + 20] if idx + 20 < len(closes) else None)
        ret_20_60d = _forward_return(closes[idx + 20] if idx + 20 < len(closes) else None, closes[idx + 60] if idx + 60 < len(closes) else None)

        rows.append(
            MarketLabelRow(
                date=bar["date"],
                close=current_close,
                forward_return_1_5d_pct=ret_1_5d,
                forward_return_5_20d_pct=ret_5_20d,
                forward_return_20_60d_pct=ret_20_60d,
                label_up_1_5d=_bool_label(ret_1_5d),
                label_up_5_20d=_bool_label(ret_5_20d),
                label_up_20_60d=_bool_label(ret_20_60d),
            )
        )

    return MarketLabelsResponse(
        security_id=market_history_payload["security_id"],
        ticker=market_history_payload["ticker"],
        snapshot_version=market_history_payload["snapshot_version"],
        as_of_time=market_history_payload["as_of_time"],
        label_stage="market_labels_v1",
        rows=rows,
        data_quality_flags=[
            DataQualityFlag(
                code="MARKET_LABELS_V1",
                severity=QualitySeverity.WARNING,
                message="Las etiquetas v1 usan retornos futuros simples por horizonte y todavía no incluyen limpieza adicional de eventos corporativos ni muestreo de entrenamiento.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{market_history_payload['security_id']}/{market_history_payload['snapshot_version']}/market-labels",
    )


def write_market_labels(output_path: Path, response: MarketLabelsResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
