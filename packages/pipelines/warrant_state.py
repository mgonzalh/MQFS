from __future__ import annotations

import json
from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    DomainValue,
    FilingFactsResponse,
    QualitySeverity,
    SemanticStatus,
    WarrantStateResponse,
)


def _latest_fact_value(facts: list[dict], fact_type: str) -> dict | None:
    filtered = [fact for fact in facts if fact["fact_type"] == fact_type]
    if not filtered:
        return None
    filtered.sort(key=lambda fact: (fact["filing_date"], fact["accession_number"]))
    return filtered[-1]


def _observed_value(fact: dict | None) -> DomainValue:
    if not fact:
        return DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
    return DomainValue(
        semantic_status=SemanticStatus.OBSERVED,
        value=fact["numeric_value"] if fact["numeric_value"] is not None else fact["value_text"],
        source_ref=fact["source_ref"],
        confidence_score=fact["confidence_score"],
    )


def build_warrant_state_response(facts_payload: dict) -> WarrantStateResponse:
    facts = facts_payload["facts"]
    registration = _latest_fact_value(facts, "warrant_share_registration")
    exercise_price = _latest_fact_value(facts, "warrant_exercise_price")
    exercised_shares = _latest_fact_value(facts, "warrants_exercised_shares")
    gross_proceeds = _latest_fact_value(facts, "warrants_exercised_gross_proceeds")
    common_stock_outstanding = _latest_fact_value(facts, "common_stock_outstanding")

    remaining_registered = None
    quality_flags: list[DataQualityFlag] = [
        DataQualityFlag(
            code="WARRANT_STATE_V1",
            severity=QualitySeverity.INFO,
            message="Estado inicial derivado de filings SEC con separación observed/inferred.",
            blocking=False,
        )
    ]

    if registration and exercised_shares and registration["numeric_value"] is not None and exercised_shares["numeric_value"] is not None:
        remaining_registered = DomainValue(
            semantic_status=SemanticStatus.INFERRED,
            value=registration["numeric_value"] - exercised_shares["numeric_value"],
            assumptions=[
                "La base registrada de 424B3 y los ejercicios reportados en 8-K pertenecen al mismo conjunto económico de warrants en esta versión inicial.",
                "No se han restado cancelaciones, modificaciones ni ejercicios adicionales no capturados en los hechos actuales.",
            ],
            confidence_score=0.55,
        )
    else:
        remaining_registered = DomainValue(semantic_status=SemanticStatus.MISSING, value=None)
        quality_flags.append(
            DataQualityFlag(
                code="INSUFFICIENT_WARRANT_LINKAGE",
                severity=QualitySeverity.WARNING,
                message="No hay evidencia suficiente para derivar remaining_registered_warrant_shares.",
                blocking=False,
            )
        )

    return WarrantStateResponse(
        security_id=facts_payload["security_id"],
        snapshot_version=facts_payload["snapshot_version"],
        as_of_time=facts_payload["as_of_time"],
        warrant_share_registration=_observed_value(registration),
        warrant_exercise_price=_observed_value(exercise_price),
        warrants_exercised_shares=_observed_value(exercised_shares),
        warrants_exercised_gross_proceeds=_observed_value(gross_proceeds),
        remaining_registered_warrant_shares=remaining_registered,
        common_stock_outstanding=_observed_value(common_stock_outstanding),
        data_quality_flags=quality_flags,
        lineage_ref=f"lineage://{facts_payload['security_id']}/{facts_payload['snapshot_version']}/warrant-state",
    )


def write_warrant_state_snapshot(output_path: Path, response: WarrantStateResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
