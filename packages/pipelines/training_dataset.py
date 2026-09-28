from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    QualitySeverity,
    TrainingDatasetResponse,
    TrainingDatasetRow,
)


def _parse_date(value: str) -> date:
    return date.fromisoformat(value)


def _pct_change(current: float | None, previous: float | None) -> float | None:
    if current is None or previous in (None, 0):
        return None
    return round(((current / previous) - 1.0) * 100.0, 4)


def _days_since_latest_topic_signal(historical_signals: list[dict], current_date: date, topic: str) -> int:
    topic_signals = [signal for signal in historical_signals if topic in signal.get("candidate_topics", [])]
    latest = max(topic_signals, key=lambda s: s["filing_date"], default=None)
    return (current_date - _parse_date(latest["filing_date"])).days if latest else 9999


def _form_family(form: str | None) -> str | None:
    if not form:
        return None
    if form == "8-K" or form == "8-K/A":
        return "8k"
    if form in {"10-Q", "10-Q/A", "10-K", "10-K/A"}:
        return "periodic"
    if form in {"S-1", "S-1/A", "S-3", "S-3/A", "EFFECT"}:
        return "registration"
    if form in {"424B3", "424B4", "424B5"}:
        return "prospectus"
    return None


def _days_since_latest_form_signal(historical_signals: list[dict], current_date: date, family: str) -> int:
    family_signals = [signal for signal in historical_signals if _form_family(signal.get("form")) == family]
    latest = max(family_signals, key=lambda s: s["filing_date"], default=None)
    return (current_date - _parse_date(latest["filing_date"])).days if latest else 9999


def _latest_signal_close(features_by_date: dict[str, dict], historical_signals: list[dict]) -> float | None:
    latest = max(historical_signals, key=lambda s: s["filing_date"], default=None)
    if not latest:
        return None
    return features_by_date.get(latest["filing_date"], {}).get("close")


def _days_ago(current_date: date, filing_date: str) -> int:
    return (current_date - _parse_date(filing_date)).days


def build_training_dataset(
    market_features_payload: dict,
    market_labels_payload: dict,
    filing_signals_payload: dict,
    forecast_payload: dict,
) -> TrainingDatasetResponse:
    features_by_date = {row["date"]: row for row in market_features_payload["rows"]}
    labels_by_date = {row["date"]: row for row in market_labels_payload["rows"]}
    signals = filing_signals_payload["signals"]

    rows: list[TrainingDatasetRow] = []
    for date_key, feature_row in features_by_date.items():
        label_row = labels_by_date.get(date_key, {})
        current_date = _parse_date(date_key)
        recent_signals = [
            signal
            for signal in signals
            if _parse_date(signal["filing_date"]) <= current_date
            and _parse_date(signal["filing_date"]) >= current_date - timedelta(days=7)
        ]
        trailing_30d_signals = [
            signal
            for signal in signals
            if _parse_date(signal["filing_date"]) <= current_date
            and _parse_date(signal["filing_date"]) >= current_date - timedelta(days=30)
        ]
        signals_0_3d = [signal for signal in trailing_30d_signals if 0 <= _days_ago(current_date, signal["filing_date"]) <= 3]
        signals_4_10d = [signal for signal in trailing_30d_signals if 4 <= _days_ago(current_date, signal["filing_date"]) <= 10]
        signals_11_30d = [signal for signal in trailing_30d_signals if 11 <= _days_ago(current_date, signal["filing_date"]) <= 30]
        latest_signal = max(recent_signals, key=lambda s: s["filing_date"], default=None)
        historical_signals = [
            signal for signal in signals if _parse_date(signal["filing_date"]) <= current_date
        ]
        latest_historical_signal = max(historical_signals, key=lambda s: s["filing_date"], default=None)
        days_since_last_signal = (
            (current_date - _parse_date(latest_historical_signal["filing_date"])).days
            if latest_historical_signal
            else 9999
        )
        dilution_signal_count_7d = sum(
            1 for signal in recent_signals if "dilution" in signal.get("candidate_topics", [])
        )
        warrant_signal_count_7d = sum(
            1 for signal in recent_signals if "warrants" in signal.get("candidate_topics", [])
        )
        capital_raising_signal_count_7d = sum(
            1 for signal in recent_signals if "capital_raising" in signal.get("candidate_topics", [])
        )
        max_event_relevance_7d = (
            max(signal["relevance_score"] for signal in recent_signals)
            if recent_signals
            else 0
        )
        high_relevance_signal_count_30d = sum(
            1 for signal in trailing_30d_signals if signal.get("relevance_score", 0) >= 10
        )
        form_8k_count_30d = sum(1 for signal in trailing_30d_signals if _form_family(signal.get("form")) == "8k")
        form_periodic_count_30d = sum(1 for signal in trailing_30d_signals if _form_family(signal.get("form")) == "periodic")
        form_registration_count_30d = sum(1 for signal in trailing_30d_signals if _form_family(signal.get("form")) == "registration")
        form_prospectus_count_30d = sum(1 for signal in trailing_30d_signals if _form_family(signal.get("form")) == "prospectus")
        decayed_event_relevance_30d = round(
            sum(
                signal["relevance_score"]
                / (1 + _days_ago(current_date, signal["filing_date"]))
                for signal in trailing_30d_signals
            ),
            4,
        ) if trailing_30d_signals else 0.0
        decayed_event_relevance_0_3d = round(
            sum(signal["relevance_score"] / (1 + _days_ago(current_date, signal["filing_date"])) for signal in signals_0_3d),
            4,
        ) if signals_0_3d else 0.0
        decayed_event_relevance_4_10d = round(
            sum(signal["relevance_score"] / (1 + _days_ago(current_date, signal["filing_date"])) for signal in signals_4_10d),
            4,
        ) if signals_4_10d else 0.0
        decayed_event_relevance_11_30d = round(
            sum(signal["relevance_score"] / (1 + _days_ago(current_date, signal["filing_date"])) for signal in signals_11_30d),
            4,
        ) if signals_11_30d else 0.0
        days_since_last_dilution_signal = _days_since_latest_topic_signal(historical_signals, current_date, "dilution")
        days_since_last_warrant_signal = _days_since_latest_topic_signal(historical_signals, current_date, "warrants")
        days_since_last_capital_raising_signal = _days_since_latest_topic_signal(historical_signals, current_date, "capital_raising")
        days_since_last_8k = _days_since_latest_form_signal(historical_signals, current_date, "8k")
        days_since_last_periodic = _days_since_latest_form_signal(historical_signals, current_date, "periodic")
        days_since_last_registration = _days_since_latest_form_signal(historical_signals, current_date, "registration")
        days_since_last_prospectus = _days_since_latest_form_signal(historical_signals, current_date, "prospectus")
        latest_signal_close = _latest_signal_close(features_by_date, historical_signals)
        post_signal_return_pct = _pct_change(feature_row.get("close"), latest_signal_close)
        latest_signal_topics = latest_historical_signal.get("candidate_topics", []) if latest_historical_signal else []
        latest_signal_family = _form_family(latest_historical_signal.get("form")) if latest_historical_signal else None

        rows.append(
            TrainingDatasetRow(
                date=date_key,
                close=feature_row.get("close"),
                return_1d_pct=feature_row.get("return_1d_pct"),
                return_2d_pct=feature_row.get("return_2d_pct"),
                return_5d_pct=feature_row.get("return_5d_pct"),
                return_10d_pct=feature_row.get("return_10d_pct"),
                return_20d_pct=feature_row.get("return_20d_pct"),
                return_60d_pct=feature_row.get("return_60d_pct"),
                volatility_5d_pct=feature_row.get("volatility_5d_pct"),
                volatility_20d_pct=feature_row.get("volatility_20d_pct"),
                sma_gap_10d_pct=feature_row.get("sma_gap_10d_pct"),
                sma_gap_20d_pct=feature_row.get("sma_gap_20d_pct"),
                drawdown_20d_pct=feature_row.get("drawdown_20d_pct"),
                drawdown_60d_pct=feature_row.get("drawdown_60d_pct"),
                relative_volume_20d=feature_row.get("relative_volume_20d"),
                event_signal_count_7d=len(recent_signals),
                event_signal_count_30d=len(trailing_30d_signals),
                event_signal_count_0_3d=len(signals_0_3d),
                event_signal_count_4_10d=len(signals_4_10d),
                event_signal_count_11_30d=len(signals_11_30d),
                dilution_signal_count_7d=dilution_signal_count_7d,
                warrant_signal_count_7d=warrant_signal_count_7d,
                capital_raising_signal_count_7d=capital_raising_signal_count_7d,
                high_relevance_signal_count_30d=high_relevance_signal_count_30d,
                latest_event_relevance_score=latest_signal["relevance_score"] if latest_signal else None,
                max_event_relevance_7d=max_event_relevance_7d,
                decayed_event_relevance_30d=decayed_event_relevance_30d,
                decayed_event_relevance_0_3d=decayed_event_relevance_0_3d,
                decayed_event_relevance_4_10d=decayed_event_relevance_4_10d,
                decayed_event_relevance_11_30d=decayed_event_relevance_11_30d,
                days_since_last_signal=days_since_last_signal,
                days_since_last_dilution_signal=days_since_last_dilution_signal,
                days_since_last_warrant_signal=days_since_last_warrant_signal,
                days_since_last_capital_raising_signal=days_since_last_capital_raising_signal,
                form_8k_count_30d=form_8k_count_30d,
                form_periodic_count_30d=form_periodic_count_30d,
                form_registration_count_30d=form_registration_count_30d,
                form_prospectus_count_30d=form_prospectus_count_30d,
                days_since_last_8k=days_since_last_8k,
                days_since_last_periodic=days_since_last_periodic,
                days_since_last_registration=days_since_last_registration,
                days_since_last_prospectus=days_since_last_prospectus,
                latest_signal_is_dilution=int("dilution" in latest_signal_topics),
                latest_signal_is_warrant=int("warrants" in latest_signal_topics),
                latest_signal_is_capital_raising=int("capital_raising" in latest_signal_topics),
                latest_signal_is_8k=int(latest_signal_family == "8k"),
                latest_signal_is_periodic=int(latest_signal_family == "periodic"),
                latest_signal_is_registration=int(latest_signal_family == "registration"),
                latest_signal_is_prospectus=int(latest_signal_family == "prospectus"),
                post_signal_return_pct=post_signal_return_pct,
                structural_primary_bias=forecast_payload.get("primary_bias"),
                structural_downside_1_20d_pct=forecast_payload.get("downside_probability_1_20d_pct", {}).get("value"),
                structural_upside_1_20d_pct=forecast_payload.get("upside_probability_1_20d_pct", {}).get("value"),
                forward_return_1_5d_pct=label_row.get("forward_return_1_5d_pct"),
                forward_return_5_20d_pct=label_row.get("forward_return_5_20d_pct"),
                forward_return_20_60d_pct=label_row.get("forward_return_20_60d_pct"),
                label_up_1_5d=label_row.get("label_up_1_5d"),
                label_up_5_20d=label_row.get("label_up_5_20d"),
                label_up_20_60d=label_row.get("label_up_20_60d"),
            )
        )

    return TrainingDatasetResponse(
        security_id=market_features_payload["security_id"],
        ticker=market_features_payload["ticker"],
        snapshot_version=market_features_payload["snapshot_version"],
        as_of_time=market_features_payload["as_of_time"],
        dataset_stage="training_dataset_v1",
        row_count=len(rows),
        rows=rows,
        data_quality_flags=[
            DataQualityFlag(
                code="TRAINING_DATASET_V1",
                severity=QualitySeverity.WARNING,
                message="El training dataset v1 alinea mercado, labels y filings, pero todavía no incorpora split train/validation/test ni selección final de features.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{market_features_payload['security_id']}/{market_features_payload['snapshot_version']}/training-dataset",
    )


def write_training_dataset(output_path: Path, response: TrainingDatasetResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
