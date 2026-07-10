# MLOps Kubernetes End-to-End Platform

End-to-end MLOps project using scikit-learn, MLflow, FastAPI, Docker, Kubernetes, CI/CD, Prometheus, Grafana and Loki.

## Giai đoạn 1 — Customer Churn Model

Baseline hiện tại dự đoán khả năng khách hàng rời dịch vụ bằng Logistic Regression. Preprocessing và classifier được đóng gói trong cùng một scikit-learn Pipeline để tránh data leakage và có thể dùng trực tiếp ở API sau này.

### Yêu cầu

- Python 3.11 hoặc 3.12
- PowerShell (các lệnh bên dưới dành cho Windows)

### 1. Tạo môi trường

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Tải dataset

```powershell
python -m src.download_data
```

Lệnh tải public dataset **IBM Telco Customer Churn** vào `data/raw/telco_customer_churn.csv`. Dataset gốc không được commit vào Git.

Nguồn: [IBM Telco Customer Churn repository](https://github.com/IBM/telco-customer-churn-on-icp4d). Cột mục tiêu `Churn` có hai giá trị `Yes` và `No`. Dataset chỉ phù hợp cho học tập/demo; cần rà soát nguồn gốc, tính đại diện và yêu cầu pháp lý trước khi dùng cho quyết định thực tế.

### 3. Khám phá dữ liệu

```powershell
jupyter notebook notebooks/01_eda.ipynb
```

### 4. Train mô hình

```powershell
python -m src.train --data-path data/raw/telco_customer_churn.csv --output-dir artifacts
```

Kết quả:

- `artifacts/model.joblib`: toàn bộ preprocessing + classifier.
- `artifacts/metrics.json`: accuracy, precision, recall, F1, ROC-AUC và confusion matrix.
- `artifacts/metadata.json`: phiên bản môi trường, feature, thời gian train và cấu hình chia dữ liệu.

Chỉ load file Joblib từ nguồn tin cậy vì deserialize file không tin cậy có thể thực thi mã độc.

### 5. Chạy test

```powershell
pytest -q
```

Test sử dụng dữ liệu nhỏ sinh trong bộ nhớ, không cần tải dataset thật.

### Tiêu chí hoàn thành

- Script train chạy lại được bằng một lệnh.
- F1 của lớp churn đạt tối thiểu 0.60.
- ROC-AUC đạt tối thiểu 0.75.
- Accuracy tốt hơn baseline luôn chọn lớp phổ biến.
- Model lưu xong có thể load và dự đoán lại.
- Toàn bộ test vượt qua.

Hướng dẫn và checklist chi tiết: [Giai đoạn 1 — Xây dựng mô hình](document/phase-01-model-development.md).

## Giai đoạn 2 — MLflow Tracking và Model Registry

Lệnh train mặc định tạo một MLflow run trong experiment `customer-churn`, log
parameters, metrics và artifacts, sau đó đăng ký pipeline với tên
`CustomerChurnModel`:

```powershell
python -m src.train --data-path data/raw/telco_customer_churn.csv --output-dir artifacts
```

Tracking metadata được lưu trong `mlflow.db`; artifacts của MLflow được lưu cục
bộ và không commit vào Git. Mở giao diện MLflow bằng:

```powershell
mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlruns --host 127.0.0.1 --port 5000
```

Sau đó truy cập `http://127.0.0.1:5000`, xem experiment **customer-churn** và
registered model **CustomerChurnModel**. Có thể tùy chỉnh mỗi lần train:

```powershell
python -m src.train `
  --tracking-uri sqlite:///mlflow.db `
  --experiment-name customer-churn `
  --registered-model-name CustomerChurnModel `
  --run-name logistic-regression-baseline
```

Dùng `--no-mlflow` khi chỉ cần tạo artifacts cục bộ. Với môi trường dùng chung,
thay `--tracking-uri` bằng URI của MLflow Tracking Server thay vì SQLite local.

## Giai đoạn 3 — Prediction API

Sau khi có `artifacts/model.joblib`, khởi động FastAPI:

```powershell
uvicorn src.api:app --host 127.0.0.1 --port 8000 --reload
```

- Health check: `GET http://127.0.0.1:8000/health`
- Prediction: `POST http://127.0.0.1:8000/predict`
- OpenAPI/Swagger: `http://127.0.0.1:8000/docs`

Payload mẫu và hướng dẫn chi tiết: [Giai đoạn 3 — Prediction API](document/phase-03-prediction-api.md).

## Giai đoạn 4 — Docker

Train model rồi build và chạy Prediction API bằng Compose:

```powershell
python -m src.train
docker compose up --build -d
docker compose ps
```

API được publish tại `http://127.0.0.1:8000`. Dừng bằng `docker compose down`.
Hướng dẫn build, kiểm tra và xử lý lỗi: [Giai đoạn 4 — Docker](document/phase-04-docker.md).
