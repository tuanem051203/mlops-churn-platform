# Giai đoạn 6 — CI/CD

## 1. Mục tiêu

Tự động hóa quy trình kiểm tra và triển khai ứng dụng bằng GitHub Actions. Mục tiêu là mỗi khi có thay đổi code, hệ thống tự chạy lint, unit test, build image Docker và có thể deploy lên registry hoặc Kubernetes.

Kết quả cần có:

- Workflow tự động chạy khi push hoặc mở pull request.
- Test chạy thành công trước khi merge.
- Docker image được build và push lên registry.
- Có thể deploy lên Kubernetes từ GitHub Actions.

## 2. Phạm vi

Trong giai đoạn này, tập trung vào các bước chính:

- Checkout source code
- Cài đặt dependency
- Chạy pytest
- Build image Docker
- Đăng nhập Docker Hub
- Push image lên registry
- Deploy lên cluster Kubernetes

Không cần triển khai full GitOps hay Argo CD. GitHub Actions đơn giản là đủ.

## 3. Cấu trúc workflow đề xuất

```text
.github/
└── workflows/
    └── ci-cd.yml
```

## 4. Secrets cần thiết

Trong Settings > Secrets and variables > Actions, cần cấu hình:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`
- `KUBE_CONFIG` (nếu deploy trực tiếp lên Kubernetes)

Không nên hardcode username/password hoặc token trong file workflow.

## 5. Workflow mẫu

```yaml
name: CI/CD

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Run tests
        run: pytest -q

  build-and-push:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4

      - name: Log in to Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          token: ${{ secrets.DOCKERHUB_TOKEN }}

      - name: Build and push image
        uses: docker/build-push-action@v6
        with:
          context: .
          file: ./Dockerfile
          push: true
          tags: |
            ${{ secrets.DOCKERHUB_USERNAME }}/prediction-api:latest
            ${{ secrets.DOCKERHUB_USERNAME }}/prediction-api:${{ github.sha }}

  deploy:
    needs: build-and-push
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up kubeconfig
        run: |
          mkdir -p ~/.kube
          echo "${{ secrets.KUBE_CONFIG }}" > ~/.kube/config

      - name: Deploy to Kubernetes
        run: |
          kubectl apply -f k8s/namespace.yaml
          kubectl apply -f k8s/deployment.yaml
          kubectl apply -f k8s/service.yaml
```

## 6. Các bước trong pipeline

### 6.1 Lint và test

- Chạy `pytest -q`.
- Nếu test fail, workflow dừng lại.
- Đây là lớp bảo vệ đầu tiên để tránh deploy code lỗi.

### 6.2 Build image

- Build docker image từ `Dockerfile`.
- Tag theo `latest` và commit SHA.
- Tag theo version sẽ giúp rollback dễ hơn.

### 6.3 Push registry

- Push image lên Docker Hub hoặc container registry khác.
- Tránh dùng `latest` cho mọi release vì khó theo dõi version đang chạy.

### 6.4 Deploy

- Cập nhật deployment manifest hoặc image tag.
- Chạy `kubectl apply` hoặc `kubectl rollout restart`.

## 7. Khuyến nghị tốt cho production

- Chạy workflow trên branch `main` hoặc `release/*`.
- Dùng environment riêng cho staging và production.
- Không deploy ngay khi pull request mở; chỉ deploy sau khi merge.
- Giữ test suite đủ nhanh để không làm pipeline chậm.
- Tách workflow build và deploy thành các job riêng để dễ debug.

## 8. Cách kiểm tra workflow

Sau khi push code lên GitHub:

1. Vào tab Actions.
2. Chọn workflow vừa chạy.
3. Xem log từng job.
4. Nếu fail, sửa code và push lại.

## 9. Xử lý lỗi thường gặp

### Docker login fail

- Kiểm tra `DOCKERHUB_USERNAME` và `DOCKERHUB_TOKEN`.
- Đảm bảo token có quyền push image.

### `kubectl` fail

- Kiểm tra nội dung `KUBE_CONFIG`.
- Đảm bảo cluster đang chạy và có quyền truy cập.

### Test fail

- Chạy lại test local trước khi push.
- Nếu lỗi liên quan tới environment, kiểm tra `requirements.txt` và phiên bản Python.

## 10. Tiêu chí hoàn thành

- Workflow chạy được trên GitHub.
- Unit test chạy tự động.
- Image Docker được build và push thành công.
- Deploy lên Kubernetes được thực hiện tự động.
- Có thể quay lại version cũ bằng image tag hoặc rollout undo.

## 11. Definition of Done

Giai đoạn 6 hoàn thành khi mọi thay đổi code qua GitHub đều được kiểm tra tự động, build image và deploy mà không cần thao tác thủ công từ máy local.
