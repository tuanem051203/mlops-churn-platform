from fastapi.testclient import TestClient

from src.api import create_app
from src.train import save_artifacts, train_model


def request_payload(sample_frame, row_index=1):
    row = sample_frame.iloc[row_index].drop(labels=["customerID", "Churn"]).to_dict()
    row["TotalCharges"] = float(row["TotalCharges"])
    return row


def test_health_and_prediction(sample_frame, tmp_path):
    model, metrics, metadata = train_model(sample_frame)
    save_artifacts(model, metrics, metadata, tmp_path)
    app = create_app(tmp_path / "model.joblib")

    with TestClient(app) as client:
        health = client.get("/health")
        response = client.post("/predict", json=request_payload(sample_frame))

    assert health.status_code == 200
    assert health.json() == {"status": "ok", "model_loaded": True}
    assert response.status_code == 200
    assert response.json()["prediction"] in {"Yes", "No"}
    assert 0 <= response.json()["churn_probability"] <= 1


def test_prediction_rejects_invalid_input(sample_frame, tmp_path):
    model, metrics, metadata = train_model(sample_frame)
    save_artifacts(model, metrics, metadata, tmp_path)
    payload = request_payload(sample_frame)
    payload["tenure"] = -1
    payload["unexpected"] = "value"

    with TestClient(create_app(tmp_path / "model.joblib")) as client:
        response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_startup_fails_when_model_is_missing(tmp_path):
    app = create_app(tmp_path / "missing.joblib")

    try:
        with TestClient(app):
            pass
    except FileNotFoundError as error:
        assert "Run `python -m src.train` first" in str(error)
    else:
        raise AssertionError("API startup should fail when the model is missing")
