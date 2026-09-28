from __future__ import annotations

import json
from pathlib import Path

from pydantic import ValidationError

from .models import (
    CapitalStructureSummaryResponse,
    FilingFactsResponse,
    FilingSignalsResponse,
    FilingsResponse,
    ForecastPackageResponse,
    ForecastResponse,
    MarketFeaturesResponse,
    MarketHistoryResponse,
    MarketLabelsResponse,
    PredictiveReadinessResponse,
    SecurityStateResponse,
    SnapshotManifest,
    TrainingSplitResponse,
    BaselineEvaluationResponse,
    TrainedModelResponse,
    WalkForwardEvaluationResponse,
    ModelComparisonResponse,
    TrainingDatasetResponse,
    TreasuryFundingSummaryResponse,
    WarrantStateResponse,
    SignalEngineResponse,
    PredictionOutlookResponse,
    ModelResearchResponse,
)
from .model_research import build_model_research
from .prediction_engine import build_prediction_outlook
from .signal_engine import build_signal_engine_response


ROOT = Path(__file__).resolve().parents[2]
DATA_PACKS = ROOT / "data_packs"


class SnapshotNotFoundError(FileNotFoundError):
    pass


def _pack_dir(security_id: str) -> Path:
    return DATA_PACKS / security_id.lower()


def _load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except FileNotFoundError as exc:
        raise SnapshotNotFoundError(str(path)) from exc


def load_manifest(security_id: str) -> SnapshotManifest:
    payload = _load_json(_pack_dir(security_id) / "manifest.json")
    return SnapshotManifest.model_validate(payload)


def load_state(security_id: str) -> SecurityStateResponse:
    payload = _load_json(_pack_dir(security_id) / "state.json")
    return SecurityStateResponse.model_validate(payload)


def load_forecast(security_id: str) -> ForecastResponse:
    payload = _load_json(_pack_dir(security_id) / "forecast.json")
    return ForecastResponse.model_validate(payload)


def load_filings(security_id: str) -> FilingsResponse:
    payload = _load_json(_pack_dir(security_id) / "filings.json")
    return FilingsResponse.model_validate(payload)


def load_filing_signals(security_id: str) -> FilingSignalsResponse:
    payload = _load_json(_pack_dir(security_id) / "filing_signals.json")
    return FilingSignalsResponse.model_validate(payload)


def load_filing_facts(security_id: str) -> FilingFactsResponse:
    payload = _load_json(_pack_dir(security_id) / "filing_facts.json")
    return FilingFactsResponse.model_validate(payload)


def load_warrant_state(security_id: str) -> WarrantStateResponse:
    payload = _load_json(_pack_dir(security_id) / "warrant_state.json")
    return WarrantStateResponse.model_validate(payload)


def load_capital_structure_summary(security_id: str) -> CapitalStructureSummaryResponse:
    payload = _load_json(_pack_dir(security_id) / "capital_structure_summary.json")
    return CapitalStructureSummaryResponse.model_validate(payload)


def load_treasury_funding_summary(security_id: str) -> TreasuryFundingSummaryResponse:
    payload = _load_json(_pack_dir(security_id) / "treasury_funding_summary.json")
    return TreasuryFundingSummaryResponse.model_validate(payload)


def load_forecast_package(security_id: str) -> ForecastPackageResponse:
    payload = _load_json(_pack_dir(security_id) / "forecast_package.json")
    return ForecastPackageResponse.model_validate(payload)


def load_predictive_readiness(security_id: str) -> PredictiveReadinessResponse:
    payload = _load_json(_pack_dir(security_id) / "predictive_readiness.json")
    return PredictiveReadinessResponse.model_validate(payload)


def load_market_history(security_id: str) -> MarketHistoryResponse:
    payload = _load_json(_pack_dir(security_id) / "market_history.json")
    return MarketHistoryResponse.model_validate(payload)


def load_market_features(security_id: str) -> MarketFeaturesResponse:
    payload = _load_json(_pack_dir(security_id) / "market_features.json")
    return MarketFeaturesResponse.model_validate(payload)


def load_market_labels(security_id: str) -> MarketLabelsResponse:
    payload = _load_json(_pack_dir(security_id) / "market_labels.json")
    return MarketLabelsResponse.model_validate(payload)


def load_training_dataset(security_id: str) -> TrainingDatasetResponse:
    payload = _load_json(_pack_dir(security_id) / "training_dataset.json")
    return TrainingDatasetResponse.model_validate(payload)


def load_training_split(security_id: str) -> TrainingSplitResponse:
    payload = _load_json(_pack_dir(security_id) / "training_split.json")
    return TrainingSplitResponse.model_validate(payload)


def load_baseline_evaluation(security_id: str) -> BaselineEvaluationResponse:
    payload = _load_json(_pack_dir(security_id) / "baseline_evaluation.json")
    return BaselineEvaluationResponse.model_validate(payload)


def load_trained_model(security_id: str) -> TrainedModelResponse:
    payload = _load_json(_pack_dir(security_id) / "trained_model.json")
    return TrainedModelResponse.model_validate(payload)


def load_walk_forward_evaluation(security_id: str) -> WalkForwardEvaluationResponse:
    payload = _load_json(_pack_dir(security_id) / "walk_forward_evaluation.json")
    return WalkForwardEvaluationResponse.model_validate(payload)


def load_model_comparison(security_id: str) -> ModelComparisonResponse:
    payload = _load_json(_pack_dir(security_id) / "model_comparison.json")
    return ModelComparisonResponse.model_validate(payload)


def load_signal_engine(security_id: str, lookback_sessions: int = 10) -> SignalEngineResponse:
    warrants = load_warrant_state(security_id)
    capital = load_capital_structure_summary(security_id)
    treasury = load_treasury_funding_summary(security_id)
    forecast_package = load_forecast_package(security_id)
    market_history = load_market_history(security_id)
    market_features = load_market_features(security_id)
    training_dataset = load_training_dataset(security_id)
    return build_signal_engine_response(
        security_id=security_id,
        warrants=warrants,
        capital=capital,
        treasury=treasury,
        forecast_package=forecast_package,
        market_history=market_history,
        market_features=market_features,
        training_dataset=training_dataset,
        lookback_sessions=lookback_sessions,
    )


def load_prediction_outlook(security_id: str, lookback_sessions: int = 10) -> PredictionOutlookResponse:
    forecast_package = load_forecast_package(security_id)
    predictive_readiness = load_predictive_readiness(security_id)
    model_comparison = load_model_comparison(security_id)
    trained_model = load_trained_model(security_id)
    walk_forward_evaluation = load_walk_forward_evaluation(security_id)
    training_dataset = load_training_dataset(security_id)
    filing_signals = load_filing_signals(security_id)
    signal_engine = load_signal_engine(security_id, lookback_sessions=lookback_sessions)
    return build_prediction_outlook(
        security_id=security_id,
        forecast_package=forecast_package,
        predictive_readiness=predictive_readiness,
        model_comparison=model_comparison,
        trained_model=trained_model,
        walk_forward_evaluation=walk_forward_evaluation,
        training_dataset=training_dataset,
        signal_engine=signal_engine,
        filing_signals=filing_signals,
    )


def load_model_research(security_id: str) -> ModelResearchResponse:
    training_dataset = load_training_dataset(security_id)
    training_split = load_training_split(security_id)
    baseline_evaluation = load_baseline_evaluation(security_id)
    trained_model = load_trained_model(security_id)
    return build_model_research(
        training_dataset_payload=training_dataset.model_dump(),
        training_split_payload=training_split.model_dump(),
        baseline_evaluation_payload=baseline_evaluation.model_dump(),
        trained_model_payload=trained_model.model_dump(),
    )


def load_snapshot_bundle(security_id: str) -> tuple[SnapshotManifest, SecurityStateResponse, ForecastResponse]:
    manifest = load_manifest(security_id)
    state = load_state(security_id)
    forecast = load_forecast(security_id)
    if manifest.security_id != state.security_id or manifest.security_id != forecast.security_id:
        raise ValidationError.from_exception_data(
            title="Snapshot bundle mismatch",
            line_errors=[],
        )
    return manifest, state, forecast
