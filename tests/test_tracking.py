import sys
from types import ModuleType, SimpleNamespace

from src.data import prepare_features_target
from src.tracking import log_training_run
from src.train import save_artifacts, train_model


def test_log_training_run_logs_and_registers_model(sample_frame, tmp_path, monkeypatch):
    model, metrics, metadata = train_model(sample_frame)
    save_artifacts(model, metrics, metadata, tmp_path)
    features, _ = prepare_features_target(sample_frame)
    calls = {}

    class RunContext:
        def __enter__(self):
            return SimpleNamespace(info=SimpleNamespace(run_id="run-123"))

        def __exit__(self, *args):
            return None

    mlflow = ModuleType("mlflow")
    mlflow.__path__ = []
    mlflow.set_tracking_uri = lambda value: calls.update(tracking_uri=value)
    mlflow.set_experiment = lambda value: calls.update(experiment=value)
    mlflow.start_run = lambda run_name=None: RunContext()
    mlflow.log_params = lambda value: calls.update(params=value)
    mlflow.log_metrics = lambda value: calls.update(metrics=value)
    mlflow.set_tags = lambda value: calls.update(tags=value)
    mlflow.log_artifacts = lambda *args, **kwargs: calls.update(artifacts=(args, kwargs))

    sklearn_module = ModuleType("mlflow.sklearn")
    sklearn_module.log_model = lambda **kwargs: calls.update(model=kwargs)
    mlflow.sklearn = sklearn_module
    models_module = ModuleType("mlflow.models")
    models_module.infer_signature = lambda inputs, outputs: "signature"

    monkeypatch.setitem(sys.modules, "mlflow", mlflow)
    monkeypatch.setitem(sys.modules, "mlflow.sklearn", sklearn_module)
    monkeypatch.setitem(sys.modules, "mlflow.models", models_module)

    run_id = log_training_run(
        model=model,
        metrics=metrics,
        metadata=metadata,
        artifacts_dir=tmp_path,
        input_example=features.head(3),
        tracking_uri="sqlite:///test.db",
        experiment_name="test-experiment",
        registered_model_name="TestModel",
    )

    assert run_id == "run-123"
    assert calls["tracking_uri"] == "sqlite:///test.db"
    assert calls["experiment"] == "test-experiment"
    assert "confusion_matrix" not in calls["metrics"]
    assert calls["model"]["registered_model_name"] == "TestModel"
    assert calls["model"]["name"] == "model"
