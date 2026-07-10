"""FastAPI application serving customer churn predictions."""

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator

import joblib
import pandas as pd
from fastapi import FastAPI, Request

from src.schemas import HealthResponse, PredictionRequest, PredictionResponse

DEFAULT_MODEL_PATH = Path("artifacts/model.joblib")


def load_model(model_path: Path) -> Any:
    """Load a trusted, locally generated model artifact."""
    if not model_path.is_file():
        raise FileNotFoundError(
            f"Model not found: {model_path}. Run `python -m src.train` first."
        )
    model = joblib.load(model_path)
    if not hasattr(model, "predict") or not hasattr(model, "predict_proba"):
        raise TypeError("Loaded artifact does not implement the prediction interface.")
    return model


def create_app(model_path: str | Path | None = None) -> FastAPI:
    """Create an API instance configured with a local model artifact."""
    configured_path = Path(
        model_path or os.getenv("MODEL_PATH", str(DEFAULT_MODEL_PATH))
    )

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        application.state.model = load_model(configured_path)
        yield
        application.state.model = None

    application = FastAPI(
        title="Customer Churn Prediction API",
        version="1.0.0",
        lifespan=lifespan,
    )

    @application.get("/health", response_model=HealthResponse, tags=["system"])
    def health(request: Request) -> HealthResponse:
        return HealthResponse(
            status="ok",
            model_loaded=getattr(request.app.state, "model", None) is not None,
        )

    @application.post(
        "/predict", response_model=PredictionResponse, tags=["prediction"]
    )
    def predict(
        payload: PredictionRequest, request: Request
    ) -> PredictionResponse:
        features = pd.DataFrame([payload.model_dump()])
        model = request.app.state.model
        prediction = int(model.predict(features)[0])
        probability = float(model.predict_proba(features)[0, 1])
        return PredictionResponse(
            prediction="Yes" if prediction == 1 else "No",
            churn_probability=probability,
        )

    return application


app = create_app()
