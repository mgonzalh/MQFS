from __future__ import annotations

from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    DomainValue,
    PredictiveMilestone,
    PredictiveReadinessResponse,
    PredictiveRequirement,
    QualitySeverity,
    SemanticStatus,
)


def _find_metric(metrics: list[dict], split_name: str) -> dict | None:
    return next((metric for metric in metrics if metric.get("split_name") == split_name), None)


def build_predictive_readiness(
    capital_payload: dict,
    treasury_payload: dict,
    forecast_payload: dict,
    trained_model_payload: dict,
    walk_forward_payload: dict,
    model_comparison_payload: dict,
) -> PredictiveReadinessResponse:
    security_id = capital_payload["security_id"]
    snapshot_version = capital_payload["snapshot_version"]
    as_of_time = capital_payload["as_of_time"]
    test_metric = _find_metric(trained_model_payload["metrics"], "test")
    average_accuracy = walk_forward_payload.get("average_accuracy")
    best_test_model_id = model_comparison_payload.get("best_test_model_id")
    model_beats_baseline = best_test_model_id == "trained_logistic_v1"
    market_model_ready = bool(
        model_beats_baseline
        and test_metric
        and test_metric.get("accuracy") is not None
        and average_accuracy is not None
        and test_metric["accuracy"] >= 0.55
        and average_accuracy >= 0.55
    )

    readiness_stage = "market_model_ready" if market_model_ready else "market_model_pending"
    backtest_status = DomainValue(
        semantic_status=SemanticStatus.INFERRED,
        value="disponible pero insuficiente" if not market_model_ready else "disponible y suficiente",
        assumptions=[
            "Ya existe una evaluación walk-forward temporal y comparación frente a baseline.",
            (
                "La señal entrenada todavía no supera de forma consistente a la baseline heurística "
                "fuera de muestra."
                if not market_model_ready
                else "La señal entrenada supera el umbral mínimo frente a baseline fuera de muestra."
            ),
        ],
        confidence_score=0.84 if not market_model_ready else 0.9,
    )
    deployment_recommendation = DomainValue(
        semantic_status=SemanticStatus.INFERRED,
        value=(
            "mantener en shadow; el forecast público debe seguir degradado hasta superar baseline y walk-forward"
            if not market_model_ready
            else "apto para activar forecast cuantitativo v1 con monitoreo estrecho"
        ),
        assumptions=[
            "El modelo entrenado y la comparación ya existen en el pipeline reproducible.",
            (
                "El modelo actual no gana en test frente a la baseline heurística y el walk-forward medio sigue por debajo del umbral operativo."
                if not market_model_ready
                else "La señal entrenada ya cumple el umbral mínimo y puede pasar a una activación controlada."
            ),
        ],
        confidence_score=0.9 if not market_model_ready else 0.76,
    )
    data_quality_message = (
        "La readiness predictiva sigue bloqueada por rendimiento insuficiente fuera de muestra; el pipeline ya existe, pero el modelo entrenado no debe promoverse todavía."
        if not market_model_ready
        else "La readiness predictiva cumple el umbral mínimo para una activación controlada del forecast cuantitativo."
    )

    return PredictiveReadinessResponse(
        security_id=security_id,
        snapshot_version=snapshot_version,
        as_of_time=as_of_time,
        readiness_stage=readiness_stage,
        training_data_status=DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value="parcial",
            assumptions=[
                "Ya existe un primer dataset diario que alinea mercado, labels y señales de filings.",
                "El siguiente paso es endurecer la selección temporal de features y eliminar señales constantes o poco informativas antes de iterar modelos.",
            ],
            confidence_score=0.78,
        ),
        market_history_status=DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value="integrado de forma provisional",
            assumptions=[
                "El histórico OHLCV diario ya está disponible en una fuente provisional de mercado.",
                "Todavía falta mover esa fuente a una integración validada para uso de producción.",
            ],
            confidence_score=0.81,
        ),
        feature_pipeline_status=DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value="parcial",
            assumptions=[
                "Ya están estructurados drivers de dilución, liquidez y filings.",
                "Ya existen primeras features de mercado, pero todavía faltan features de reacción post-evento y limpieza de variables estructurales para que varíen por fecha.",
            ],
            confidence_score=0.74,
        ),
        backtest_status=backtest_status,
        deployment_recommendation=deployment_recommendation,
        required_datasets=[
            PredictiveRequirement(
                requirement_id="market_ohlcv_history",
                title="Histórico OHLCV ajustado",
                status="partial",
                summary="El histórico OHLCV diario ya está integrado de forma provisional, pero falta validarlo como fuente de producción y revisar ajustes corporativos.",
            ),
            PredictiveRequirement(
                requirement_id="event_aligned_filings",
                title="Eventos y filings alineados en tiempo",
                status="partial",
                summary="La capa de filings ya existe, pero todavía falta alinear la reacción temporal del mercado tras cada evento.",
            ),
            PredictiveRequirement(
                requirement_id="labels_by_horizon",
                title="Etiquetas por horizonte",
                status="partial",
                summary="Ya podemos construir labels como retorno 1–5d, 5–20d y 20–60d, pero aún falta unirlas al dataset final de entrenamiento.",
            ),
        ],
        required_features=[
            PredictiveRequirement(
                requirement_id="dilution_liquidity_features",
                title="Features de dilución y liquidez",
                status="ready",
                summary="Ya existen runway, overhang, capacidad ATM y monetización de warrants como señal estructural.",
            ),
            PredictiveRequirement(
                requirement_id="market_microstructure_features",
                title="Features de mercado",
                status="partial",
                summary="Ya existen retornos y volatilidad básicas, pero faltan momentum más rico, gaps, volumen anómalo y microestructura adicional.",
            ),
            PredictiveRequirement(
                requirement_id="post_event_response_features",
                title="Features de reacción post-evento",
                status="missing",
                summary="Todavía no medimos cómo responde el mercado tras 8-K, 10-Q, ATM o ejercicios de warrants.",
            ),
        ],
        milestones=[
            PredictiveMilestone(
                milestone_id="structural_signal_v1",
                title="Señal estructural explicativa",
                status="completed",
                summary="Completada: liquidez, dilución, filings y escenarios ya alimentan una lectura probabilística heurística.",
            ),
            PredictiveMilestone(
                milestone_id="market_dataset_v1",
                title="Dataset de mercado alineado",
                status="in_progress",
                summary="En curso: ya existe un training dataset v1 reproducible, pero todavía falta sanear variables estructurales constantes y enriquecer señales de evento por fecha.",
            ),
            PredictiveMilestone(
                milestone_id="backtest_and_calibration",
                title="Backtest y calibración",
                status="in_progress",
                summary="Ya existe entrenamiento temporal, walk-forward y comparación contra baseline, pero la precisión fuera de muestra sigue siendo insuficiente para promover el forecast.",
            ),
        ],
        data_quality_flags=[
            DataQualityFlag(
                code="PREDICTIVE_V2_PENDING_MODEL_PROMOTION",
                severity=QualitySeverity.WARNING,
                message=data_quality_message,
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{security_id}/{snapshot_version}/predictive-readiness",
    )


def write_predictive_readiness(output_path: Path, response: PredictiveReadinessResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
