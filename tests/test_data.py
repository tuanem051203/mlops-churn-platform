import pytest

from src.data import prepare_features_target, validate_schema


def test_missing_required_column_raises(sample_frame):
    invalid = sample_frame.drop(columns=["Contract"])
    with pytest.raises(ValueError, match="missing required columns"):
        validate_schema(invalid)


def test_invalid_target_raises(sample_frame):
    invalid = sample_frame.copy()
    invalid.loc[0, "Churn"] = "Maybe"
    with pytest.raises(ValueError, match="only 'Yes' or 'No'"):
        validate_schema(invalid)


def test_prepare_features_converts_total_charges(sample_frame):
    features, target = prepare_features_target(sample_frame)
    assert "customerID" not in features.columns
    assert "Churn" not in features.columns
    assert features["TotalCharges"].isna().sum() == 1
    assert set(target.unique()) == {0, 1}
