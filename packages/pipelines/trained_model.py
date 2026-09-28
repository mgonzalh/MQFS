from __future__ import annotations

import math
from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    QualitySeverity,
    TrainedModelComponent,
    TrainedModelFeatureWeight,
    TrainedModelMetric,
    TrainedModelResponse,
)
from packages.pipelines.model_candidates import get_candidate_spec_by_id, get_candidate_specs


DEFAULT_THRESHOLD = 0.5
THRESHOLD_GRID = [0.45, 0.5, 0.55, 0.6]
L2_GRID = [0.0, 0.01, 0.1]


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _select_split_rows(rows: list[dict], window: dict) -> list[dict]:
    return [row for row in rows if window["start_date"] <= row["date"] <= window["end_date"]]


def _build_matrix(
    rows: list[dict],
    features: list[str],
    means: dict[str, float] | None = None,
    stds: dict[str, float] | None = None,
):
    clean_rows: list[dict] = []
    for row in rows:
        if row.get("label_up_1_5d") is None:
            continue
        if any(row.get(feature) is None for feature in features):
            continue
        clean_rows.append(row)

    if not clean_rows:
        if means is None:
            means = {feature: 0.0 for feature in features}
        if stds is None:
            stds = {feature: 1.0 for feature in features}
        return clean_rows, [], [], means, stds

    if means is None or stds is None:
        means = {feature: sum(float(row[feature]) for row in clean_rows) / len(clean_rows) for feature in features}
        stds = {}
        for feature in features:
            variance = sum((float(row[feature]) - means[feature]) ** 2 for row in clean_rows) / max(len(clean_rows), 1)
            stds[feature] = math.sqrt(variance) if variance > 0 else 1.0

    matrix = []
    labels = []
    for row in clean_rows:
        vector = []
        for feature in features:
            std = stds[feature] if stds[feature] != 0 else 1.0
            vector.append((float(row[feature]) - means[feature]) / std)
        matrix.append(vector)
        labels.append(1.0 if row["label_up_1_5d"] else 0.0)
    return clean_rows, matrix, labels, means, stds


def _train_logistic(
    matrix: list[list[float]],
    labels: list[float],
    *,
    learning_rate: float = 0.05,
    epochs: int = 800,
    l2: float = 0.0,
):
    weights = [0.0 for _ in matrix[0]] if matrix else []
    intercept = 0.0
    n = len(matrix)
    if n == 0:
        return intercept, weights
    for _ in range(epochs):
        grad_w = [0.0 for _ in weights]
        grad_b = 0.0
        for vector, y in zip(matrix, labels):
            score = intercept + sum(w * x for w, x in zip(weights, vector))
            pred = _sigmoid(score)
            error = pred - y
            grad_b += error
            for idx, x in enumerate(vector):
                grad_w[idx] += error * x
        intercept -= learning_rate * grad_b / n
        for idx in range(len(weights)):
            weights[idx] -= learning_rate * ((grad_w[idx] / n) + l2 * weights[idx])
    return intercept, weights


def _evaluate(
    split_name: str,
    matrix: list[list[float]],
    labels: list[float],
    intercept: float,
    weights: list[float],
    threshold: float = DEFAULT_THRESHOLD,
) -> TrainedModelMetric:
    if not matrix:
        return TrainedModelMetric(split_name=split_name, row_count=0, accuracy=None, predicted_positive_rate=None, actual_positive_rate=None)
    predictions = []
    for vector in matrix:
        prob = _sigmoid(intercept + sum(w * x for w, x in zip(weights, vector)))
        predictions.append(prob >= threshold)
    correct = sum(int(pred == bool(label)) for pred, label in zip(predictions, labels))
    predicted_positive_rate = sum(int(pred) for pred in predictions) / len(predictions)
    actual_positive_rate = sum(labels) / len(labels)
    return TrainedModelMetric(
        split_name=split_name,
        row_count=len(matrix),
        accuracy=round(correct / len(matrix), 4),
        predicted_positive_rate=round(predicted_positive_rate, 4),
        actual_positive_rate=round(actual_positive_rate, 4),
    )


def _probabilities(matrix: list[list[float]], intercept: float, weights: list[float]) -> list[float]:
    return [_sigmoid(intercept + sum(w * x for w, x in zip(weights, vector))) for vector in matrix]


def _metric_from_probabilities(split_name: str, probabilities: list[float], labels: list[float], threshold: float) -> TrainedModelMetric:
    if not probabilities:
        return TrainedModelMetric(split_name=split_name, row_count=0, accuracy=None, predicted_positive_rate=None, actual_positive_rate=None)
    predictions = [prob >= threshold for prob in probabilities]
    correct = sum(int(pred == bool(label)) for pred, label in zip(predictions, labels))
    predicted_positive_rate = sum(int(pred) for pred in predictions) / len(predictions)
    actual_positive_rate = sum(labels) / len(labels)
    return TrainedModelMetric(
        split_name=split_name,
        row_count=len(probabilities),
        accuracy=round(correct / len(probabilities), 4),
        predicted_positive_rate=round(predicted_positive_rate, 4),
        actual_positive_rate=round(actual_positive_rate, 4),
    )


def _classification_diagnostics(matrix: list[list[float]], labels: list[float], intercept: float, weights: list[float], threshold: float) -> dict[str, float] | None:
    if not matrix:
        return None
    tp = tn = fp = fn = 0
    for vector, label in zip(matrix, labels):
        pred = _sigmoid(intercept + sum(w * x for w, x in zip(weights, vector))) >= threshold
        actual = bool(label)
        if pred and actual:
            tp += 1
        elif pred and not actual:
            fp += 1
        elif not pred and actual:
            fn += 1
        else:
            tn += 1

    total = tp + tn + fp + fn
    accuracy = (tp + tn) / total if total else 0.0
    predicted_positive_rate = (tp + fp) / total if total else 0.0
    actual_positive_rate = (tp + fn) / total if total else 0.0
    tpr = tp / (tp + fn) if (tp + fn) else 0.0
    tnr = tn / (tn + fp) if (tn + fp) else 0.0
    balanced_accuracy = (tpr + tnr) / 2.0
    denominator = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    mcc = ((tp * tn) - (fp * fn)) / denominator if denominator else 0.0
    return {
        "accuracy": accuracy,
        "predicted_positive_rate": predicted_positive_rate,
        "actual_positive_rate": actual_positive_rate,
        "balanced_accuracy": balanced_accuracy,
        "mcc": mcc,
    }


def _selection_score(metric: TrainedModelMetric, diagnostics: dict[str, float] | None, feature_count: int) -> float:
    if (
        metric.accuracy is None
        or metric.predicted_positive_rate is None
        or metric.actual_positive_rate is None
        or diagnostics is None
    ):
        return float("-inf")
    calibration_gap = abs(metric.predicted_positive_rate - metric.actual_positive_rate)
    complexity_penalty = (
        feature_count * 0.003
        + max(feature_count - 8, 0) * 0.0125
    )
    return (
        0.5 * diagnostics["balanced_accuracy"]
        + 0.3 * diagnostics["mcc"]
        + 0.2 * metric.accuracy
        - (0.15 * calibration_gap)
        - complexity_penalty
    )


def _calibration_gap(metric: TrainedModelMetric) -> float:
    if metric.predicted_positive_rate is None or metric.actual_positive_rate is None:
        return float("inf")
    return abs(metric.predicted_positive_rate - metric.actual_positive_rate)


def _temporal_robustness_score(rows: list[dict], features: list[str], l2_value: float, threshold: float) -> float:
    if len(rows) < 120:
        return float("-inf")

    train_min = max(80, int(len(rows) * 0.55))
    test_size = max(20, int(len(rows) * 0.15))
    step = test_size
    window_scores: list[float] = []

    start = train_min
    while start + test_size <= len(rows):
        train_rows = rows[:start]
        test_rows = rows[start:start + test_size]
        _, train_matrix, train_labels, means, stds = _build_matrix(train_rows, features)
        _, test_matrix, test_labels, _, _ = _build_matrix(test_rows, features, means, stds)
        if not train_matrix or not test_matrix:
            start += step
            continue
        intercept, weights = _train_logistic(train_matrix, train_labels, l2=l2_value, epochs=250)
        predictions = []
        for vector in test_matrix:
            prob = _sigmoid(intercept + sum(w * x for w, x in zip(weights, vector)))
            predictions.append(prob >= threshold)
        tp = tn = fp = fn = 0
        for pred, label in zip(predictions, test_labels):
            actual = bool(label)
            if pred and actual:
                tp += 1
            elif pred and not actual:
                fp += 1
            elif not pred and actual:
                fn += 1
            else:
                tn += 1
        tpr = tp / (tp + fn) if (tp + fn) else 0.0
        tnr = tn / (tn + fp) if (tn + fp) else 0.0
        balanced_accuracy = (tpr + tnr) / 2.0
        predicted_positive_rate = sum(int(pred) for pred in predictions) / len(predictions)
        actual_positive_rate = sum(test_labels) / len(test_labels)
        gap = abs(predicted_positive_rate - actual_positive_rate)
        window_scores.append(balanced_accuracy - (0.15 * gap))
        start += step

    if not window_scores:
        return float("-inf")
    return sum(window_scores) / len(window_scores)


def _fit_feature_candidate(candidate: dict, train_rows: list[dict], validation_rows: list[dict], test_rows: list[dict]) -> dict | None:
    features = candidate["features"]
    _, train_matrix, train_labels, means, stds = _build_matrix(train_rows, features)
    _, validation_matrix, validation_labels, _, _ = _build_matrix(validation_rows, features, means, stds)
    _, test_matrix, test_labels, _, _ = _build_matrix(test_rows, features, means, stds)
    if not train_matrix or not validation_matrix or not test_matrix:
        return None

    best_result: dict | None = None
    for l2_value in candidate.get("l2_grid", L2_GRID):
        intercept, weights = _train_logistic(train_matrix, train_labels, l2=l2_value)
        for threshold in candidate.get("threshold_grid", THRESHOLD_GRID):
            train_metric = _evaluate("train", train_matrix, train_labels, intercept, weights, threshold)
            validation_metric = _evaluate("validation", validation_matrix, validation_labels, intercept, weights, threshold)
            test_metric = _evaluate("test", test_matrix, test_labels, intercept, weights, threshold)
            validation_diagnostics = _classification_diagnostics(validation_matrix, validation_labels, intercept, weights, threshold)
            temporal_robustness = _temporal_robustness_score(train_rows + validation_rows, features, l2_value, threshold)
            selection_score = (
                0.65 * _selection_score(validation_metric, validation_diagnostics, len(features))
                + 0.35 * temporal_robustness
            )
            result = {
                "candidate": candidate,
                "intercept": intercept,
                "weights": weights,
                "means": means,
                "stds": stds,
                "features": features,
                "metrics": [train_metric, validation_metric, test_metric],
                "selection_score": selection_score,
                "temporal_robustness_score": temporal_robustness,
                "decision_threshold": threshold,
                "regularization_strength": l2_value,
            }
            if best_result is None or (
                result["selection_score"],
                result["metrics"][1].accuracy or float("-inf"),
                result["metrics"][2].accuracy or float("-inf"),
            ) > (
                best_result["selection_score"],
                best_result["metrics"][1].accuracy or float("-inf"),
                best_result["metrics"][2].accuracy or float("-inf"),
            ):
                best_result = result

    return best_result


def _fit_ensemble_candidate(candidate: dict, train_rows: list[dict], validation_rows: list[dict], test_rows: list[dict]) -> dict | None:
    component_ids = candidate.get("components", [])
    component_specs = [get_candidate_spec_by_id(component_id) for component_id in component_ids]
    if any(spec is None for spec in component_specs):
        return None

    component_results = []
    for spec in component_specs:
        if spec.get("kind") == "ensemble":
            continue
        result = _fit_feature_candidate(spec, train_rows, validation_rows, test_rows)
        if result is None:
            return None
        component_results.append(result)

    union_features: list[str] = []
    for result in component_results:
        features = result["features"]
        union_features.extend(feature for feature in features if feature not in union_features)

    def _common_rows(split_rows: list[dict]) -> list[dict]:
        return [
            row
            for row in split_rows
            if row.get("label_up_1_5d") is not None
            and all(row.get(feature) is not None for feature in union_features)
        ]

    common_train_rows = _common_rows(train_rows)
    common_validation_rows = _common_rows(validation_rows)
    common_test_rows = _common_rows(test_rows)
    if not common_train_rows or not common_validation_rows or not common_test_rows:
        return None

    train_labels = [1.0 if row["label_up_1_5d"] else 0.0 for row in common_train_rows]
    validation_labels = [1.0 if row["label_up_1_5d"] else 0.0 for row in common_validation_rows]
    test_labels = [1.0 if row["label_up_1_5d"] else 0.0 for row in common_test_rows]

    train_probabilities = []
    validation_probabilities = []
    test_probabilities = []
    for result in component_results:
        _, train_matrix, _, _, _ = _build_matrix(common_train_rows, result["features"], result["means"], result["stds"])
        _, validation_matrix, _, _, _ = _build_matrix(common_validation_rows, result["features"], result["means"], result["stds"])
        _, test_matrix, _, _, _ = _build_matrix(common_test_rows, result["features"], result["means"], result["stds"])
        train_probabilities.append(_probabilities(train_matrix, result["intercept"], result["weights"]))
        validation_probabilities.append(_probabilities(validation_matrix, result["intercept"], result["weights"]))
        test_probabilities.append(_probabilities(test_matrix, result["intercept"], result["weights"]))

    if not validation_probabilities or not validation_labels or not test_labels or not train_labels:
        return None

    best_result: dict | None = None
    alpha_grid = candidate.get("alpha_grid", [0.5])
    for alpha in alpha_grid:
        blended_train = [
            alpha * train_probabilities[0][idx] + (1 - alpha) * train_probabilities[1][idx]
            for idx in range(len(train_probabilities[0]))
        ]
        blended_validation = [
            alpha * validation_probabilities[0][idx] + (1 - alpha) * validation_probabilities[1][idx]
            for idx in range(len(validation_probabilities[0]))
        ]
        blended_test = [
            alpha * test_probabilities[0][idx] + (1 - alpha) * test_probabilities[1][idx]
            for idx in range(len(test_probabilities[0]))
        ]
        for threshold in candidate.get("threshold_grid", THRESHOLD_GRID):
            train_metric = _metric_from_probabilities("train", blended_train, train_labels, threshold)
            validation_metric = _metric_from_probabilities("validation", blended_validation, validation_labels, threshold)
            test_metric = _metric_from_probabilities("test", blended_test, test_labels, threshold)
            validation_diagnostics = _classification_diagnostics(
                [[prob] for prob in blended_validation],
                validation_labels,
                0.0,
                [1.0],
                threshold,
            )
            temporal_robustness = sum(result["temporal_robustness_score"] for result in component_results) / len(component_results)
            selection_score = (
                0.65 * _selection_score(validation_metric, validation_diagnostics, len(union_features))
                + 0.35 * temporal_robustness
            )
            result = {
                "candidate": candidate,
                "intercept": 0.0,
                "weights": [],
                "means": {},
                "stds": {},
                "features": union_features,
                "metrics": [train_metric, validation_metric, test_metric],
                "selection_score": selection_score,
                "temporal_robustness_score": temporal_robustness,
                "decision_threshold": threshold,
                "regularization_strength": 0.0,
                "ensemble_alpha": alpha,
                "component_results": component_results,
            }
            if best_result is None or (
                result["selection_score"],
                result["metrics"][1].accuracy or float("-inf"),
                result["metrics"][2].accuracy or float("-inf"),
            ) > (
                best_result["selection_score"],
                best_result["metrics"][1].accuracy or float("-inf"),
                best_result["metrics"][2].accuracy or float("-inf"),
            ):
                best_result = result

    return best_result


def _fit_candidate(candidate: dict, train_rows: list[dict], validation_rows: list[dict], test_rows: list[dict]) -> dict | None:
    if candidate.get("kind") == "ensemble":
        return _fit_ensemble_candidate(candidate, train_rows, validation_rows, test_rows)
    return _fit_feature_candidate(candidate, train_rows, validation_rows, test_rows)


def build_trained_model(training_dataset_payload: dict, training_split_payload: dict) -> TrainedModelResponse:
    rows = training_dataset_payload["rows"]
    windows = {window["split_name"]: window for window in training_split_payload["windows"]}

    train_rows = _select_split_rows(rows, windows["train"])
    validation_rows = _select_split_rows(rows, windows["validation"])
    test_rows = _select_split_rows(rows, windows["test"])

    fitted_candidates = [
        candidate_result
        for candidate_result in (
            _fit_candidate(candidate, train_rows, validation_rows, test_rows)
            for candidate in get_candidate_specs()
        )
        if candidate_result is not None
    ]

    best_candidate = max(
        fitted_candidates,
        key=lambda result: (
            result["selection_score"],
            result["metrics"][1].accuracy or float("-inf"),
            -len(result["features"]),
        ),
    )
    candidate = best_candidate["candidate"]

    return TrainedModelResponse(
        security_id=training_dataset_payload["security_id"],
        ticker=training_dataset_payload["ticker"],
        snapshot_version=training_dataset_payload["snapshot_version"],
        as_of_time=training_dataset_payload["as_of_time"],
        model_stage="trained_model_v1",
        model_name="logistic_regression_feature_selected_v2",
        label_horizon="1_5d",
        selected_candidate_id=candidate["candidate_id"],
        selected_feature_names=best_candidate["features"],
        selection_strategy="selección por balanced accuracy, MCC, calibración, robustez temporal interna y penalización adicional de complejidad",
        regularization_strength=float(best_candidate["regularization_strength"]),
        validation_selection_score=round(best_candidate["selection_score"], 6),
        decision_threshold=float(best_candidate["decision_threshold"]),
        intercept=round(best_candidate["intercept"], 6),
        component_models=[
            TrainedModelComponent(
                component_id=result["candidate"]["candidate_id"],
                feature_names=result["features"],
                regularization_strength=float(result["regularization_strength"]),
                mixing_weight=(
                    float(best_candidate["ensemble_alpha"])
                    if idx == 0
                    else float(1 - best_candidate["ensemble_alpha"])
                ),
            )
            for idx, result in enumerate(best_candidate.get("component_results", []))
        ],
        feature_weights=[
            TrainedModelFeatureWeight(
                feature_name=feature,
                weight=round(weight, 6),
                mean=round(best_candidate["means"][feature], 6),
                std=round(best_candidate["stds"][feature], 6),
            )
            for feature, weight in zip(candidate["features"], best_candidate["weights"])
        ] if best_candidate["weights"] else [
            TrainedModelFeatureWeight(
                feature_name=f"{component_result['candidate']['candidate_id']}::{feature_name}",
                weight=round(weight.weight, 6),
                mean=round(weight.mean, 6),
                std=round(weight.std, 6),
            )
            for component_result in best_candidate.get("component_results", [])
            for feature_name, weight in zip(
                component_result["features"],
                [
                    TrainedModelFeatureWeight(
                        feature_name=feature,
                        weight=round(component_weight, 6),
                        mean=round(component_result["means"][feature], 6),
                        std=round(component_result["stds"][feature], 6),
                    )
                    for feature, component_weight in zip(component_result["features"], component_result["weights"])
                ],
            )
        ],
        metrics=best_candidate["metrics"],
        data_quality_flags=[
            DataQualityFlag(
                code="TRAINED_MODEL_V1",
                severity=QualitySeverity.WARNING,
                message="El modelo entrenado v1 ya selecciona automáticamente una familia de features candidata, pero todavía no constituye un modelo listo para producción.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{training_dataset_payload['security_id']}/{training_dataset_payload['snapshot_version']}/trained-model",
    )


def write_trained_model(output_path: Path, response: TrainedModelResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
