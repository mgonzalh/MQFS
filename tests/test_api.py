from fastapi.testclient import TestClient

from apps.api.main import app


client = TestClient(app)


def test_healthcheck():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_workbench_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "MQFS · Mesa de análisis" in response.text


def test_manifest_endpoint():
    response = client.get("/v1/securities/mbrx/manifest")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["snapshot_version"] == "mbrx-2026-07-20-v1"


def test_state_endpoint_has_explicit_unknowns():
    response = client.get("/v1/securities/mbrx/state")
    assert response.status_code == 200
    payload = response.json()
    assert payload["daily_state"]["market_regime"]["semantic_status"] == "missing"


def test_forecast_endpoint_is_degraded_not_fabricated():
    response = client.get("/v1/securities/mbrx/forecast")
    assert response.status_code == 200
    payload = response.json()
    assert payload["forecast_status"] == "degraded"
    assert payload["horizons"][0]["probability_up"]["value"] is None


def test_filings_endpoint():
    response = client.get("/v1/securities/mbrx/filings")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["cik"] == "0001659617"
    assert len(payload["filings"]) >= 1


def test_filing_signals_endpoint():
    response = client.get("/v1/securities/mbrx/filings/signals")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert len(payload["signals"]) >= 1
    assert "warrants" in payload["signals"][0]["candidate_topics"]


def test_filing_facts_endpoint():
    response = client.get("/v1/securities/mbrx/filings/facts")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert len(payload["facts"]) >= 2
    fact_types = {fact["fact_type"] for fact in payload["facts"]}
    assert "warrant_exercise_price" in fact_types
    assert "atm_capacity_max_gross_sales" in fact_types
    assert "atm_net_proceeds_may_2026" in fact_types
    assert "cash_and_cash_equivalents" in fact_types
    assert "net_cash_used_in_operating_activities" in fact_types


def test_warrants_endpoint():
    response = client.get("/v1/securities/mbrx/warrants")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["warrant_share_registration"]["value"] == 6367956.0
    assert payload["warrant_exercise_price"]["value"] == 2.01
    assert payload["warrants_exercised_shares"]["value"] == 1361500.0
    assert payload["remaining_registered_warrant_shares"]["semantic_status"] == "inferred"
    assert payload["remaining_registered_warrant_shares"]["value"] == 5006456.0


def test_capital_structure_endpoint():
    response = client.get("/v1/securities/mbrx/capital-structure")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["capital_structure_status"]["value"] == "elevated_warrant_overhang"
    assert payload["warrant_overhang_ratio"]["semantic_status"] == "inferred"
    assert payload["warrant_overhang_ratio"]["value"] > 0.7


def test_treasury_funding_endpoint():
    response = client.get("/v1/securities/mbrx/treasury-funding")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["atm_capacity_max_gross_sales"]["value"] == 8.2
    assert payload["atm_gross_sales_consumed_estimated"]["semantic_status"] == "inferred"
    assert round(payload["atm_gross_sales_consumed_estimated"]["value"], 3) == 0.843
    assert payload["atm_capacity_remaining_estimated"]["semantic_status"] == "inferred"
    assert round(payload["atm_capacity_remaining_estimated"]["value"], 3) == 7.357
    assert payload["atm_consumed_ratio_estimated"]["semantic_status"] == "inferred"
    assert round(payload["atm_consumed_ratio_estimated"]["value"], 3) == 0.103
    assert payload["atm_remaining_ratio_estimated"]["semantic_status"] == "inferred"
    assert round(payload["atm_remaining_ratio_estimated"]["value"], 3) == 0.897
    assert payload["observed_warrant_gross_proceeds"]["value"] == 2.7
    assert payload["cash_balance"]["value"] == 10317.0
    assert payload["burn_rate"]["semantic_status"] == "inferred"
    assert payload["runway_months"]["semantic_status"] == "inferred"


def test_forecast_package_endpoint():
    response = client.get("/v1/securities/mbrx/forecast-package")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["forecast_status"] == "driver_based"
    assert payload["model_stage"] == "structural_signal_v1"
    assert payload["primary_bias"] == "downside"
    assert payload["downside_probability_1_20d_pct"]["value"] > payload["upside_probability_1_20d_pct"]["value"]
    assert len(payload["driver_scorecard"]) == 3
    assert len(payload["scenarios"]) >= 1


def test_predictive_readiness_endpoint():
    response = client.get("/v1/securities/mbrx/predictive-readiness")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["readiness_stage"] == "market_model_pending"
    assert payload["market_history_status"]["value"] == "integrado de forma provisional"
    assert len(payload["required_datasets"]) >= 1
    assert len(payload["milestones"]) >= 1


def test_market_history_endpoint():
    response = client.get("/v1/securities/mbrx/market-history")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["source_classification"] == "provisional_market_data"
    assert len(payload["bars"]) > 100


def test_market_features_endpoint():
    response = client.get("/v1/securities/mbrx/market-features")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["feature_stage"] == "market_features_v1"
    assert len(payload["rows"]) > 100


def test_market_labels_endpoint():
    response = client.get("/v1/securities/mbrx/market-labels")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["label_stage"] == "market_labels_v1"
    assert len(payload["rows"]) > 100


def test_training_dataset_endpoint():
    response = client.get("/v1/securities/mbrx/training-dataset")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["dataset_stage"] == "training_dataset_v1"
    assert payload["row_count"] > 100


def test_training_split_endpoint():
    response = client.get("/v1/securities/mbrx/training-split")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["split_stage"] == "training_split_v1"
    assert len(payload["windows"]) == 3


def test_baseline_evaluation_endpoint():
    response = client.get("/v1/securities/mbrx/baseline-evaluation")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["evaluation_stage"] == "baseline_evaluation_v1"
    assert len(payload["metrics"]) == 3


def test_trained_model_endpoint():
    response = client.get("/v1/securities/mbrx/trained-model")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["model_stage"] == "trained_model_v1"
    assert len(payload["metrics"]) == 3
    assert len(payload["feature_weights"]) >= 3


def test_walk_forward_evaluation_endpoint():
    response = client.get("/v1/securities/mbrx/walk-forward-evaluation")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["evaluation_stage"] == "walk_forward_v1"
    assert len(payload["windows"]) >= 1


def test_model_comparison_endpoint():
    response = client.get("/v1/securities/mbrx/model-comparison")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["comparison_stage"] == "model_comparison_v1"
    assert len(payload["metrics"]) >= 6


def test_signal_engine_endpoint():
    response = client.get("/v1/securities/mbrx/signal-engine?lookback_sessions=8")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["lookback_sessions"] == 8
    assert payload["warrant_execution_signal"]["label"] in {"alta", "media", "baja", "no estructurada"}
    assert payload["atm_usage_signal"]["label"] in {"alta", "media", "baja", "no estructurada"}
    assert payload["selling_pressure_breakdown"]["dominant"] in {"warrants", "ATM", "técnica/mercado", "sin lectura"}
    assert len(payload["selling_pressure_timeline"]) == 8
    assert len(payload["signal_horizons"]) == 3
    assert len(payload["conflict_detector"]) == 3
    assert len(payload["execution_proxy_detector"]) == 4


def test_prediction_outlook_endpoint():
    response = client.get("/v1/securities/mbrx/prediction-outlook?lookback_sessions=8")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["mode"] in {"modelo_validado", "heuristica_con_datos_reales", "lectura_degradada"}
    assert payload["tactical_bias"] in {"upside", "downside", "neutral"}
    assert payload["tactical_conviction"] in {"alta", "media", "baja"}
    assert payload["tactical_dominant_source"] in {"warrants", "ATM", "técnica/mercado", "sin lectura"}
    assert len(payload["callouts"]) >= 4
    assert len(payload["cards"]) >= 6
    assert len(payload["operational_marker"]) == 3
    assert len(payload["action_plan"]) == 3
    assert len(payload["rules_engine"]) == 3
    assert len(payload["conviction_timeline"]) == 8
    assert len(payload["price_scenarios"]) >= 3
    assert len(payload["signal_horizons"]) == 3
    assert len(payload["conflict_detector"]) == 3
    assert payload["today_status"]["title"].startswith("Estado hoy:")


def test_model_research_endpoint():
    response = client.get("/v1/securities/mbrx/model-research")
    assert response.status_code == 200
    payload = response.json()
    assert payload["security_id"] == "mbrx"
    assert payload["current_champion_candidate_id"]
    assert payload["current_challenger_candidate_id"] is not None
    assert payload["baseline_test_accuracy"] is not None
    assert payload["trained_model_test_accuracy"] is not None
    assert len(payload["candidates"]) >= 4


def test_unknown_security_returns_404():
    response = client.get("/v1/securities/unknown/state")
    assert response.status_code == 404
