# Giai đoạn 5 — Kubernetes

## 1. Mục tiêu

Triển khai ứng dụng Prediction API lên Kubernetes để mô phỏng môi trường production cơ bản. Mục tiêu không phải là xây dựng một cluster lớn hay phức tạp, mà là có một deployment, service và cách rollout/rollback đơn giản.

Kết quả cần có:

- Namespace riêng cho dự án.
- Deployment chạy API với ít nhất 1 replica.
- Service expose API nội bộ trong cluster.
- Ingress hoặc port-forward để truy cập từ máy local.
- Cách rollback bằng `kubectl rollout undo`.

## 2. Phạm vi

Trong giai đoạn này, tập trung vào các khái niệm cốt lõi:

- Pod
- Deployment
- Service
- ConfigMap / Secret
- Ingress (tuỳ chọn)
- Rollout và rollback

Không cần triển khai Helm, service mesh, HA cluster hay multi-zone.

## 3. Công cụ cần chuẩn bị

Cài đặt trước:

- Docker Desktop hoặc một Kubernetes cluster local
- `kubectl`
- `kind` hoặc `minikube` nếu chưa có cluster

Ví dụ khởi động cluster local bằng kind:

```powershell
kind create cluster --name mlops-kind
```

Kiểm tra cluster:

```powershell
kubectl cluster-info
kubectl get nodes
```

## 4. Cấu trúc thư mục đề xuất

```text
k8s/
├── namespace.yaml
├── deployment.yaml
├── service.yaml
├── ingress.yaml
└── secret.yaml
```

## 5. Chuẩn bị image Docker

Trước khi deploy, image phải có sẵn trong registry mà cluster có thể pull được. Nếu dùng cluster local, có thể build image rồi load vào cluster:

```powershell
docker build -t mlops-platform/prediction-api:phase-4 .
kind load docker-image mlops-platform/prediction-api:phase-4 --name mlops-kind
```

Nếu dùng Docker Hub, push image trước:

```powershell
docker login
docker tag mlops-platform/prediction-api:phase-4 <your-username>/prediction-api:phase-4
docker push <your-username>/prediction-api:phase-4
```

## 6. Manifest Kubernetes cơ bản

### Namespace

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: mlops
```

### Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: prediction-api
  namespace: mlops
spec:
  replicas: 1
  selector:
    matchLabels:
      app: prediction-api
  template:
    metadata:
      labels:
        app: prediction-api
    spec:
      containers:
        - name: prediction-api
          image: mlops-platform/prediction-api:phase-4
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 8000
          env:
            - name: MODEL_PATH
              value: /app/artifacts/model.joblib
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 10
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 20
            periodSeconds: 20
```

### Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: prediction-api-service
  namespace: mlops
spec:
  selector:
    app: prediction-api
  ports:
    - port: 80
      targetPort: 8000
  type: ClusterIP
```

### Ingress (tuỳ chọn)

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: prediction-api-ingress
  namespace: mlops
spec:
  rules:
    - host: mlops.local
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: prediction-api-service
                port:
                  number: 80
```

## 7. Deploy lên cluster

```powershell
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

Kiểm tra trạng thái:

```powershell
kubectl get pods -n mlops
kubectl get svc -n mlops
kubectl get ingress -n mlops
```

## 8. Truy cập ứng dụng

Nếu dùng `kind` hoặc `minikube`, có thể dùng port-forward:

```powershell
kubectl port-forward svc/prediction-api-service 8000:80 -n mlops
```

Sau đó truy cập:

- Health: http://127.0.0.1:8000/health
- Docs: http://127.0.0.1:8000/docs

## 9. Rollout và rollback

Xem lịch sử rollout:

```powershell
kubectl rollout history deployment/prediction-api -n mlops
```

Rollback về bản trước:

```powershell
kubectl rollout undo deployment/prediction-api -n mlops
```

Theo dõi rollout:

```powershell
kubectl rollout status deployment/prediction-api -n mlops
```

## 10. Những lỗi thường gặp

### Pod không chạy

```powershell
kubectl describe pod <pod-name> -n mlops
kubectl logs <pod-name> -n mlops
```

### ImagePullBackOff

- Kiểm tra tên image và tag.
- Đảm bảo image đã tồn tại trong registry.
- Nếu dùng cluster local, load image vào cluster bằng `kind load docker-image`.

### Port không truy cập được

- Kiểm tra Service và Endpoint.
- Dùng `kubectl get endpoints -n mlops` để xem pod đã được Service route chưa.

## 11. Tiêu chí hoàn thành

- Deployment chạy thành công trên cluster.
- Service expose được API bên trong cluster.
- Có thể truy cập API bằng port-forward hoặc Ingress.
- Có thể rollback bằng lệnh Kubernetes chuẩn.
- Có thể thay đổi image version và rollout bằng một lệnh.

## 12. Definition of Done

Giai đoạn 5 hoàn thành khi một người mới có thể clone repository, chuẩn bị manifest, deploy app lên cluster local, kiểm tra health endpoint và rollback nếu cần mà không phải sửa code ứng dụng.
