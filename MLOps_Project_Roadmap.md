# Fresher MLOps Project Roadmap

> Mục tiêu: Xây dựng **01 dự án MLOps End-to-End** vừa sức với Fresher
> nhưng vẫn thể hiện đầy đủ kiến thức quan trọng mà nhà tuyển dụng mong
> đợi.

------------------------------------------------------------------------

# 1. Mục tiêu dự án

Thay vì xây dựng một nền tảng MLOps hoặc LLMOps quy mô lớn, dự án chỉ
tập trung vào việc triển khai và vận hành một mô hình Machine Learning
theo quy trình production.

Ví dụ bài toán:

-   Customer Churn Prediction
-   Credit Risk Classification
-   Loan Default Prediction
-   Titanic Survival Prediction
-   Bank Marketing Prediction

Dataset không cần quá lớn. Điều quan trọng là toàn bộ quy trình MLOps.

------------------------------------------------------------------------

# 2. Kiến trúc dự án

``` text
Dataset
   │
   ▼
Training
   │
   ▼
MLflow Tracking
   │
   ▼
Model Registry
   │
   ▼
FastAPI
   │
   ▼
Docker
   │
   ▼
GitHub Actions
   │
   ▼
Docker Hub
   │
   ▼
Kubernetes
   │
   ▼
Prometheus + Grafana
```

------------------------------------------------------------------------

# 3. Các giai đoạn thực hiện

## Giai đoạn 1 - Xây dựng mô hình

### Mục tiêu

Có một mô hình hoạt động tốt.

### Công việc

-   Thu thập dataset
-   Làm sạch dữ liệu
-   Feature Engineering cơ bản
-   Train mô hình
-   Đánh giá Accuracy/F1
-   Lưu model bằng joblib

**Kết quả**

-   model.pkl
-   notebook train

------------------------------------------------------------------------

## Giai đoạn 2 - MLflow

### Mục tiêu

Theo dõi toàn bộ quá trình train.

### Công việc

-   Tracking Experiment
-   Logging Parameters
-   Logging Metrics
-   Logging Artifacts
-   Đăng ký Model Registry

**Kết quả**

-   Có lịch sử các lần train.
-   Có Model Registry.

------------------------------------------------------------------------

## Giai đoạn 3 - Xây dựng Prediction API

### Mục tiêu

Cho phép client gọi API dự đoán.

### API

-   GET /health
-   POST /predict

### Công việc

-   Load model
-   Validate dữ liệu
-   Prediction
-   Trả kết quả JSON

------------------------------------------------------------------------

## Giai đoạn 4 - Docker

### Mục tiêu

Container hóa ứng dụng.

### Công việc

-   Dockerfile
-   docker-compose
-   Chạy local bằng container

------------------------------------------------------------------------

## Giai đoạn 5 - Kubernetes

### Mục tiêu

Triển khai production.

### Thành phần

-   Namespace
-   Deployment
-   Service
-   Ingress

Không cần HA Cluster hoặc Service Mesh.

------------------------------------------------------------------------

## Giai đoạn 6 - CI/CD

### Mục tiêu

Tự động hóa triển khai.

### GitHub Actions

-   Lint
-   Unit Test
-   Build Docker Image
-   Push Docker Hub
-   Deploy Kubernetes

------------------------------------------------------------------------

## Giai đoạn 7 - Monitoring

### Mục tiêu

Quan sát hệ thống.

### Theo dõi

-   API Latency
-   Request Count
-   CPU
-   Memory
-   Error Rate

### Công cụ

-   Prometheus
-   Grafana

------------------------------------------------------------------------

## Giai đoạn 8 - Logging

### Mục tiêu

Theo dõi lỗi.

### Công cụ

-   Loki
-   Grafana Logs

------------------------------------------------------------------------

# 4. Công nghệ sử dụng

  Thành phần       Công nghệ
  ---------------- ----------------------
  ML               Scikit-learn
  API              FastAPI
  Tracking         MLflow
  Container        Docker
  CI/CD            GitHub Actions
  Registry         Docker Hub
  Orchestration    Kubernetes
  Monitoring       Prometheus + Grafana
  Logging          Loki
  Source Control   Git + GitHub

------------------------------------------------------------------------

# 5. Những gì KHÔNG làm

Để đảm bảo hoàn thành trong thời gian hợp lý, dự án sẽ chưa triển khai:

-   Kubeflow
-   KServe
-   Service Mesh
-   Multi-cluster Kubernetes
-   Feature Store
-   Auto Retraining
-   Drift Detection nâng cao
-   GPU Scheduling
-   Multi-model Serving
-   Mini SageMaker

Các nội dung này có thể đưa vào phần "Future Work".

------------------------------------------------------------------------

# 6. Tiêu chí hoàn thành

-   Có mô hình Machine Learning.
-   Có MLflow Tracking.
-   Có Model Registry.
-   Có REST API.
-   Docker hóa thành công.
-   Deploy lên Kubernetes.
-   CI/CD tự động.
-   Dashboard Prometheus + Grafana hoạt động.
-   Có README và video demo.

------------------------------------------------------------------------

# 7. Giá trị khi đưa vào CV

Sau khi hoàn thành, bạn có thể chứng minh rằng mình đã thực hành:

-   End-to-End MLOps Pipeline
-   Experiment Tracking
-   Model Registry
-   Model Serving
-   Docker & Kubernetes
-   CI/CD
-   Monitoring & Logging
-   Triển khai ứng dụng ML ở mức production cơ bản

Đây là một phạm vi phù hợp với Fresher nhưng vẫn bao phủ các kỹ năng cốt
lõi mà nhiều vị trí MLOps yêu cầu.
