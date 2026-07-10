"""Request and response schemas for the prediction API."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

YesNo = Literal["Yes", "No"]
InternetService = Literal["DSL", "Fiber optic", "No"]
PhoneLines = Literal["Yes", "No", "No phone service"]
InternetAddon = Literal["Yes", "No", "No internet service"]


class PredictionRequest(BaseModel):
    """Validated feature values expected by the churn pipeline."""

    model_config = ConfigDict(extra="forbid")

    gender: Literal["Female", "Male"]
    SeniorCitizen: Literal[0, 1]
    Partner: YesNo
    Dependents: YesNo
    tenure: int = Field(ge=0)
    PhoneService: YesNo
    MultipleLines: PhoneLines
    InternetService: InternetService
    OnlineSecurity: InternetAddon
    OnlineBackup: InternetAddon
    DeviceProtection: InternetAddon
    TechSupport: InternetAddon
    StreamingTV: InternetAddon
    StreamingMovies: InternetAddon
    Contract: Literal["Month-to-month", "One year", "Two year"]
    PaperlessBilling: YesNo
    PaymentMethod: Literal[
        "Bank transfer (automatic)",
        "Credit card (automatic)",
        "Electronic check",
        "Mailed check",
    ]
    MonthlyCharges: float = Field(ge=0)
    TotalCharges: float | None = Field(default=None, ge=0)


class PredictionResponse(BaseModel):
    prediction: Literal["Yes", "No"]
    churn_probability: float = Field(ge=0, le=1)


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model_loaded: bool
