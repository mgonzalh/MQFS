from __future__ import annotations

from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    QualitySeverity,
    SplitReferenceRate,
    SplitWindow,
    TrainingSplitResponse,
)


def build_training_split(training_dataset_payload: dict) -> TrainingSplitResponse:
    eligible_rows = [row for row in training_dataset_payload["rows"] if row.get("label_up_1_5d") is not None]
    total = len(eligible_rows)
    train_end = int(total * 0.7)
    validation_end = int(total * 0.85)

    train_rows = eligible_rows[:train_end]
    validation_rows = eligible_rows[train_end:validation_end]
    test_rows = eligible_rows[validation_end:]

    def window(name: str, rows: list[dict]) -> SplitWindow:
        return SplitWindow(
            split_name=name,
            start_date=rows[0]["date"],
            end_date=rows[-1]["date"],
            row_count=len(rows),
        )

    def ref_rate(name: str, rows: list[dict]) -> SplitReferenceRate:
        positives = sum(int(row["label_up_1_5d"]) for row in rows)
        return SplitReferenceRate(
            split_name=name,
            actual_positive_rate=round(positives / len(rows), 4),
        )

    return TrainingSplitResponse(
        security_id=training_dataset_payload["security_id"],
        ticker=training_dataset_payload["ticker"],
        snapshot_version=training_dataset_payload["snapshot_version"],
        as_of_time=training_dataset_payload["as_of_time"],
        split_stage="training_split_v1",
        label_horizon="1_5d",
        eligible_row_count=total,
        windows=[
            window("train", train_rows),
            window("validation", validation_rows),
            window("test", test_rows),
        ],
        reference_actual_rates=[
            ref_rate("train", train_rows),
            ref_rate("validation", validation_rows),
            ref_rate("test", test_rows),
        ],
        data_quality_flags=[
            DataQualityFlag(
                code="TRAINING_SPLIT_V1",
                severity=QualitySeverity.WARNING,
                message="El split v1 es un corte temporal simple 70/15/15 y todavía no incorpora walk-forward ni validación cruzada temporal.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{training_dataset_payload['security_id']}/{training_dataset_payload['snapshot_version']}/training-split",
    )


def write_training_split(output_path: Path, response: TrainingSplitResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
