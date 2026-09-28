from __future__ import annotations

from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    DomainValue,
    ForecastDriverScore,
    ForecastPackageResponse,
    ForecastScenario,
    QualitySeverity,
    SemanticStatus,
)


def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def _bucket(probability: float) -> str:
    if probability >= 0.6:
        return "high"
    if probability >= 0.35:
        return "medium"
    return "low"


def _label(probability: float) -> str:
    if probability >= 0.65:
        return "alta"
    if probability >= 0.5:
        return "media-alta"
    if probability >= 0.35:
        return "media"
    if probability >= 0.2:
        return "baja-media"
    return "baja"


def build_forecast_package(capital_payload: dict, treasury_payload: dict) -> ForecastPackageResponse:
    overhang = capital_payload["warrant_overhang_ratio"]["value"]
    runway = treasury_payload["runway_months"]["value"]
    atm_capacity = treasury_payload["atm_capacity_max_gross_sales"]["value"]
    observed_warrant_proceeds = treasury_payload["observed_warrant_gross_proceeds"]["value"]
    estimated_capacity = treasury_payload["estimated_total_near_term_financing_capacity"]["value"]

    if isinstance(overhang, (int, float)) and isinstance(runway, (int, float)):
        runway_risk = _clamp((6.0 - runway) / 6.0, 0.0, 1.0)
        overhang_risk = _clamp((overhang - 0.25) / 0.5, 0.0, 1.0)
        atm_relief = _clamp(((atm_capacity or 0.0) / 10.0), 0.0, 1.0) if isinstance(atm_capacity, (int, float)) else 0.0
        warrant_relief = _clamp(((observed_warrant_proceeds or 0.0) / 5.0), 0.0, 1.0) if isinstance(observed_warrant_proceeds, (int, float)) else 0.0
        financing_optionality = _clamp(((estimated_capacity or 0.0) / 12.0), 0.0, 1.0) if isinstance(estimated_capacity, (int, float)) else 0.0

        downside_1_20 = _clamp(0.34 + 0.28 * runway_risk + 0.24 * overhang_risk - 0.08 * atm_relief - 0.05 * warrant_relief, 0.1, 0.85)
        upside_1_20 = _clamp(0.18 + 0.10 * atm_relief + 0.06 * warrant_relief - 0.08 * runway_risk - 0.07 * overhang_risk, 0.05, 0.55)
        downside_20_60 = _clamp(0.28 + 0.15 * runway_risk + 0.13 * overhang_risk - 0.10 * financing_optionality, 0.1, 0.75)
        upside_20_60 = _clamp(0.22 + 0.12 * financing_optionality + 0.06 * warrant_relief - 0.05 * runway_risk, 0.08, 0.65)

        primary_bias = "downside" if overhang >= 0.5 and runway < 6 else "neutral"
        confidence_label = "medium"
        prediction_readiness = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value="pre-modelo entrenado",
            assumptions=[
                "La salida actual combina drivers estructurales y reglas heurísticas, no retornos entrenados sobre histórico de mercado.",
                "Faltan series temporales de precio/volumen y backtesting para considerar el sistema como modelo predictivo validado.",
            ],
            confidence_score=0.72,
        )
        horizon_1_20d = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value="sesgo bajista táctico por presión de financiación y overhang",
            assumptions=[
                "El overhang de warrants es elevado frente al common stock outstanding observado.",
                "El runway inferido cae por debajo de seis meses con el burn trimestral observado.",
            ],
            confidence_score=0.62,
        )
        probability_up_1_20d = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=_label(upside_1_20),
            assumptions=[
                "El sesgo de corto plazo se ve penalizado por runway ajustado y overhang elevado.",
                "La cuantificación en esta versión sale de reglas heurísticas sobre drivers, no de un modelo entrenado de retornos.",
            ],
            confidence_score=0.58,
        )
        probability_down_1_20d = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=_label(downside_1_20),
            assumptions=[
                "La presión financiera y la sensibilidad a dilución pesan más que los drivers de alivio en el corto plazo.",
                "La cuantificación sigue siendo estructural y debería recalibrarse con histórico de mercado.",
            ],
            confidence_score=0.6,
        )
        horizon_20_60d = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value="resultado muy sensible a financiación adicional, ATM y monetización de warrants",
            assumptions=[
                "El horizonte medio depende más del acceso a financiación que de la foto estática actual.",
                "Todavía no existe ensemble cuantitativo calibrado en esta versión.",
            ],
            confidence_score=0.48,
        )
        probability_up_20_60d = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=_label(upside_20_60),
            assumptions=[
                "A medio plazo el alivio de financiación podría cambiar materialmente la distribución.",
                "La señal estructural sigue siendo frágil mientras no se observe mejora clara del runway.",
            ],
            confidence_score=0.46,
        )
        probability_down_20_60d = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=_label(downside_20_60),
            assumptions=[
                "El horizonte medio mantiene equilibrio inestable entre presión financiera y posibles fuentes de alivio.",
                "No hay suficiente soporte para una convicción direccional extrema en esta versión.",
            ],
            confidence_score=0.46,
        )
        upside_probability_1_20d_pct = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=round(upside_1_20 * 100, 1),
            assumptions=probability_up_1_20d.assumptions,
            confidence_score=0.55,
        )
        downside_probability_1_20d_pct = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=round(downside_1_20 * 100, 1),
            assumptions=probability_down_1_20d.assumptions,
            confidence_score=0.57,
        )
        upside_probability_20_60d_pct = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=round(upside_20_60 * 100, 1),
            assumptions=probability_up_20_60d.assumptions,
            confidence_score=0.44,
        )
        downside_probability_20_60d_pct = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=round(downside_20_60 * 100, 1),
            assumptions=probability_down_20_60d.assumptions,
            confidence_score=0.44,
        )
        driver_scorecard = [
            ForecastDriverScore(
                driver_id="runway_pressure",
                title="Presión por runway",
                directional_bias="downside",
                score=round(-runway_risk, 3),
                weight=0.4,
                summary=f"Con un runway estimado de {runway:.1f} meses, la presión de liquidez sigue siendo un freno estructural en el corto plazo.",
            ),
            ForecastDriverScore(
                driver_id="warrant_overhang",
                title="Overhang de warrants",
                directional_bias="downside",
                score=round(-overhang_risk, 3),
                weight=0.35,
                summary=f"El overhang observado de warrants ronda el {overhang * 100:.1f}% del common stock outstanding y sigue condicionando la lectura de dilución.",
            ),
            ForecastDriverScore(
                driver_id="funding_optionality",
                title="Opcionalidad de financiación",
                directional_bias="upside" if financing_optionality > 0.2 else "neutral",
                score=round(financing_optionality, 3),
                weight=0.25,
                summary="La capacidad ATM y la monetización ya observada de warrants aportan una vía de alivio, aunque todavía no suficiente para neutralizar por completo la presión estructural.",
            ),
        ]
        scenarios = [
            ForecastScenario(
                scenario_id="downside_funding_pressure",
                title="Presión de financiación persistente",
                probability_bucket=_bucket(downside_1_20),
                directional_bias="downside",
                summary="Si no entra financiación adicional de forma ordenada, la presión financiera y el riesgo de dilución podrían seguir pesando sobre el precio.",
                semantic_status=SemanticStatus.INFERRED,
            ),
            ForecastScenario(
                scenario_id="neutral_atm_bridge",
                title="Puente temporal vía ATM",
                probability_bucket="medium",
                directional_bias="neutral",
                summary="La capacidad ATM puede aliviar parte del riesgo de liquidez, aunque con coste potencial en dilución y presión de oferta.",
                semantic_status=SemanticStatus.INFERRED,
            ),
            ForecastScenario(
                scenario_id="upside_warrant_plus_funding_relief",
                title="Alivio combinado de warrants y financiación",
                probability_bucket="low",
                directional_bias="upside",
                summary="Una monetización más favorable de warrants y financiación adicional podría extender runway y reducir la urgencia financiera de corto plazo.",
                semantic_status=SemanticStatus.INFERRED,
            ),
        ]
    else:
        primary_bias = "neutral"
        confidence_label = "low"
        prediction_readiness = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        probability_up_1_20d = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        probability_down_1_20d = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        probability_up_20_60d = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        probability_down_20_60d = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        upside_probability_1_20d_pct = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        downside_probability_1_20d_pct = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        upside_probability_20_60d_pct = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        downside_probability_20_60d_pct = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        horizon_1_20d = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        horizon_20_60d = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        driver_scorecard = []
        scenarios = []

    return ForecastPackageResponse(
        security_id=capital_payload["security_id"],
        snapshot_version=capital_payload["snapshot_version"],
        as_of_time=capital_payload["as_of_time"],
        forecast_status="driver_based" if scenarios else "degraded",
        model_stage="structural_signal_v1" if scenarios else "trained_model_pending",
        confidence_label=confidence_label,
        primary_bias=primary_bias,
        prediction_readiness=prediction_readiness,
        probability_up_1_20d=probability_up_1_20d,
        probability_down_1_20d=probability_down_1_20d,
        probability_up_20_60d=probability_up_20_60d,
        probability_down_20_60d=probability_down_20_60d,
        upside_probability_1_20d_pct=upside_probability_1_20d_pct,
        downside_probability_1_20d_pct=downside_probability_1_20d_pct,
        upside_probability_20_60d_pct=upside_probability_20_60d_pct,
        downside_probability_20_60d_pct=downside_probability_20_60d_pct,
        horizon_1_20d=horizon_1_20d,
        horizon_20_60d=horizon_20_60d,
        driver_scorecard=driver_scorecard,
        scenarios=scenarios,
        data_quality_flags=[
            DataQualityFlag(
                code="FORECAST_PACKAGE_V1",
                severity=QualitySeverity.WARNING,
                message="Forecast package v1 basado en drivers estructurales y reglas heurísticas; todavía no usa un modelo entrenado ni backtesting de retornos.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{capital_payload['security_id']}/{capital_payload['snapshot_version']}/forecast-package",
    )


def write_forecast_package(output_path: Path, response: ForecastPackageResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
