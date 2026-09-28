from __future__ import annotations

from pathlib import Path

from packages.domain.models import (
    BaselineEvaluationResponse,
    BaselineMetric,
    DataQualityFlag,
    QualitySeverity,
)


def _score_row(row: dict) -> bool:
    momentum = row.get("return_5d_pct")
    volatility = row.get("volatility_20d_pct")
    signal_count = row.get("event_signal_count_7d", 0)
    if momentum is None or volatility is None:
        return False
    return momentum > 0 and volatility < 12 and signal_count <= 1


def _metric(split_name: str, rows: list[dict]) -> BaselineMetric:
    if not rows:
        return BaselineMetric(split_name=split_name, horizon="1_5d", row_count=0, accuracy=None, predicted_positive_rate=None, actual_positive_rate=None)
    predictions = [_score_row(row) for row in rows]
    actuals = [row["label_up_1_5d"] for row in rows]
    correct = sum(int(pred == actual) for pred, actual in zip(predictions, actuals))
    predicted_positive_rate = sum(int(pred) for pred in predictions) / len(predictions)
    actual_positive_rate = sum(int(actual) for actual in actuals) / len(actuals)
    return BaselineMetric(
        split_name=split_name,
        horizon="1_5d",
        row_count=len(rows),
        accuracy=round(correct / len(rows), 4),
        predicted_positive_rate=round(predicted_positive_rate, 4),
        actual_positive_rate=round(actual_positive_rate, 4),
    )


def build_baseline_evaluation(training_dataset_payload: dict, training_split_payload: dict) -> BaselineEvaluationResponse:
    rows = [row for row in training_dataset_payload["rows"] if row.get("label_up_1_5d") is not None]
    windows = training_split_payload["windows"]
    metrics: list[BaselineMetric] = []
    for window in windows:
        split_rows = [row for row in rows if window["start_date"] <= row["date"] <= window["end_date"]]
        metrics.append(_metric(window["split_name"], split_rows))

    return BaselineEvaluationResponse(
        security_id=training_dataset_payload["security_id"],
        ticker=training_dataset_payload["ticker"],
        snapshot_version=training_dataset_payload["snapshot_version"],
        as_of_time=training_dataset_payload["as_of_time"],
        evaluation_stage="baseline_evaluation_v1",
        baseline_name="momentum_volatility_signal_baseline",
        metrics=metrics,
        data_quality_flags=[
            DataQualityFlag(
                code="BASELINE_EVAL_V1",
                severity=QualitySeverity.WARNING,
                message="La baseline v1 es solo una regla heurística sobre momentum, volatilidad y eventos; no representa aún un modelo entrenado.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{training_dataset_payload['security_id']}/{training_dataset_payload['snapshot_version']}/baseline-evaluation",
    )


def write_baseline_evaluation(output_path: Path, response: BaselineEvaluationResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
