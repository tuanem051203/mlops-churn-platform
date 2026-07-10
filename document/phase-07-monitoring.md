# Giai đoạn 7 — Monitoring

## 1. Mục tiêu

Theo dõi trạng thái hệ thống và hiệu năng API sau khi deploy. Mục tiêu là biết được ứng dụng có đang chạy ổn định, có bao nhiêu request, phản hồi nhanh như thế nào, và có lỗi nào xảy ra hay không.

Các metric quan trọng cần giám sát:

- API latency
- Request count
- CPU và memory
- Error rate
- Số lượng request thành công/thất bại

## 2. Công cụ đề xuất

- Prometheus: thu thập metric từ ứng dụng và hệ thống
- Grafana: hiển thị dashboard và cảnh báo
- FastAPI: expose endpoint `/metrics` để Prometheus scrape

## 3. Thành phần cần có

- Metric exporter trong ứng dụng
- Prometheus server
- Grafana dashboard
- Alert rules (nếu cần mở rộng)

## 4. Cách tích hợp metrics vào ứng dụng

Trong thực tế, ứng dụng nên expose một endpoint metrics để Prometheus scrape. Nếu dùng Python, có thể dùng thư viện `prometheus_client`.

Ví dụ ý tưởng:

```python
from prometheus_client import Counter, Histogram, generate_latest

REQUEST_COUNT = Counter("api_requests_total", "Total API requests")
REQUEST_LATENCY = Histogram("api_request_duration_seconds", "Request latency")
```

Sau đó expose endpoint:

```python
@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type="text/plain; version=0.0.4")
```

## 5. Cấu hình Prometheus

File cấu hình mẫu:

```yaml
scrape_configs:
  - job_name: 'prediction-api'
    metrics_path: /metrics
    static_configs:
      - targets: ['prediction-api:8000']
```

Nếu chạy bằng Docker Compose, service Prometheus có thể truy cập container `prediction-api` qua mạng do Compose tự tạo.

## 6. Cấu hình Grafana

Grafana dùng để tạo dashboard cho các metric sau:

- Request rate theo giây
- P50/P95 latency
- Số lượng lỗi HTTP 4xx/5xx
- CPU và memory usage
- Số lượng request mỗi endpoint

Dashboard cơ bản nên có tối thiểu 4 panel:

1. Request rate
2. Latency
3. Error rate
4. Resource usage

## 7. Cách chạy local

Nếu dùng Docker Compose, có thể thêm các service:

- `prometheus`
- `grafana`

Ví dụ lệnh chạy:

```powershell
docker compose up -d prometheus grafana
```

Sau đó mở:

- Prometheus: http://127.0.0.1:9090
- Grafana: http://127.0.0.1:3000

## 8. Thực hành monitoring với dự án này

Đối với project hiện tại, nên làm theo thứ tự:

1. Thêm endpoint `/metrics` vào FastAPI.
2. Cấu hình Prometheus scrape đúng port và path.
3. Tạo dashboard Grafana đầu tiên.
4. Chạy load test nhẹ để quan sát metric.

## 9. Kiểm tra hiệu quả

Sau khi cấu hình xong, nên kiểm tra:

- Prometheus có scrape được metric không.
- Grafana có thể query dữ liệu từ Prometheus không.
- Dashboard hiển thị đúng số liệu khi gửi request tới API.

## 10. Những metric nên ưu tiên trước

- `http_requests_total`
- `http_request_duration_seconds`
- `http_requests_errors_total`
- `process_cpu_seconds_total`
- `process_resident_memory_bytes`

## 11. Tiêu chí hoàn thành

- Có một dashboard hiển thị trạng thái hệ thống.
- Biết được API đang nhận request bao nhiêu.
- Biết được latency trung bình và p95.
- Dễ dàng phát hiện lỗi tăng đột biến.

## 12. Definition of Done

Giai đoạn 7 hoàn thành khi người vận hành có thể mở Grafana, nhìn được các metric quan trọng của API và nhận diện được sự bất thường của hệ thống mà không cần vào log từng container.
