# Giai đoạn 4 — Docker

## Mục tiêu

Đóng gói Prediction API và model artifact thành một container image có thể chạy
nhất quán trên máy local, CI và Kubernetes ở giai đoạn tiếp theo.

## Thành phần

- `Dockerfile`: tạo image API từ `python:3.11-slim`.
- `requirements-api.txt`: chỉ chứa dependency runtime, không gồm Jupyter,
  pytest hoặc MLflow server.
- `.dockerignore`: giảm build context và ngăn dataset, virtual environment,
  MLflow database lọt vào image.
- `compose.yaml`: cấu hình port, healthcheck và hardening cơ bản.

Image chứa `artifacts/model.joblib`. Vì vậy phải train model trước mỗi khi muốn
đóng gói model version mới:

```powershell
python -m src.train
```

Chỉ đóng gói model Joblib do project tin cậy tạo ra.

## Cách 1 — Docker Compose

Build và chạy nền:

```powershell
docker compose up --build -d
```

Kiểm tra:

```powershell
docker compose ps
Invoke-RestMethod http://127.0.0.1:8000/health
```

Swagger UI: `http://127.0.0.1:8000/docs`.

Xem log:

```powershell
docker compose logs -f prediction-api
```

Dừng và xóa container/network của Compose:

```powershell
docker compose down
```

## Cách 2 — Docker CLI

```powershell
docker build -t mlops-platform/prediction-api:phase-4 .
docker run --rm -p 8000:8000 --name churn-api mlops-platform/prediction-api:phase-4
```

## Cập nhật model trong image

Model được đóng gói trực tiếp vào image khi build, nên nếu bạn train ra một model
mới thì container cũ vẫn tiếp tục chạy với model cũ cho đến khi image được build
lại.

Điều này có nghĩa:

- `artifacts/model.joblib` phải tồn tại trước khi build image.
- Sau khi train model mới, bạn cần rebuild image để đưa model mới vào container.
- Mỗi bản build nên dùng một tag riêng, ví dụ `v2`, `v3` hoặc tag theo commit,
  để dễ rollback và theo dõi phiên bản.

Ví dụ:

```powershell
python -m src.train --run-name docker-release-v2
docker build -t mlops-platform/prediction-api:v2 .
```

Nếu không rebuild image, container sẽ vẫn chạy version model cũ mặc dù bạn đã train
xong model mới ở local.

Không nên chỉ dùng tag `latest` cho môi trường production, vì nó làm khó theo dõi
version nào đang chạy. Trong CI/CD, nên dùng tag chứa Git commit SHA hoặc release
version.

## Hardening đã áp dụng

- Container chạy bằng user `app` UID/GID `10001`, không chạy root.
- Compose bật filesystem read-only và `no-new-privileges`.
- Chỉ `/tmp` là tmpfs có thể ghi.
- Image dùng runtime dependency riêng để giảm kích thước và attack surface.
- Healthcheck gọi trực tiếp `/health` bằng Python standard library.

## Xử lý lỗi thường gặp

### `COPY artifacts/model.joblib: file not found`

```powershell
python -m src.train
docker compose build
```

### Không kết nối được Docker daemon

Khởi động Docker Desktop, chờ trạng thái Engine running rồi chạy lại:

```powershell
docker info
```

### Port 8000 đã được sử dụng

Dừng Uvicorn đang chạy trên host hoặc đổi mapping trong `compose.yaml`, ví dụ
`"8001:8000"`.

## Tiêu chí hoàn thành

- `docker compose build` thành công.
- Container chạy bằng non-root user.
- Container chuyển sang trạng thái `healthy`.
- `GET /health` và `POST /predict` hoạt động qua port được publish.
- Có thể dừng/xóa và tạo lại container mà API vẫn hoạt động giống nhau.
