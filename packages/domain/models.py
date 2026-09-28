from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SemanticStatus(str, Enum):
    OBSERVED = "observed"
    INFERRED = "inferred"
    SIMULATED = "simulated"
    MISSING = "missing"


class QualitySeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class SourceRef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    kind: str
    uri: str
    retrieved_at: str
    hash_sha256: str | None = None


class EvidenceSpan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evidence_id: str
    source_id: str
    description: str


class DataQualityFlag(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    severity: QualitySeverity
    message: str
    blocking: bool = False


class AuditEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_type: str
    actor: str
    created_at: str
    correlation_id: str


class DomainValue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    semantic_status: SemanticStatus
    value: str | float | int | None = None
    source_ref: str | None = None
    assumptions: list[str] = Field(default_factory=list)
    confidence_score: float | None = Field(default=None, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validate_semantics(self) -> "DomainValue":
        if self.semantic_status == SemanticStatus.OBSERVED and not self.source_ref:
            raise ValueError("observed values require source_ref")
        if self.semantic_status == SemanticStatus.INFERRED and not self.assumptions:
            raise ValueError("inferred values require assumptions")
        if self.semantic_status == SemanticStatus.SIMULATED and self.value is None:
            raise ValueError("simulated values require scenario output")
        return self


class SnapshotManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    snapshot_version: str
    as_of_time: str
    issuer_id: str
    security_id: str
    ticker: str
    status: Literal["draft", "validated"]
    source_refs: list[SourceRef]
    evidence_spans: list[EvidenceSpan]
    data_quality_flags: list[DataQualityFlag]
    audit_event: AuditEvent


class SnapshotRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str


class FilingRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    accession_number: str
    filing_date: str
    acceptance_datetime: str | None = None
    form: str
    primary_document: str | None = None
    primary_doc_description: str | None = None
    report_date: str | None = None
    items: str | None = None
    source_ref: str


class FilingsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    cik: str
    snapshot_version: str
    as_of_time: str
    filings: list[FilingRecord]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class FilingSignal(BaseModel):
    model_config = ConfigDict(extra="forbid")

    accession_number: str
    filing_date: str
    form: str
    primary_document: str | None = None
    sec_url: str
    relevance_score: int = Field(ge=0)
    matched_keywords: list[str]
    snippet: str | None = None
    candidate_topics: list[str]
    source_ref: str


class FilingSignalsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    cik: str
    snapshot_version: str
    as_of_time: str
    signals: list[FilingSignal]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class ExtractedFact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    accession_number: str
    filing_date: str
    form: str
    fact_type: str
    value_text: str
    numeric_value: float | None = None
    unit: str | None = None
    evidence_text: str
    evidence_url: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    semantic_status: SemanticStatus
    source_ref: str


class FilingFactsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    cik: str
    snapshot_version: str
    as_of_time: str
    facts: list[ExtractedFact]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class WarrantStateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    warrant_share_registration: DomainValue
    warrant_exercise_price: DomainValue
    warrants_exercised_shares: DomainValue
    warrants_exercised_gross_proceeds: DomainValue
    remaining_registered_warrant_shares: DomainValue
    common_stock_outstanding: DomainValue
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class CapitalStructureSummaryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    common_stock_outstanding: DomainValue
    warrant_share_registration: DomainValue
    warrants_exercised_shares: DomainValue
    remaining_registered_warrant_shares: DomainValue
    warrant_overhang_ratio: DomainValue
    exercised_vs_registered_ratio: DomainValue
    capital_structure_status: DomainValue
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class TreasuryFundingSummaryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    observed_warrant_gross_proceeds: DomainValue
    atm_capacity_max_gross_sales: DomainValue
    atm_gross_sales_consumed_estimated: DomainValue
    atm_capacity_remaining_estimated: DomainValue
    atm_consumed_ratio_estimated: DomainValue
    atm_remaining_ratio_estimated: DomainValue
    estimated_total_near_term_financing_capacity: DomainValue
    cash_balance: DomainValue
    burn_rate: DomainValue
    runway_months: DomainValue
    funding_pressure_status: DomainValue
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class SignalRuleHit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str
    weight: float
    active: bool


class TacticalProbabilitySignal(BaseModel):
    model_config = ConfigDict(extra="forbid")

    probability: float | None = Field(default=None, ge=0.0, le=1.0)
    label: Literal["alta", "media", "baja", "no estructurada"]
    summary: str
    ingredients: list[str]
    active_rules: list[SignalRuleHit] = []


class SellingPressureBreakdownResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dominant: Literal["warrants", "ATM", "técnica/mercado", "sin lectura"]
    warrants_share: float = Field(ge=0.0, le=1.0)
    atm_share: float = Field(ge=0.0, le=1.0)
    technical_share: float = Field(ge=0.0, le=1.0)


class SellingPressureTimelineRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: str
    close: float | None = None
    dominant: Literal["warrants", "ATM", "técnica/mercado", "sin lectura"]
    warrants_share: float = Field(ge=0.0, le=1.0)
    atm_share: float = Field(ge=0.0, le=1.0)
    technical_share: float = Field(ge=0.0, le=1.0)


class SignalHorizonResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    level: Literal["alto", "medio", "bajo"]
    body: str
    helper: str


class SignalConflictResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    level: Literal["alto", "medio", "bajo"]
    body: str
    helper: str


class SignalEngineResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    lookback_sessions: int
    warrant_execution_signal: TacticalProbabilitySignal
    atm_usage_signal: TacticalProbabilitySignal
    selling_pressure_breakdown: SellingPressureBreakdownResponse
    selling_pressure_timeline: list[SellingPressureTimelineRow]
    signal_horizons: list[SignalHorizonResponse]
    conflict_detector: list[SignalConflictResponse]
    execution_proxy_detector: list[SignalConflictResponse]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class PredictionInsight(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    body: str
    level: Literal["high", "medium", "low"]


class PredictionCard(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str
    value: str
    helper: str
    status: Literal["observed", "inferred", "missing", "simulated"]


class PredictionRuleItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    active: bool
    text: str


class PredictionRuleGroup(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    tone: Literal["alto", "medio", "bajo"]
    activeCount: int
    totalCount: int
    items: list[PredictionRuleItem]


class ConvictionTimelineRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: str
    dominant: str
    dominantTone: Literal["atm", "warrants", "technical"]
    dominantShare: float = Field(ge=0.0, le=1.0)
    runnerUpLabel: str
    runnerUpShare: float = Field(ge=0.0, le=1.0)
    margin: float = Field(ge=0.0, le=1.0)
    conviction: Literal["alta", "media", "baja"]
    body: str


class PredictionOutlookResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    mode: Literal["modelo_validado", "heuristica_con_datos_reales", "lectura_degradada"]
    tactical_bias: Literal["upside", "downside", "neutral"]
    tactical_conviction: Literal["alta", "media", "baja"]
    tactical_dominant_source: Literal["warrants", "ATM", "técnica/mercado", "sin lectura"]
    short_horizon_label: str
    medium_horizon_label: str
    callouts: list[PredictionInsight]
    cards: list[PredictionCard]
    operational_marker: list[SignalConflictResponse]
    action_plan: list[SignalConflictResponse]
    rules_engine: list[PredictionRuleGroup]
    conviction_timeline: list[ConvictionTimelineRow]
    price_scenarios: list[SignalConflictResponse]
    signal_horizons: list[SignalHorizonResponse]
    conflict_detector: list[SignalConflictResponse]
    today_status: PredictionInsight
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class ModelResearchCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_id: str
    label: str
    kind: Literal["feature", "ensemble"]
    feature_count: int
    decision_threshold: float | None = Field(default=None, ge=0.0, le=1.0)
    regularization_strength: float | None = None
    selection_score: float | None = None
    temporal_robustness_score: float | None = None
    validation_accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    validation_predicted_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)
    test_accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    test_predicted_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)
    notes: list[str] = []


class ModelResearchResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    current_champion_candidate_id: str
    current_challenger_candidate_id: str | None = None
    baseline_test_accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    trained_model_test_accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    candidates: list[ModelResearchCandidate]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class ForecastScenario(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_id: str
    title: str
    probability_bucket: Literal["low", "medium", "high"]
    directional_bias: Literal["upside", "downside", "neutral"]
    summary: str
    semantic_status: SemanticStatus


class ForecastDriverScore(BaseModel):
    model_config = ConfigDict(extra="forbid")

    driver_id: str
    title: str
    directional_bias: Literal["upside", "downside", "neutral"]
    score: float = Field(ge=-1.0, le=1.0)
    weight: float = Field(ge=0.0, le=1.0)
    summary: str


class PredictiveRequirement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    requirement_id: str
    title: str
    status: Literal["ready", "partial", "missing"]
    summary: str


class PredictiveMilestone(BaseModel):
    model_config = ConfigDict(extra="forbid")

    milestone_id: str
    title: str
    status: Literal["completed", "in_progress", "pending"]
    summary: str


class ForecastPackageResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    forecast_status: Literal["driver_based", "degraded"]
    model_stage: Literal["structural_signal_v1", "trained_model_pending"]
    confidence_label: Literal["low", "medium", "high"]
    primary_bias: Literal["upside", "downside", "neutral"]
    prediction_readiness: DomainValue
    probability_up_1_20d: DomainValue
    probability_down_1_20d: DomainValue
    probability_up_20_60d: DomainValue
    probability_down_20_60d: DomainValue
    upside_probability_1_20d_pct: DomainValue
    downside_probability_1_20d_pct: DomainValue
    upside_probability_20_60d_pct: DomainValue
    downside_probability_20_60d_pct: DomainValue
    horizon_1_20d: DomainValue
    horizon_20_60d: DomainValue
    driver_scorecard: list[ForecastDriverScore]
    scenarios: list[ForecastScenario]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class PredictiveReadinessResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    readiness_stage: Literal["structural_signal_v1", "market_model_pending", "market_model_ready"]
    training_data_status: DomainValue
    market_history_status: DomainValue
    feature_pipeline_status: DomainValue
    backtest_status: DomainValue
    deployment_recommendation: DomainValue
    required_datasets: list[PredictiveRequirement]
    required_features: list[PredictiveRequirement]
    milestones: list[PredictiveMilestone]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class MarketBar(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: str
    open: float | None = None
    high: float | None = None
    low: float | None = None
    close: float | None = None
    volume: int | None = None


class MarketHistoryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    ticker: str
    snapshot_version: str
    as_of_time: str
    source_name: str
    source_classification: Literal["provisional_market_data", "validated_market_data"]
    bars: list[MarketBar]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class MarketFeatureRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: str
    close: float | None = None
    return_1d_pct: float | None = None
    return_2d_pct: float | None = None
    return_5d_pct: float | None = None
    return_10d_pct: float | None = None
    return_20d_pct: float | None = None
    return_60d_pct: float | None = None
    volatility_5d_pct: float | None = None
    volatility_20d_pct: float | None = None
    sma_gap_10d_pct: float | None = None
    sma_gap_20d_pct: float | None = None
    drawdown_20d_pct: float | None = None
    drawdown_60d_pct: float | None = None
    avg_volume_20d: float | None = None
    relative_volume_20d: float | None = None


class MarketFeaturesResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    ticker: str
    snapshot_version: str
    as_of_time: str
    feature_stage: Literal["market_features_v1"]
    rows: list[MarketFeatureRow]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class MarketLabelRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: str
    close: float | None = None
    forward_return_1_5d_pct: float | None = None
    forward_return_5_20d_pct: float | None = None
    forward_return_20_60d_pct: float | None = None
    label_up_1_5d: bool | None = None
    label_up_5_20d: bool | None = None
    label_up_20_60d: bool | None = None


class MarketLabelsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    ticker: str
    snapshot_version: str
    as_of_time: str
    label_stage: Literal["market_labels_v1"]
    rows: list[MarketLabelRow]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class TrainingDatasetRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: str
    close: float | None = None
    return_1d_pct: float | None = None
    return_2d_pct: float | None = None
    return_5d_pct: float | None = None
    return_10d_pct: float | None = None
    return_20d_pct: float | None = None
    return_60d_pct: float | None = None
    volatility_5d_pct: float | None = None
    volatility_20d_pct: float | None = None
    sma_gap_10d_pct: float | None = None
    sma_gap_20d_pct: float | None = None
    drawdown_20d_pct: float | None = None
    drawdown_60d_pct: float | None = None
    relative_volume_20d: float | None = None
    event_signal_count_7d: int = 0
    event_signal_count_30d: int = 0
    event_signal_count_0_3d: int = 0
    event_signal_count_4_10d: int = 0
    event_signal_count_11_30d: int = 0
    dilution_signal_count_7d: int = 0
    warrant_signal_count_7d: int = 0
    capital_raising_signal_count_7d: int = 0
    high_relevance_signal_count_30d: int = 0
    latest_event_relevance_score: int | None = None
    max_event_relevance_7d: int | None = None
    decayed_event_relevance_30d: float | None = None
    decayed_event_relevance_0_3d: float | None = None
    decayed_event_relevance_4_10d: float | None = None
    decayed_event_relevance_11_30d: float | None = None
    days_since_last_signal: int | None = None
    days_since_last_dilution_signal: int | None = None
    days_since_last_warrant_signal: int | None = None
    days_since_last_capital_raising_signal: int | None = None
    form_8k_count_30d: int = 0
    form_periodic_count_30d: int = 0
    form_registration_count_30d: int = 0
    form_prospectus_count_30d: int = 0
    days_since_last_8k: int | None = None
    days_since_last_periodic: int | None = None
    days_since_last_registration: int | None = None
    days_since_last_prospectus: int | None = None
    latest_signal_is_dilution: int = 0
    latest_signal_is_warrant: int = 0
    latest_signal_is_capital_raising: int = 0
    latest_signal_is_8k: int = 0
    latest_signal_is_periodic: int = 0
    latest_signal_is_registration: int = 0
    latest_signal_is_prospectus: int = 0
    post_signal_return_pct: float | None = None
    structural_primary_bias: str | None = None
    structural_downside_1_20d_pct: float | None = None
    structural_upside_1_20d_pct: float | None = None
    forward_return_1_5d_pct: float | None = None
    forward_return_5_20d_pct: float | None = None
    forward_return_20_60d_pct: float | None = None
    label_up_1_5d: bool | None = None
    label_up_5_20d: bool | None = None
    label_up_20_60d: bool | None = None


class TrainingDatasetResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    ticker: str
    snapshot_version: str
    as_of_time: str
    dataset_stage: Literal["training_dataset_v1"]
    row_count: int
    rows: list[TrainingDatasetRow]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class SplitWindow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    split_name: Literal["train", "validation", "test"]
    start_date: str
    end_date: str
    row_count: int


class SplitReferenceRate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    split_name: Literal["train", "validation", "test"]
    actual_positive_rate: float = Field(ge=0.0, le=1.0)


class TrainingSplitResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    ticker: str
    snapshot_version: str
    as_of_time: str
    split_stage: Literal["training_split_v1"]
    label_horizon: Literal["1_5d", "5_20d", "20_60d"]
    eligible_row_count: int
    windows: list[SplitWindow]
    reference_actual_rates: list[SplitReferenceRate]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class BaselineMetric(BaseModel):
    model_config = ConfigDict(extra="forbid")

    split_name: Literal["train", "validation", "test"]
    horizon: Literal["1_5d"]
    row_count: int
    accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    predicted_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)
    actual_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)


class BaselineEvaluationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    ticker: str
    snapshot_version: str
    as_of_time: str
    evaluation_stage: Literal["baseline_evaluation_v1"]
    baseline_name: str
    metrics: list[BaselineMetric]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class TrainedModelFeatureWeight(BaseModel):
    model_config = ConfigDict(extra="forbid")

    feature_name: str
    weight: float
    mean: float
    std: float


class TrainedModelMetric(BaseModel):
    model_config = ConfigDict(extra="forbid")

    split_name: Literal["train", "validation", "test"]
    row_count: int
    accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    predicted_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)
    actual_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)


class TrainedModelComponent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    component_id: str
    feature_names: list[str]
    regularization_strength: float
    mixing_weight: float | None = None


class TrainedModelResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    ticker: str
    snapshot_version: str
    as_of_time: str
    model_stage: Literal["trained_model_v1"]
    model_name: str
    label_horizon: Literal["1_5d"]
    selected_candidate_id: str
    selected_feature_names: list[str]
    selection_strategy: str
    regularization_strength: float
    validation_selection_score: float | None = None
    decision_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    intercept: float
    component_models: list[TrainedModelComponent] = []
    feature_weights: list[TrainedModelFeatureWeight]
    metrics: list[TrainedModelMetric]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class WalkForwardWindowMetric(BaseModel):
    model_config = ConfigDict(extra="forbid")

    window_id: str
    train_end_date: str
    test_start_date: str
    test_end_date: str
    train_row_count: int
    test_row_count: int
    accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    predicted_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)
    actual_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)


class WalkForwardEvaluationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    ticker: str
    snapshot_version: str
    as_of_time: str
    evaluation_stage: Literal["walk_forward_v1"]
    model_name: str
    selected_feature_names: list[str] = []
    horizon: Literal["1_5d"]
    windows: list[WalkForwardWindowMetric]
    average_accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class ModelComparisonMetric(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_id: str
    model_label: str
    split_name: Literal["train", "validation", "test"]
    accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    predicted_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)
    actual_positive_rate: float | None = Field(default=None, ge=0.0, le=1.0)


class ModelComparisonResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    ticker: str
    snapshot_version: str
    as_of_time: str
    comparison_stage: Literal["model_comparison_v1"]
    horizon: Literal["1_5d"]
    best_validation_model_id: str
    best_test_model_id: str
    metrics: list[ModelComparisonMetric]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class SecurityStateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    issuer_name: DomainValue
    ticker: DomainValue
    daily_state: dict[str, DomainValue]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str


class ForecastHorizon(BaseModel):
    model_config = ConfigDict(extra="forbid")

    horizon: str
    probability_up: DomainValue
    probability_down: DomainValue
    expected_return: DomainValue


class ForecastResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    security_id: str
    snapshot_version: str
    as_of_time: str
    forecast_status: Literal["degraded", "ready_for_review"]
    horizons: list[ForecastHorizon]
    data_quality_flags: list[DataQualityFlag]
    lineage_ref: str
