from __future__ import annotations

import json
import re
import subprocess
from html import unescape
from pathlib import Path

from packages.domain.models import DataQualityFlag, FilingSignal, FilingSignalsResponse, QualitySeverity


KEYWORDS = {
    "warrant": ["warrant", "warrants"],
    "exercise_price": ["exercise price"],
    "offering": ["offering", "prospectus", "prospectus supplement", "resale"],
    "atm": ["at the market", "at-the-market", "atm", "sales agreement"],
    "dilution": ["dilution", "dilutive", "issuable"],
    "common_stock": ["common stock"],
}

FORM_WEIGHTS = {
    "424B3": 5,
    "424B4": 5,
    "424B5": 5,
    "S-1": 5,
    "S-1/A": 5,
    "S-3": 5,
    "S-3/A": 5,
    "10-Q": 4,
    "10-Q/A": 4,
    "10-K": 4,
    "10-K/A": 4,
    "8-K": 2,
    "8-K/A": 2,
    "4": 2,
    "EFFECT": 2,
}


def sec_archive_url(cik: str, accession_number: str, primary_document: str | None) -> str:
    accession_compact = accession_number.replace("-", "")
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_compact}/{primary_document}"


def fetch_document(
    url: str,
    user_agent: str = "MQFS/0.1 (filing signals; research contact: miguelgonzalez.dev@example.com)",
) -> str:
    raw = subprocess.check_output(
        ["curl", "-L", "-sS", "-H", f"User-Agent: {user_agent}", url],
    )
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("latin-1", errors="replace")


def html_to_text(html: str) -> str:
    text = re.sub(r"(?is)<script.*?>.*?</script>", " ", html)
    text = re.sub(r"(?is)<style.*?>.*?</style>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_snippet(text: str, matched_terms: list[str], window: int = 120) -> str | None:
    lower = text.lower()
    for term in matched_terms:
        idx = lower.find(term.lower())
        if idx >= 0:
            start = max(0, idx - window)
            end = min(len(text), idx + len(term) + window)
            return text[start:end].strip()
    return None


def infer_topics(matched_keywords: list[str]) -> list[str]:
    topics = []
    if "warrant" in matched_keywords or "exercise_price" in matched_keywords:
        topics.append("warrants")
    if "offering" in matched_keywords or "atm" in matched_keywords:
        topics.append("capital_raising")
    if "dilution" in matched_keywords or "common_stock" in matched_keywords:
        topics.append("dilution")
    return sorted(set(topics))


def score_document(form: str, matched_keywords: list[str]) -> int:
    return FORM_WEIGHTS.get(form, 1) + (2 * len(matched_keywords))


def build_signals_response(
    security_id: str,
    cik: str,
    snapshot_version: str,
    as_of_time: str,
    filings_payload: dict,
    max_docs: int = 120,
) -> FilingSignalsResponse:
    signals: list[FilingSignal] = []
    prioritized_filings = sorted(
        filings_payload["filings"],
        key=lambda filing: (
            FORM_WEIGHTS.get(filing["form"], 1),
            filing["filing_date"],
        ),
        reverse=True,
    )
    for filing in prioritized_filings[:max_docs]:
        primary_document = filing.get("primary_document")
        if not primary_document:
            continue
        url = sec_archive_url(cik, filing["accession_number"], primary_document)
        html = fetch_document(url)
        text = html_to_text(html)
        lower = text.lower()
        matched_keyword_keys: list[str] = []
        matched_terms: list[str] = []
        for key, variants in KEYWORDS.items():
            if any(term in lower for term in variants):
                matched_keyword_keys.append(key)
                matched_terms.extend(variants)
        if not matched_keyword_keys:
            continue
        snippet = extract_snippet(text, matched_terms)
        signals.append(
            FilingSignal(
                accession_number=filing["accession_number"],
                filing_date=filing["filing_date"],
                form=filing["form"],
                primary_document=primary_document,
                sec_url=url,
                relevance_score=score_document(filing["form"], matched_keyword_keys),
                matched_keywords=sorted(matched_keyword_keys),
                snippet=snippet,
                candidate_topics=infer_topics(matched_keyword_keys),
                source_ref=f"sec_archive_{cik.zfill(10)}",
            )
        )

    signals.sort(key=lambda item: (-item.relevance_score, item.filing_date), reverse=False)
    return FilingSignalsResponse(
        security_id=security_id,
        cik=cik.zfill(10),
        snapshot_version=snapshot_version,
        as_of_time=as_of_time,
        signals=signals,
        data_quality_flags=[
            DataQualityFlag(
                code="TEXT_SIGNAL_HEURISTIC",
                severity=QualitySeverity.WARNING,
                message="La priorización actual usa heurísticas textuales; todavía no sustituye parsing legal/financiero estructurado.",
                blocking=False,
            )
        ],
        lineage_ref=f"lineage://{security_id}/{snapshot_version}/filing-signals",
    )


def write_signals_snapshot(output_path: Path, response: FilingSignalsResponse) -> None:
    output_path.write_text(response.model_dump_json(indent=2) + "\n")
