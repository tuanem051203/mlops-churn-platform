"""Data loading, validation, and feature/target preparation."""

from pathlib import Path

import pandas as pd

TARGET_COLUMN = "Churn"
ID_COLUMN = "customerID"
REQUIRED_COLUMNS = {
    "customerID",
    "gender",
    "SeniorCitizen",
    "Partner",
    "Dependents",
    "tenure",
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "Contract",
    "PaperlessBilling",
    "PaymentMethod",
    "MonthlyCharges",
    "TotalCharges",
    "Churn",
}
VALID_TARGETS = {"Yes", "No"}


def load_data(path: str | Path) -> pd.DataFrame:
    """Load a CSV dataset and validate its schema."""
    data_path = Path(path)
    if not data_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {data_path}. Run `python -m src.download_data` first."
        )

    frame = pd.read_csv(data_path)
    validate_schema(frame)
    return frame


def validate_schema(frame: pd.DataFrame) -> None:
    """Raise ValueError when required columns or target values are invalid."""
    missing_columns = sorted(REQUIRED_COLUMNS - set(frame.columns))
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {missing_columns}")
    if frame.empty:
        raise ValueError("Dataset is empty.")

    target_values = set(frame[TARGET_COLUMN].dropna().unique())
    invalid_targets = sorted(target_values - VALID_TARGETS)
    if frame[TARGET_COLUMN].isna().any() or invalid_targets:
        raise ValueError(
            "Target column Churn must contain only 'Yes' or 'No' and no missing values. "
            f"Invalid values: {invalid_targets}"
        )


def prepare_features_target(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Clean known type issues and return model features and binary target."""
    validate_schema(frame)
    clean_frame = frame.copy()
    clean_frame["TotalCharges"] = pd.to_numeric(
        clean_frame["TotalCharges"], errors="coerce"
    )

    features = clean_frame.drop(columns=[TARGET_COLUMN, ID_COLUMN])
    target = clean_frame[TARGET_COLUMN].map({"No": 0, "Yes": 1}).astype("int8")
    return features, target


def feature_groups(features: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Infer numeric and categorical feature names from a prepared frame."""
    numeric = features.select_dtypes(include="number").columns.tolist()
    categorical = features.select_dtypes(exclude="number").columns.tolist()
    if not numeric or not categorical:
        raise ValueError("Expected both numeric and categorical features.")
    return numeric, categorical
