from __future__ import annotations

import json
from pathlib import Path

from packages.domain.models import (
    CapitalStructureSummaryResponse,
    DataQualityFlag,
    DomainValue,
    QualitySeverity,
    SemanticStatus,
)


def _ratio(numerator: float | None, denominator: float | None, assumptions: list[str], confidence: float) -> DomainValue:
    if numerator is None or denominator in (None, 0):
        return DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    return DomainValue(
        semantic_status=SemanticStatus.INFERRED,
        value=numerator / denominator,
        assumptions=assumptions,
        confidence_score=confidence,
    )


def build_capital_structure_summary(warrant_state_payload: dict) -> CapitalStructureSummaryResponse:
    cs_out = warrant_state_payload["common_stock_outstanding"]["value"]
    reg = warrant_state_payload["warrant_share_registration"]["value"]
    exercised = warrant_state_payload["warrants_exercised_shares"]["value"]
    remaining = warrant_state_payload["remaining_registered_warrant_shares"]["value"]

    overhang_ratio = _ratio(
        remaining,
        cs_out,
        [
            "El numerador usa remaining_registered_warrant_shares inferido en warrant_state v1.",
            "El denominador usa common_stock_outstanding observado al 29 de junio de 2026.",
        ],
        0.52,
    )
    exercised_ratio = _ratio(
        exercised,
        reg,
        [
            "El ratio compara ejercicios observados contra shares registradas observadas del 424B3.",
            "No ajusta por modificaciones posteriores de la población de warrants.",
        ],
        0.6,
    )

    status_value = "elevated_warrant_overhang" if (isinstance(overhang_ratio.value, (float, int)) and overhang_ratio.value >= 0.5) else "moderate_or_unknown"
    capital_structure_status = DomainValue(
        semantic_status=SemanticStatus.INFERRED,
        value=status_value,
        assumptions=[
            "Estado resumido basado en overhang de warrants pendientes frente a common stock outstanding.",
            "Umbral inicial heurístico: elevated si remaining_registered/common_stock_outstanding >= 0.5.",
        ],
        confidence_score=0.45,
    )

    return CapitalStructureSummaryResponse(
        security_id=warrant_state_payload["security_id"],
        snapshot_version=warrant_state_payload["snapshot_version"],
        as_of_time=warrant_state_payload["as_of_time"],
        common_stock_outstanding=DomainValue.model_validate(warrant_state_payload["common_stock_outstanding"]),
        warrant_share_registration=DomainValue.model_validate(warrant_state_payload["warrant_share_registration"]),
        warrants_exercised_shares=DomainValue.model_validate(warrant_state_payload["warrants_exercised_shares"]),
        remaining_registered_warrant_shares=DomainValue.model_validate(warrant_state_payload["remaining_registered_warrant_shares"]),
        warrant_overhang_ratio=overhang_ratio,
        exercised_vs_registered_ratio=exercised_ratio,
        capital_structure_status=capital_structure_status,
        data_quality_flags=[
            DataQualityFlag(
                code="CAPITAL_STRUCTURE_V1",
                severity=QualitySeverity.WARNING,
                message="Resumen inicial con ratios derivados; todavía no integra ATM, convertibles ni blockers.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{warrant_state_payload['security_id']}/{warrant_state_payload['snapshot_version']}/capital-structure",
    )


def write_capital_structure_snapshot(output_path: Path, response: CapitalStructureSummaryResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
