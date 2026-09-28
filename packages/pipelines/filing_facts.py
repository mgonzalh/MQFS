from __future__ import annotations

import json
import re
from pathlib import Path

from packages.domain.models import (
    DataQualityFlag,
    ExtractedFact,
    FilingFactsResponse,
    QualitySeverity,
    SemanticStatus,
)
from packages.pipelines.filing_signals import fetch_document, html_to_text, sec_archive_url


def _parse_float(text: str) -> float | None:
    clean = text.replace(",", "").replace("$", "").strip()
    try:
        return float(clean)
    except ValueError:
        return None


def _extract_context(text: str, start: int, end: int, window: int = 180) -> str:
    return text[max(0, start - window): min(len(text), end + window)].strip()


def extract_facts_from_text(
    *,
    accession_number: str,
    filing_date: str,
    form: str,
    sec_url: str,
    text: str,
    source_ref: str,
) -> list[ExtractedFact]:
    facts: list[ExtractedFact] = []

    share_exercise_pattern = re.compile(
        r"up to\s+([\d,]+)\s+shares of .*? upon the exercise of certain warrants with an exercise price of \$([\d\.]+)\s+per share",
        re.IGNORECASE,
    )
    for match in share_exercise_pattern.finditer(text):
        evidence = _extract_context(text, match.start(), match.end())
        shares = match.group(1)
        price = match.group(2)
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="warrant_share_registration",
                value_text=shares,
                numeric_value=_parse_float(shares),
                unit="shares",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.95,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="warrant_exercise_price",
                value_text=price,
                numeric_value=_parse_float(price),
                unit="USD/share",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.95,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )

    exercised_pattern = re.compile(
        r"warrants to purchase\s+([\d,]+)\s+shares .*? have been exercised for gross proceeds of approximately \$([\d\.]+)\s+million",
        re.IGNORECASE,
    )
    for match in exercised_pattern.finditer(text):
        evidence = _extract_context(text, match.start(), match.end())
        shares = match.group(1)
        proceeds_m = match.group(2)
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="warrants_exercised_shares",
                value_text=shares,
                numeric_value=_parse_float(shares),
                unit="shares",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.92,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="warrants_exercised_gross_proceeds",
                value_text=proceeds_m,
                numeric_value=_parse_float(proceeds_m),
                unit="USD_millions",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.92,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )

    outstanding_pattern = re.compile(
        r"as of\s+[A-Za-z]+\s+\d{1,2},\s+\d{4},\s+the company had\s+([\d,]+)\s+shares of common stock outstanding",
        re.IGNORECASE,
    )
    for match in outstanding_pattern.finditer(text):
        evidence = _extract_context(text, match.start(), match.end())
        shares = match.group(1)
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="common_stock_outstanding",
                value_text=shares,
                numeric_value=_parse_float(shares),
                unit="shares",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.93,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )

    atm_pattern = re.compile(
        r"increased the maximum aggregate gross sales price .*? from \$([\d\.]+)\s+million to \$([\d\.]+)\s+million",
        re.IGNORECASE,
    )
    for match in atm_pattern.finditer(text):
        evidence = _extract_context(text, match.start(), match.end())
        prior_capacity = match.group(1)
        new_capacity = match.group(2)
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="atm_capacity_prior",
                value_text=prior_capacity,
                numeric_value=_parse_float(prior_capacity),
                unit="USD_millions",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.9,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="atm_capacity_max_gross_sales",
                value_text=new_capacity,
                numeric_value=_parse_float(new_capacity),
                unit="USD_millions",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.9,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )

    atm_q1_pattern = re.compile(
        r"during the first quarter of 2026,\s+the company sold\s+([\d,\s]+?)\s+s?\s*hares? of common stock pursuant to the 2025 ATM Agreement for gross proceeds of approximately \$\s*([\d,]+)",
        re.IGNORECASE,
    )
    for match in atm_q1_pattern.finditer(text):
        evidence = _extract_context(text, match.start(), match.end(), window=220)
        q1_shares = re.sub(r"\s+", "", match.group(1))
        q1_gross_thousands = match.group(2)
        facts.extend(
            [
                ExtractedFact(
                    accession_number=accession_number,
                    filing_date=filing_date,
                    form=form,
                    fact_type="atm_shares_sold_q1_2026",
                    value_text=q1_shares,
                    numeric_value=_parse_float(q1_shares),
                    unit="shares",
                    evidence_text=evidence,
                    evidence_url=sec_url,
                    confidence_score=0.93,
                    semantic_status=SemanticStatus.OBSERVED,
                    source_ref=source_ref,
                ),
                ExtractedFact(
                    accession_number=accession_number,
                    filing_date=filing_date,
                    form=form,
                    fact_type="atm_gross_proceeds_q1_2026",
                    value_text=q1_gross_thousands,
                    numeric_value=_parse_float(q1_gross_thousands),
                    unit="USD",
                    evidence_text=evidence,
                    evidence_url=sec_url,
                    confidence_score=0.93,
                    semantic_status=SemanticStatus.OBSERVED,
                    source_ref=source_ref,
                ),
            ]
        )

    atm_may_pattern = re.compile(
        r"during may of 2026,\s+the company sold an additional\s+([\d,\s]+)\s+shares of common stock pursuant to the 2025 ATM Agreement for net proceeds of approximately \$\s*([\d\.]+)\s+million",
        re.IGNORECASE,
    )
    for match in atm_may_pattern.finditer(text):
        evidence = _extract_context(text, match.start(), match.end(), window=220)
        may_shares = re.sub(r"\s+", "", match.group(1))
        may_net_millions = match.group(2)
        facts.extend(
            [
                ExtractedFact(
                    accession_number=accession_number,
                    filing_date=filing_date,
                    form=form,
                    fact_type="atm_shares_sold_may_2026",
                    value_text=may_shares,
                    numeric_value=_parse_float(may_shares),
                    unit="shares",
                    evidence_text=evidence,
                    evidence_url=sec_url,
                    confidence_score=0.94,
                    semantic_status=SemanticStatus.OBSERVED,
                    source_ref=source_ref,
                ),
                ExtractedFact(
                    accession_number=accession_number,
                    filing_date=filing_date,
                    form=form,
                    fact_type="atm_net_proceeds_may_2026",
                    value_text=may_net_millions,
                    numeric_value=_parse_float(may_net_millions),
                    unit="USD_millions",
                    evidence_text=evidence,
                    evidence_url=sec_url,
                    confidence_score=0.92,
                    semantic_status=SemanticStatus.OBSERVED,
                    source_ref=source_ref,
                ),
            ]
        )

    atm_lowest_price_pattern = re.compile(
        r"lowest price of the shares sold was \$\s*([\d\.]+)",
        re.IGNORECASE,
    )
    for match in atm_lowest_price_pattern.finditer(text):
        evidence = _extract_context(text, match.start(), match.end(), window=220)
        may_lowest_price = match.group(1)
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="atm_lowest_sale_price_may_2026",
                value_text=may_lowest_price,
                numeric_value=_parse_float(may_lowest_price),
                unit="USD/share",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.94,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )

    warrant_reset_pattern = re.compile(
        r"lowest price of the shares sold was \$\s*([\d\.]+)\s+and reset the exercise price of series [a-z] and series [a-z] warrants from \$\s*([\d\.]+)\s+to \$\s*([\d\.]+)\s+per share",
        re.IGNORECASE,
    )
    for match in warrant_reset_pattern.finditer(text):
        evidence = _extract_context(text, match.start(), match.end())
        reset_price = match.group(3)
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="warrant_exercise_price",
                value_text=reset_price,
                numeric_value=_parse_float(reset_price),
                unit="USD/share",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.96,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )

    cash_balance_pattern = re.compile(
        r"cash and cash equivalents \$\s*([\d,]+)\s+\$\s*([\d,]+)",
        re.IGNORECASE,
    )
    cash_balance_match = cash_balance_pattern.search(text)
    if cash_balance_match:
        evidence = _extract_context(text, cash_balance_match.start(), cash_balance_match.end())
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="cash_and_cash_equivalents",
                value_text=cash_balance_match.group(1),
                numeric_value=_parse_float(cash_balance_match.group(1)),
                unit="USD_thousands",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.95,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )

    operating_cash_use_pattern = re.compile(
        r"net cash used in operating activities \$\s*\(?\s*([\d,]+)\s*\)?\s+\$\s*\(?\s*([\d,]+)\s*\)?",
        re.IGNORECASE,
    )
    operating_cash_use_match = operating_cash_use_pattern.search(text)
    if operating_cash_use_match:
        evidence = _extract_context(text, operating_cash_use_match.start(), operating_cash_use_match.end())
        facts.append(
            ExtractedFact(
                accession_number=accession_number,
                filing_date=filing_date,
                form=form,
                fact_type="net_cash_used_in_operating_activities",
                value_text=operating_cash_use_match.group(1),
                numeric_value=_parse_float(operating_cash_use_match.group(1)),
                unit="USD_thousands",
                evidence_text=evidence,
                evidence_url=sec_url,
                confidence_score=0.94,
                semantic_status=SemanticStatus.OBSERVED,
                source_ref=source_ref,
            )
        )

    return facts


def build_facts_response(
    security_id: str,
    cik: str,
    snapshot_version: str,
    as_of_time: str,
    filings_payload: dict,
    max_docs: int = 8,
) -> FilingFactsResponse:
    facts: list[ExtractedFact] = []
    for filing in filings_payload["filings"][:max_docs]:
        primary_document = filing.get("primary_document")
        if not primary_document or filing["form"] not in {"424B3", "10-Q", "10-K", "10-K/A", "8-K"}:
            continue
        sec_url = sec_archive_url(cik, filing["accession_number"], primary_document)
        text = html_to_text(fetch_document(sec_url))
        facts.extend(
            extract_facts_from_text(
                accession_number=filing["accession_number"],
                filing_date=filing["filing_date"],
                form=filing["form"],
                sec_url=sec_url,
                text=text,
                source_ref=f"sec_archive_{cik.zfill(10)}",
            )
        )

    facts.sort(key=lambda f: (f.filing_date, f.accession_number, f.fact_type))
    return FilingFactsResponse(
        security_id=security_id,
        cik=cik.zfill(10),
        snapshot_version=snapshot_version,
        as_of_time=as_of_time,
        facts=facts,
        data_quality_flags=[
            DataQualityFlag(
                code="STRUCTURED_FACTS_HEURISTIC_V1",
                severity=QualitySeverity.WARNING,
                message="Los hechos estructurados actuales usan patrones iniciales; falta parser financiero/legal más completo.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{security_id}/{snapshot_version}/filing-facts",
    )


def write_facts_snapshot(output_path: Path, response: FilingFactsResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
