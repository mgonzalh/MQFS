from __future__ import annotations

import json
from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    DomainValue,
    QualitySeverity,
    SemanticStatus,
    TreasuryFundingSummaryResponse,
)


def build_treasury_funding_summary(
    capital_structure_payload: dict,
    warrant_state_payload: dict,
    filing_facts_payload: dict,
) -> TreasuryFundingSummaryResponse:
    facts = filing_facts_payload["facts"]
    atm_max = next((f for f in facts if f["fact_type"] == "atm_capacity_max_gross_sales"), None)
    proceeds = next((f for f in facts if f["fact_type"] == "warrants_exercised_gross_proceeds"), None)
    atm_q1_gross = next((f for f in facts if f["fact_type"] == "atm_gross_proceeds_q1_2026"), None)
    atm_may_net = next((f for f in facts if f["fact_type"] == "atm_net_proceeds_may_2026"), None)
    cash_balance_fact = next((f for f in facts if f["fact_type"] == "cash_and_cash_equivalents"), None)
    operating_cash_use_fact = next((f for f in facts if f["fact_type"] == "net_cash_used_in_operating_activities"), None)

    observed_warrant_gross_proceeds = (
        DomainValue(
            semantic_status=SemanticStatus.OBSERVED,
            value=proceeds["numeric_value"],
            source_ref=proceeds["source_ref"],
            confidence_score=proceeds["confidence_score"],
        )
        if proceeds
        else DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    )
    atm_capacity_max_gross_sales = (
        DomainValue(
            semantic_status=SemanticStatus.OBSERVED,
            value=atm_max["numeric_value"],
            source_ref=atm_max["source_ref"],
            confidence_score=atm_max["confidence_score"],
        )
        if atm_max
        else DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    )

    atm_gross_sales_consumed_estimated = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    atm_capacity_remaining_estimated = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    atm_consumed_ratio_estimated = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    atm_remaining_ratio_estimated = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    if atm_max and atm_q1_gross and atm_may_net:
        estimated_may_gross = atm_may_net["numeric_value"] / 0.97
        estimated_consumed = (atm_q1_gross["numeric_value"] / 1_000_000.0) + estimated_may_gross
        estimated_remaining = max(atm_max["numeric_value"] - estimated_consumed, 0.0)
        atm_gross_sales_consumed_estimated = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=estimated_consumed,
            assumptions=[
                "Se suma el gross observado del primer trimestre de 2026 (18 mil USD) con una estimación del gross de mayo de 2026.",
                "El gross de mayo de 2026 se aproxima como net proceeds / (1 - 3%), usando la comisión ATM del 3.0% descrita en el 10-Q del 14 de mayo de 2026.",
                "La estimación no ajusta por reembolsos de gastos u otros costes menores fuera de la comisión.",
            ],
            confidence_score=0.69,
        )
        atm_capacity_remaining_estimated = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=estimated_remaining,
            assumptions=[
                "La capacidad restante estimada se calcula como capacidad máxima ATM observada menos gross sales consumido estimado.",
                "La estimación usa el 10-Q del 14 de mayo de 2026 y asume que no hubo consumos ATM adicionales observados después de esa fecha en este snapshot del viernes 17 de julio de 2026.",
            ],
            confidence_score=0.66,
        )
        atm_consumed_ratio_estimated = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=estimated_consumed / atm_max["numeric_value"],
            assumptions=[
                "El ratio consumido estimado se calcula como ATM usado estimado dividido por la capacidad máxima ATM observada.",
                "Hereda los supuestos del cálculo de ATM usado estimado.",
            ],
            confidence_score=0.66,
        )
        atm_remaining_ratio_estimated = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=estimated_remaining / atm_max["numeric_value"],
            assumptions=[
                "El ratio remanente estimado se calcula como ATM restante estimado dividido por la capacidad máxima ATM observada.",
                "Hereda los supuestos del cálculo de ATM restante estimado.",
            ],
            confidence_score=0.66,
        )

    total_capacity = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    if atm_capacity_remaining_estimated.value is not None and proceeds:
        total_capacity = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=atm_capacity_remaining_estimated.value + proceeds["numeric_value"],
            assumptions=[
                "Se suma ATM restante estimado con proceeds brutos observados por ejercicios de warrants.",
                "La métrica mezcla capacidad potencial de colocación con entrada de caja ya observada; no equivale a caja disponible neta.",
            ],
            confidence_score=0.61,
        )

    cash_balance = (
        DomainValue(
            semantic_status=SemanticStatus.OBSERVED,
            value=cash_balance_fact["numeric_value"],
            source_ref=cash_balance_fact["source_ref"],
            confidence_score=cash_balance_fact["confidence_score"],
        )
        if cash_balance_fact
        else DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    )

    burn_rate = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    runway_months = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    if operating_cash_use_fact:
        monthly_burn = operating_cash_use_fact["numeric_value"] / 3.0
        burn_rate = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=monthly_burn,
            assumptions=[
                "Se aproxima burn mensual dividiendo el net cash used in operating activities trimestral entre tres meses.",
                "No ajusta por estacionalidad ni por partidas no recurrentes.",
            ],
            confidence_score=0.72,
        )
        if cash_balance_fact and monthly_burn > 0:
            runway_months = DomainValue(
                semantic_status=SemanticStatus.INFERRED,
                value=cash_balance_fact["numeric_value"] / monthly_burn,
                assumptions=[
                    "Runway estimado con caja observada al 31 de marzo de 2026.",
                    "El burn mensual se aproxima con net cash used in operating activities / 3.",
                    "No incorpora nueva financiación, cambios de burn ni restricciones de caja.",
                ],
                confidence_score=0.62,
            )

    if runway_months.value is not None and runway_months.value < 6:
        funding_status_value = "presion_de_financiacion_alta"
        funding_status_assumptions = [
            "El runway inferido cae por debajo de seis meses bajo el burn observado del trimestre.",
            "La capacidad ATM y otras palancas existen, pero la presión de financiación sigue siendo elevada.",
        ]
        funding_status_confidence = 0.68
    else:
        funding_status_value = "presion_de_financiacion_abierta_pero_cuantificacion_incompleta"
        funding_status_assumptions = [
            "Existe evidencia de ampliación de capacidad ATM y monetización de warrants.",
            "La cuantificación sigue siendo parcial o demasiado sensible a supuestos adicionales.",
        ]
        funding_status_confidence = 0.42

    funding_pressure_status = DomainValue(
        semantic_status=SemanticStatus.INFERRED,
        value=funding_status_value,
        assumptions=funding_status_assumptions,
        confidence_score=funding_status_confidence,
    )

    return TreasuryFundingSummaryResponse(
        security_id=capital_structure_payload["security_id"],
        snapshot_version=capital_structure_payload["snapshot_version"],
        as_of_time=capital_structure_payload["as_of_time"],
        observed_warrant_gross_proceeds=observed_warrant_gross_proceeds,
        atm_capacity_max_gross_sales=atm_capacity_max_gross_sales,
        atm_gross_sales_consumed_estimated=atm_gross_sales_consumed_estimated,
        atm_capacity_remaining_estimated=atm_capacity_remaining_estimated,
        atm_consumed_ratio_estimated=atm_consumed_ratio_estimated,
        atm_remaining_ratio_estimated=atm_remaining_ratio_estimated,
        estimated_total_near_term_financing_capacity=total_capacity,
        cash_balance=cash_balance,
        burn_rate=burn_rate,
        runway_months=runway_months,
        funding_pressure_status=funding_pressure_status,
        data_quality_flags=[
            DataQualityFlag(
                code="TREASURY_SUMMARY_V1",
                severity=QualitySeverity.WARNING,
                message="Resumen inicial de treasury/funding con caja observada y burn/runway inferidos; aún faltan más ajustes financieros.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{capital_structure_payload['security_id']}/{capital_structure_payload['snapshot_version']}/treasury-funding",
    )


def write_treasury_funding_snapshot(output_path: Path, response: TreasuryFundingSummaryResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
