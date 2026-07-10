import pandas as pd
import pytest


@pytest.fixture
def sample_frame() -> pd.DataFrame:
    """Small valid frame with both target classes for fast unit tests."""
    rows = []
    for index in range(20):
        churn = "Yes" if index % 3 == 0 else "No"
        rows.append(
            {
                "customerID": f"C-{index:04d}",
                "gender": "Female" if index % 2 else "Male",
                "SeniorCitizen": int(index % 4 == 0),
                "Partner": "Yes" if index % 2 else "No",
                "Dependents": "No",
                "tenure": index + 1,
                "PhoneService": "Yes",
                "MultipleLines": "No",
                "InternetService": "Fiber optic" if churn == "Yes" else "DSL",
                "OnlineSecurity": "No",
                "OnlineBackup": "Yes",
                "DeviceProtection": "No",
                "TechSupport": "No" if churn == "Yes" else "Yes",
                "StreamingTV": "Yes",
                "StreamingMovies": "No",
                "Contract": "Month-to-month" if churn == "Yes" else "Two year",
                "PaperlessBilling": "Yes",
                "PaymentMethod": "Electronic check",
                "MonthlyCharges": 50.0 + index,
                "TotalCharges": " " if index == 0 else str((50.0 + index) * (index + 1)),
                "Churn": churn,
            }
        )
    return pd.DataFrame(rows)
