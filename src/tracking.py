"""MLflow tracking integration for customer churn training runs."""

from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.pipeline import Pipeline


def log_training_run(
    model: Pipeline,
    metrics: dict[str, Any],
    metadata: dict[str, Any],
    artifacts_dir: Path,
    input_example: pd.DataFrame,
    tracking_uri: str,
    experiment_name: str,
    registered_model_name: str,
    run_name: str | None = None,
) -> str:
    """Log and register one fitted model, returning its MLflow run ID."""
    import mlflow
    import mlflow.sklearn
    from mlflow.models import infer_signature

    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment_name)

    scalar_metrics = {
        key: float(value)
        for key, value in metrics.items()
        if isinstance(value, (int, float)) and not isinstance(value, bool)
    }
    parameters = {
        "algorithm": metadata["algorithm"],
        "random_state": metadata["random_state"],
        "test_size": metadata["test_size"],
        "training_rows": metadata["training_rows"],
        "test_rows": metadata["test_rows"],
        "feature_count": len(metadata["features"]),
    }
    predictions = model.predict(input_example)
    signature = infer_signature(input_example, predictions)

    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_params(parameters)
        mlflow.log_metrics(scalar_metrics)
        mlflow.set_tags(
            {
                "model_family": "customer_churn",
                "framework": "scikit-learn",
                "positive_class": metadata["positive_class"],
            }
        )
        mlflow.log_artifacts(str(artifacts_dir), artifact_path="training-artifacts")
        mlflow.sklearn.log_model(
            sk_model=model,
            name="model",
            signature=signature,
            input_example=input_example,
            registered_model_name=registered_model_name,
        )
        return run.info.run_id
