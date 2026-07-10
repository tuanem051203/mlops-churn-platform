# Giai đoạn 2 — MLflow Tracking và Model Registry

## Mục tiêu

Mỗi lần huấn luyện tạo một MLflow run có thể truy vết, so sánh và tái sử dụng.
Pipeline scikit-learn được log kèm input example, model signature và đăng ký vào
Model Registry.

## Nội dung được theo dõi

- Parameters: thuật toán, random seed, test size, số dòng train/test và số feature.
- Metrics: accuracy, precision, recall, F1, ROC-AUC và majority-class accuracy.
- Artifacts: `model.joblib`, `metrics.json`, `metadata.json`.
- Tags: model family, framework và positive class.
- MLflow Model: pipeline preprocessing + classifier, signature và input example.

`confusion_matrix` là cấu trúc 2 chiều nên được giữ trong `metrics.json`; MLflow
metrics chỉ nhận giá trị số vô hướng.

## Chạy local

```powershell
pip install -r requirements.txt
python -m src.download_data
python -m src.train --run-name logistic-regression-baseline
mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlruns --host 127.0.0.1 --port 5000
```

Mở `http://127.0.0.1:5000` và kiểm tra:

1. Experiment `customer-churn` có run mới và đầy đủ params/metrics/artifacts.
2. Models có registered model `CustomerChurnModel`.
3. Lần train tiếp theo tạo một run và model version mới.

## Tracking server dùng chung

```powershell
python -m src.train --tracking-uri http://mlflow.example.internal:5000
```

Không dùng SQLite trên ổ mạng hoặc cho nhiều process ghi đồng thời. Trong môi
trường dùng chung, server nên dùng database backend và artifact store riêng.

## Tiêu chí hoàn thành

- Mỗi lần train có lịch sử run trong MLflow.
- Parameters, scalar metrics và artifacts được log đầy đủ.
- Model có signature, input example và một version trong Model Registry.
- Có thể mở MLflow UI và so sánh các lần train.
- Test tự động cho tracking integration vượt qua.
