import joblib
import numpy as np

from src.data import prepare_features_target
from src.train import save_artifacts, train_model


def test_pipeline_trains_predicts_and_reloads(sample_frame, tmp_path):
    model, metrics, metadata = train_model(sample_frame)
    features, _ = prepare_features_target(sample_frame)

    predictions = model.predict(features.head(4))
    probabilities = model.predict_proba(features.head(4))[:, 1]

    assert len(predictions) == 4
    assert np.all((probabilities >= 0) & (probabilities <= 1))
    assert {"accuracy", "precision", "recall", "f1", "roc_auc"} <= metrics.keys()

    save_artifacts(model, metrics, metadata, tmp_path)
    loaded_model = joblib.load(tmp_path / "model.joblib")
    np.testing.assert_array_equal(predictions, loaded_model.predict(features.head(4)))
    assert (tmp_path / "metrics.json").is_file()
    assert (tmp_path / "metadata.json").is_file()
