from __future__ import annotations

import math
from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    QualitySeverity,
    WalkForwardEvaluationResponse,
    WalkForwardWindowMetric,
)


DEFAULT_FEATURES = [
    "return_2d_pct",
    "return_5d_pct",
    "return_10d_pct",
    "return_20d_pct",
    "return_60d_pct",
    "volatility_5d_pct",
    "volatility_20d_pct",
    "sma_gap_10d_pct",
    "sma_gap_20d_pct",
    "drawdown_20d_pct",
    "drawdown_60d_pct",
    "relative_volume_20d",
]


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _clean_rows(rows: list[dict], features: list[str]) -> list[dict]:
    clean = []
    for row in rows:
        if row.get("label_up_1_5d") is None:
            continue
        if any(row.get(feature) is None for feature in features):
            continue
        clean.append(row)
    return clean


def _stats(rows: list[dict], features: list[str]):
    if not rows:
        return {feature: 0.0 for feature in features}, {feature: 1.0 for feature in features}
    means = {feature: sum(float(row[feature]) for row in rows) / len(rows) for feature in features}
    stds = {}
    for feature in features:
        variance = sum((float(row[feature]) - means[feature]) ** 2 for row in rows) / max(len(rows), 1)
        stds[feature] = math.sqrt(variance) if variance > 0 else 1.0
    return means, stds


def _matrix(rows: list[dict], features: list[str], means: dict[str, float], stds: dict[str, float]):
    matrix = []
    labels = []
    for row in rows:
        vector = [((float(row[feature]) - means[feature]) / (stds[feature] or 1.0)) for feature in features]
        matrix.append(vector)
        labels.append(1.0 if row["label_up_1_5d"] else 0.0)
    return matrix, labels


def _train(
    matrix: list[list[float]],
    labels: list[float],
    feature_count: int,
    epochs: int = 500,
    learning_rate: float = 0.05,
    l2: float = 0.01,
):
    weights = [0.0 for _ in range(feature_count)]
    intercept = 0.0
    n = len(matrix)
    if n == 0:
        return intercept, weights
    for _ in range(epochs):
        grad_w = [0.0 for _ in range(feature_count)]
        grad_b = 0.0
        for vector, y in zip(matrix, labels):
            pred = _sigmoid(intercept + sum(w * x for w, x in zip(weights, vector)))
            error = pred - y
            grad_b += error
            for i, x in enumerate(vector):
                grad_w[i] += error * x
        intercept -= learning_rate * grad_b / n
        for i in range(feature_count):
            weights[i] -= learning_rate * ((grad_w[i] / n) + l2 * weights[i])
    return intercept, weights


def _evaluate(intercept: float, weights: list[float], matrix: list[list[float]], labels: list[float], threshold: float = 0.5):
    if not matrix:
        return None, None, None
    predictions = []
    for vector in matrix:
        prob = _sigmoid(intercept + sum(w * x for w, x in zip(weights, vector)))
        predictions.append(prob >= threshold)
    accuracy = sum(int(pred == bool(label)) for pred, label in zip(predictions, labels)) / len(labels)
    predicted_positive_rate = sum(int(pred) for pred in predictions) / len(predictions)
    actual_positive_rate = sum(labels) / len(labels)
    return round(accuracy, 4), round(predicted_positive_rate, 4), round(actual_positive_rate, 4)


def build_walk_forward_evaluation(training_dataset_payload: dict, trained_model_payload: dict | None = None) -> WalkForwardEvaluationResponse:
    selected_features = trained_model_payload.get("selected_feature_names", DEFAULT_FEATURES) if trained_model_payload else DEFAULT_FEATURES
    model_name = trained_model_payload.get("model_name", "logistic_regression_feature_selected_v2") if trained_model_payload else "logistic_regression_feature_selected_v2"
    decision_threshold = float(trained_model_payload.get("decision_threshold", 0.5)) if trained_model_payload else 0.5
    clean_rows = _clean_rows(training_dataset_payload["rows"], selected_features)
    total = len(clean_rows)
    if total >= 280:
        train_min = 220
        test_size = 60
        step = 60
    else:
        train_min = max(80, int(total * 0.55))
        test_size = max(20, int(total * 0.2))
        step = test_size
    windows: list[WalkForwardWindowMetric] = []

    start = train_min
    window_idx = 1
    while start + test_size <= total:
        train_rows = clean_rows[:start]
        test_rows = clean_rows[start:start + test_size]
        means, stds = _stats(train_rows, selected_features)
        train_matrix, train_labels = _matrix(train_rows, selected_features, means, stds)
        test_matrix, test_labels = _matrix(test_rows, selected_features, means, stds)
        intercept, weights = _train(train_matrix, train_labels, len(selected_features))
        accuracy, predicted_positive_rate, actual_positive_rate = _evaluate(intercept, weights, test_matrix, test_labels, decision_threshold)
        windows.append(
            WalkForwardWindowMetric(
                window_id=f"wf_{window_idx}",
                train_end_date=train_rows[-1]["date"],
                test_start_date=test_rows[0]["date"],
                test_end_date=test_rows[-1]["date"],
                train_row_count=len(train_rows),
                test_row_count=len(test_rows),
                accuracy=accuracy,
                predicted_positive_rate=predicted_positive_rate,
                actual_positive_rate=actual_positive_rate,
            )
        )
        window_idx += 1
        start += step

    average_accuracy = round(sum(window.accuracy for window in windows if window.accuracy is not None) / len(windows), 4) if windows else None

    return WalkForwardEvaluationResponse(
        security_id=training_dataset_payload["security_id"],
        ticker=training_dataset_payload["ticker"],
        snapshot_version=training_dataset_payload["snapshot_version"],
        as_of_time=training_dataset_payload["as_of_time"],
        evaluation_stage="walk_forward_v1",
        model_name=model_name,
        selected_feature_names=selected_features,
        horizon="1_5d",
        windows=windows,
        average_accuracy=average_accuracy,
        data_quality_flags=[
            DataQualityFlag(
                code="WALK_FORWARD_V1",
                severity=QualitySeverity.WARNING,
                message="La evaluación walk-forward v1 ya sigue la familia de features seleccionada por el modelo, pero todavía no incorpora tuning más rico ni recalibración dinámica.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{training_dataset_payload['security_id']}/{training_dataset_payload['snapshot_version']}/walk-forward",
    )


def write_walk_forward_evaluation(output_path: Path, response: WalkForwardEvaluationResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
