from __future__ import annotations

from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    ModelComparisonMetric,
    ModelComparisonResponse,
    QualitySeverity,
)


def _naive_metrics(training_split_payload: dict) -> list[ModelComparisonMetric]:
    metrics = []
    actual_rates = {
        metric["split_name"]: metric["actual_positive_rate"]
        for metric in training_split_payload["reference_actual_rates"]
    }
    for split_name in ["train", "validation", "test"]:
        actual_rate = actual_rates.get(split_name)
        accuracy = max(actual_rate, 1 - actual_rate) if actual_rate is not None else None
        predicted_positive_rate = 1.0 if actual_rate is not None and actual_rate >= 0.5 else 0.0 if actual_rate is not None else None
        metrics.append(
            ModelComparisonMetric(
                model_id="naive_majority_class",
                model_label="Naïve majority class",
                split_name=split_name,
                accuracy=round(accuracy, 4) if accuracy is not None else None,
                predicted_positive_rate=predicted_positive_rate,
                actual_positive_rate=actual_rate,
            )
        )
    return metrics


def _from_metrics(model_id: str, model_label: str, metrics_payload: list[dict]) -> list[ModelComparisonMetric]:
    return [
        ModelComparisonMetric(
            model_id=model_id,
            model_label=model_label,
            split_name=metric["split_name"],
            accuracy=metric.get("accuracy"),
            predicted_positive_rate=metric.get("predicted_positive_rate"),
            actual_positive_rate=metric.get("actual_positive_rate"),
        )
        for metric in metrics_payload
    ]


def _best_model_id(metrics: list[ModelComparisonMetric], split_name: str) -> str:
    candidates = [metric for metric in metrics if metric.split_name == split_name and metric.accuracy is not None]
    best = max(candidates, key=lambda metric: metric.accuracy)
    return best.model_id


def build_model_comparison(
    baseline_payload: dict,
    trained_model_payload: dict,
    training_split_payload: dict,
) -> ModelComparisonResponse:
    metrics = []
    metrics.extend(_from_metrics("heuristic_baseline_v1", "Baseline heurística", baseline_payload["metrics"]))
    metrics.extend(_from_metrics("trained_logistic_v1", "Modelo entrenado v1", trained_model_payload["metrics"]))
    metrics.extend(_naive_metrics(training_split_payload))

    return ModelComparisonResponse(
        security_id=trained_model_payload["security_id"],
        ticker=trained_model_payload["ticker"],
        snapshot_version=trained_model_payload["snapshot_version"],
        as_of_time=trained_model_payload["as_of_time"],
        comparison_stage="model_comparison_v1",
        horizon="1_5d",
        best_validation_model_id=_best_model_id(metrics, "validation"),
        best_test_model_id=_best_model_id(metrics, "test"),
        metrics=metrics,
        data_quality_flags=[
            DataQualityFlag(
                code="MODEL_COMPARISON_V1",
                severity=QualitySeverity.WARNING,
                message="La comparación v1 contrasta un modelo entrenado, una baseline heurística y una referencia naïve; todavía faltan modelos alternativos y métricas más ricas.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{trained_model_payload['security_id']}/{trained_model_payload['snapshot_version']}/model-comparison",
    )


def write_model_comparison(output_path: Path, response: ModelComparisonResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
