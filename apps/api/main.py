from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from packages.domain.service import (
    SnapshotNotFoundError,
    load_baseline_evaluation,
    load_capital_structure_summary,
    load_filing_facts,
    load_filing_signals,
    load_filings,
    load_forecast_package,
    load_forecast,
    load_market_features,
    load_market_history,
    load_market_labels,
    load_manifest,
    load_model_comparison,
    load_predictive_readiness,
    load_prediction_outlook,
    load_model_research,
    load_signal_engine,
    load_state,
    load_trained_model,
    load_training_split,
    load_training_dataset,
    load_walk_forward_evaluation,
    load_treasury_funding_summary,
    load_warrant_state,
)

app = FastAPI(title="MQFS API", version="0.1.0")
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def workbench():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/v1/securities/{security_id}/manifest")
def get_manifest(security_id: str):
    try:
        return load_manifest(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"snapshot not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/state")
def get_state(security_id: str):
    try:
        return load_state(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"state not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/forecast")
def get_forecast(security_id: str):
    try:
        return load_forecast(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"forecast not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/filings")
def get_filings(security_id: str):
    try:
        return load_filings(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"filings not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/filings/signals")
def get_filing_signals(security_id: str):
    try:
        return load_filing_signals(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"filing signals not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/filings/facts")
def get_filing_facts(security_id: str):
    try:
        return load_filing_facts(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"filing facts not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/warrants")
def get_warrant_state(security_id: str):
    try:
        return load_warrant_state(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"warrant state not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/capital-structure")
def get_capital_structure_summary(security_id: str):
    try:
        return load_capital_structure_summary(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"capital structure summary not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/treasury-funding")
def get_treasury_funding_summary(security_id: str):
    try:
        return load_treasury_funding_summary(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"treasury funding summary not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/forecast-package")
def get_forecast_package(security_id: str):
    try:
        return load_forecast_package(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"forecast package not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/predictive-readiness")
def get_predictive_readiness(security_id: str):
    try:
        return load_predictive_readiness(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"predictive readiness not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/market-history")
def get_market_history(security_id: str):
    try:
        return load_market_history(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"market history not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/market-features")
def get_market_features(security_id: str):
    try:
        return load_market_features(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"market features not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/market-labels")
def get_market_labels(security_id: str):
    try:
        return load_market_labels(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"market labels not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/training-dataset")
def get_training_dataset(security_id: str):
    try:
        return load_training_dataset(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"training dataset not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/training-split")
def get_training_split(security_id: str):
    try:
        return load_training_split(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"training split not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/baseline-evaluation")
def get_baseline_evaluation(security_id: str):
    try:
        return load_baseline_evaluation(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"baseline evaluation not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/trained-model")
def get_trained_model(security_id: str):
    try:
        return load_trained_model(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"trained model not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/walk-forward-evaluation")
def get_walk_forward_evaluation(security_id: str):
    try:
        return load_walk_forward_evaluation(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"walk-forward evaluation not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/model-comparison")
def get_model_comparison(security_id: str):
    try:
        return load_model_comparison(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"model comparison not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/signal-engine")
def get_signal_engine(security_id: str, lookback_sessions: int = 10):
    try:
        return load_signal_engine(security_id, lookback_sessions=lookback_sessions)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"signal engine not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/prediction-outlook")
def get_prediction_outlook(security_id: str, lookback_sessions: int = 10):
    try:
        return load_prediction_outlook(security_id, lookback_sessions=lookback_sessions)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"prediction outlook not found: {exc}") from exc


@app.get("/v1/securities/{security_id}/model-research")
def get_model_research(security_id: str):
    try:
        return load_model_research(security_id)
    except SnapshotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"model research not found: {exc}") from exc
