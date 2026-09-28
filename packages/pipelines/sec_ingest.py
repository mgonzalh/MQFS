from __future__ import annotations

import json
import subprocess
from pathlib import Path

from packages.domain.models import DataQualityFlag, FilingsResponse, FilingRecord, QualitySeverity


SEC_SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
DEFAULT_USER_AGENT = "MQFS/0.1 (real-data-first SEC ingestion; research contact: miguelgonzalez.dev@example.com)"


def fetch_submissions(cik: str, user_agent: str = DEFAULT_USER_AGENT) -> dict:
    normalized_cik = cik.zfill(10)
    raw = subprocess.check_output(
        [
            "curl",
            "-sS",
            "-H",
            f"User-Agent: {user_agent}",
            "-H",
            "Accept: application/json",
            SEC_SUBMISSIONS_URL.format(cik=normalized_cik),
        ],
        text=True,
    )
    return json.loads(raw)


def build_filings_response(
    security_id: str,
    snapshot_version: str,
    as_of_time: str,
    cik: str,
    submissions: dict,
    max_filings: int = 120,
) -> FilingsResponse:
    recent = submissions["filings"]["recent"]
    total = min(max_filings, len(recent["accessionNumber"]))
    filings: list[FilingRecord] = []
    for idx in range(total):
        filings.append(
            FilingRecord(
                accession_number=recent["accessionNumber"][idx],
                filing_date=recent["filingDate"][idx],
                acceptance_datetime=recent["acceptanceDateTime"][idx] or None,
                form=recent["form"][idx],
                primary_document=recent["primaryDocument"][idx] or None,
                primary_doc_description=recent["primaryDocDescription"][idx] or None,
                report_date=recent["reportDate"][idx] or None,
                items=recent["items"][idx] or None,
                source_ref=f"sec_submissions_{cik.zfill(10)}",
            )
        )

    quality_flags = [
        DataQualityFlag(
            code="REAL_SOURCE_ATTACHED",
            severity=QualitySeverity.INFO,
            message="Filings obtenidos desde la fuente oficial de la SEC.",
            blocking=False,
        )
    ]
    return FilingsResponse(
        security_id=security_id,
        cik=cik.zfill(10),
        snapshot_version=snapshot_version,
        as_of_time=as_of_time,
        filings=filings,
        data_quality_flags=quality_flags,
        lineage_ref=f"lineage://{security_id}/{snapshot_version}/filings",
    )


def write_filings_snapshot(output_path: Path, response: FilingsResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
