from __future__ import annotations

from packages.domain.models import (
    DataQualityFlag,
    ModelResearchCandidate,
    ModelResearchResponse,
    QualitySeverity,
)
from packages.pipelines.trained_model import _fit_feature_candidate, _select_split_rows


def build_model_research(
    *,
    training_dataset_payload: dict,
    training_split_payload: dict,
    baseline_evaluation_payload: dict,
    trained_model_payload: dict,
) -> ModelResearchResponse:
    rows = training_dataset_payload["rows"]
    windows = {window["split_name"]: window for window in training_split_payload["windows"]}
    train_rows = _select_split_rows(rows, windows["train"])
    validation_rows = _select_split_rows(rows, windows["validation"])
    test_rows = _select_split_rows(rows, windows["test"])

    leaderboard: list[ModelResearchCandidate] = []
    current_validation = next((metric for metric in trained_model_payload["metrics"] if metric["split_name"] == "validation"), None)
    current_test = next((metric for metric in trained_model_payload["metrics"] if metric["split_name"] == "test"), None)
    leaderboard.append(
        ModelResearchCandidate(
            candidate_id=trained_model_payload["selected_candidate_id"],
            label=f"Campeón actual · {trained_model_payload['selected_candidate_id']}",
            kind="ensemble" if trained_model_payload.get("component_models") else "feature",
            feature_count=len(trained_model_payload.get("selected_feature_names", [])),
            decision_threshold=trained_model_payload.get("decision_threshold"),
            regularization_strength=trained_model_payload.get("regularization_strength"),
            selection_score=trained_model_payload.get("validation_selection_score"),
            temporal_robustness_score=None,
            validation_accuracy=current_validation.get("accuracy") if current_validation else None,
            validation_predicted_positive_rate=current_validation.get("predicted_positive_rate") if current_validation else None,
            test_accuracy=current_test.get("accuracy") if current_test else None,
            test_predicted_positive_rate=current_test.get("predicted_positive_rate") if current_test else None,
            notes=["candidato seleccionado en el snapshot actual"],
        )
    )

    shortlist = [
        {
            "candidate_id": "baseline_like_v1",
            "label": "Momentum + volatilidad + eventos",
            "features": ["return_5d_pct", "volatility_20d_pct", "event_signal_count_7d"],
            "l2_grid": [0.0, 0.01, 0.1],
            "threshold_grid": [0.35, 0.4, 0.45, 0.5, 0.55],
        },
        {
            "candidate_id": "baseline_like_v2",
            "label": "Momentum + volatilidad + eventos + volumen",
            "features": ["return_5d_pct", "volatility_20d_pct", "event_signal_count_7d", "relative_volume_20d"],
            "l2_grid": [0.0, 0.01, 0.1],
            "threshold_grid": [0.35, 0.4, 0.45, 0.5, 0.55],
        },
        {
            "candidate_id": "baseline_like_v3",
            "label": "Momentum + volatilidad + recencia de eventos",
            "features": ["return_5d_pct", "volatility_20d_pct", "event_signal_count_7d", "days_since_last_signal"],
            "l2_grid": [0.0, 0.01, 0.1],
            "threshold_grid": [0.35, 0.4, 0.45, 0.5, 0.55],
        },
    ]

    for candidate in shortlist:
        result = _fit_feature_candidate(candidate, train_rows, validation_rows, test_rows)
        if result is None:
            continue
        validation_metric = next(metric for metric in result["metrics"] if metric.split_name == "validation")
        test_metric = next(metric for metric in result["metrics"] if metric.split_name == "test")
        notes: list[str] = []
        if validation_metric.predicted_positive_rate is not None and validation_metric.actual_positive_rate is not None:
            gap = abs(validation_metric.predicted_positive_rate - validation_metric.actual_positive_rate)
            if gap >= 0.2:
                notes.append("descalibración visible en validation")
        if test_metric.predicted_positive_rate is not None and test_metric.actual_positive_rate is not None:
            gap = abs(test_metric.predicted_positive_rate - test_metric.actual_positive_rate)
            if gap >= 0.2:
                notes.append("descalibración visible en test")
        leaderboard.append(
            ModelResearchCandidate(
                candidate_id=candidate["candidate_id"],
                label=candidate["label"],
                kind="feature",
                feature_count=len(result["features"]),
                decision_threshold=float(result["decision_threshold"]) if result.get("decision_threshold") is not None else None,
                regularization_strength=float(result["regularization_strength"]) if result.get("regularization_strength") is not None else None,
                selection_score=round(result["selection_score"], 6) if result.get("selection_score") is not None else None,
                temporal_robustness_score=round(result["temporal_robustness_score"], 6) if result.get("temporal_robustness_score") not in (None, float("-inf")) else None,
                validation_accuracy=validation_metric.accuracy,
                validation_predicted_positive_rate=validation_metric.predicted_positive_rate,
                test_accuracy=test_metric.accuracy,
                test_predicted_positive_rate=test_metric.predicted_positive_rate,
                notes=notes,
            )
        )

    leaderboard.sort(
        key=lambda item: (
            item.selection_score if item.selection_score is not None else float("-inf"),
            item.validation_accuracy if item.validation_accuracy is not None else float("-inf"),
            item.test_accuracy if item.test_accuracy is not None else float("-inf"),
        ),
        reverse=True,
    )

    champion = trained_model_payload.get("selected_candidate_id")
    current_champion_candidate_id = champion or (leaderboard[0].candidate_id if leaderboard else "sin_candidato")

    baseline_test = next((metric for metric in baseline_evaluation_payload["metrics"] if metric["split_name"] == "test"), None)
    trained_test = next((metric for metric in trained_model_payload["metrics"] if metric["split_name"] == "test"), None)
    baseline_test_accuracy = baseline_test.get("accuracy") if baseline_test else None
    trained_model_test_accuracy = trained_test.get("accuracy") if trained_test else None

    challenger = None
    for item in sorted(
        leaderboard,
        key=lambda candidate: (
            candidate.test_accuracy if candidate.test_accuracy is not None else float("-inf"),
            -(candidate.feature_count),
        ),
        reverse=True,
    ):
        if item.candidate_id != current_champion_candidate_id:
            challenger = item
            break

    return ModelResearchResponse(
        security_id=training_dataset_payload["security_id"],
        snapshot_version=training_dataset_payload["snapshot_version"],
        as_of_time=training_dataset_payload["as_of_time"],
        current_champion_candidate_id=current_champion_candidate_id,
        current_challenger_candidate_id=challenger.candidate_id if challenger else None,
        baseline_test_accuracy=baseline_test_accuracy,
        trained_model_test_accuracy=trained_model_test_accuracy,
        candidates=leaderboard,
        data_quality_flags=[
            DataQualityFlag(
                code="MODEL_RESEARCH_EXPLORATORY",
                severity=QualitySeverity.INFO,
                message="Esta vista de investigación compara candidatos con train/validation/test para orientar iteraciones del pipeline; no implica promoción automática del challenger.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{training_dataset_payload['security_id']}/{training_dataset_payload['snapshot_version']}/model-research",
    )
