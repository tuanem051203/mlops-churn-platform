"""Train and persist the customer churn classification pipeline."""

import argparse
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import feature_groups, load_data, prepare_features_target
from src.evaluate import evaluate_classifier
from src.tracking import log_training_run

RANDOM_STATE = 42
TEST_SIZE = 0.2


def build_pipeline(numeric: list[str], categorical: list[str]) -> Pipeline:
    """Build a leakage-safe preprocessing and classification pipeline."""
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, numeric),
            ("categorical", categorical_pipeline, categorical),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                    solver="liblinear",
                ),
            ),
        ]
    )


def train_model(frame: pd.DataFrame) -> tuple[Pipeline, dict[str, Any], dict[str, Any]]:
    """Split data, fit the pipeline, and return model, metrics, and metadata."""
    features, target = prepare_features_target(frame)
    numeric, categorical = feature_groups(features)
    x_train, x_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=TEST_SIZE,
        stratify=target,
        random_state=RANDOM_STATE,
    )

    model = build_pipeline(numeric, categorical)
    model.fit(x_train, y_train)
    metrics = evaluate_classifier(model, x_test, y_test)
    majority_accuracy = float(y_test.value_counts(normalize=True).max())
    metrics["majority_class_accuracy"] = majority_accuracy

    metadata = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "pandas_version": pd.__version__,
        "scikit_learn_version": sklearn.__version__,
        "algorithm": "LogisticRegression",
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "training_rows": len(x_train),
        "test_rows": len(x_test),
        "features": features.columns.tolist(),
        "numeric_features": numeric,
        "categorical_features": categorical,
        "positive_class": "Churn=Yes",
    }
    return model, metrics, metadata


def save_artifacts(
    model: Pipeline,
    metrics: dict[str, Any],
    metadata: dict[str, Any],
    output_dir: Path,
) -> None:
    """Persist the fitted pipeline and its reproducibility information."""
    output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_dir / "model.joblib")
    for filename, payload in (
        ("metrics.json", metrics),
        ("metadata.json", metadata),
    ):
        with (output_dir / filename).open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2, ensure_ascii=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-path",
        type=Path,
        default=Path("data/raw/telco_customer_churn.csv"),
    )
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts"))
    parser.add_argument(
        "--tracking-uri",
        default="sqlite:///mlflow.db",
        help="MLflow tracking server URI (default: local SQLite database).",
    )
    parser.add_argument("--experiment-name", default="customer-churn")
    parser.add_argument("--registered-model-name", default="CustomerChurnModel")
    parser.add_argument("--run-name", default=None)
    parser.add_argument(
        "--no-mlflow",
        action="store_true",
        help="Train and save local artifacts without creating an MLflow run.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    frame = load_data(args.data_path)
    model, metrics, metadata = train_model(frame)
    save_artifacts(model, metrics, metadata, args.output_dir)

    run_id = None
    if not args.no_mlflow:
        features, _ = prepare_features_target(frame)
        run_id = log_training_run(
            model=model,
            metrics=metrics,
            metadata=metadata,
            artifacts_dir=args.output_dir,
            input_example=features.head(5),
            tracking_uri=args.tracking_uri,
            experiment_name=args.experiment_name,
            registered_model_name=args.registered_model_name,
            run_name=args.run_name,
        )

    print(json.dumps(metrics, indent=2))
    print(f"Saved model and reports to: {args.output_dir.resolve()}")
    if run_id:
        print(f"MLflow run ID: {run_id}")


if __name__ == "__main__":
    main()
