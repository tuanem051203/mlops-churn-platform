# Giai đoạn 8 — Logging

## 1. Mục tiêu

Thu thập và truy vấn log của ứng dụng và container để hỗ trợ debug, gỡ lỗi sự cố và theo dõi hoạt động của hệ thống.

Các vấn đề logging giúp giải quyết:

- Ứng dụng crash ở đâu
- Request bị lỗi vì input nào
- Lỗi model load hoặc inference xảy ra lúc nào
- Container restart do lỗi gì

## 2. Công cụ đề xuất

- Loki: lưu trữ log
- Grafana: truy vấn và hiển thị log
- Promtail hoặc Grafana Alloy: thu thập log từ container và file log

## 3. Nguyên tắc logging tốt

Log nên có các thông tin sau:

- Timestamp
- Log level: DEBUG, INFO, WARNING, ERROR
- Module hoặc service name
- Request ID nếu có
- Message ngắn và rõ ràng
- Context quan trọng như input summary, model path, response status

Ví dụ log tốt:

```text
INFO api.request received request_id=abc123 path=/predict status=200 latency_ms=42
ERROR api.model failed to load model path=/app/artifacts/model.joblib error=FileNotFoundError
```

## 4. Cách cấu hình logging trong ứng dụng

Python nên dùng module `logging` chuẩn và cấu hình formatter rõ ràng:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
```

Đối với ứng dụng API, nên log:

- startup event
- model loaded successfully
- prediction request received
- validation errors
- exception in prediction endpoint

## 5. Cấu trúc triển khai đề xuất

```text
logging stack/
├── loki/
├── promtail/
└── grafana/
```

Nếu dùng Docker Compose, có thể cấu hình thêm service `loki`, `promtail` và `grafana`.

## 6. Cách lấy log từ container

Docker cung cấp sẵn công cụ xem log:

```powershell
docker compose logs -f prediction-api
```

Đây là cách nhanh nhất khi mới bắt đầu, nhưng để có hệ thống log tập trung thì nên gửi log sang Loki/Grafana.

## 7. Cách làm với Loki + Grafana

### Bước 1 — Chạy Loki

Loki là hệ thống lưu trữ log.

### Bước 2 — Thu thập log

Promtail hoặc Grafana Alloy sẽ đọc log từ container hoặc file và gửi tới Loki.

### Bước 3 — Truy vấn trong Grafana

Sau khi cấu hình xong, mở Grafana Explore và query theo label:

```text
{job="prediction-api"}
```

Có thể lọc theo:

- `level=error`
- `container_name=prediction-api`
- `service=api`

## 8. Logging trong môi trường Kubernetes

Trong Kubernetes, log thường được thu thập từ stdout/stderr của container. Điều này có nghĩa là nếu ứng dụng log ra stdout, hệ thống thu thập log sẽ dễ dàng lấy được.

Khuyến nghị:

- Không log quá nhiều dữ liệu nhạy cảm.
- Không log toàn bộ payload đầu vào nếu chứa PII.
- Nếu cần, hash hoặc redact dữ liệu nhạy cảm trước khi ghi log.

## 9. Ví dụ cấu hình log cơ bản

```python
logger = logging.getLogger("prediction-api")
logger.info("Application started")
```

Khi có lỗi:

```python
try:
    model = load_model(model_path)
except Exception as exc:
    logger.exception("Failed to load model: %s", exc)
    raise
```

## 10. Kiểm tra logging hoạt động

Sau khi cấu hình, nên kiểm tra:

- log xuất hiện trong console
- log được gửi tới Loki/Grafana
- có thể filter theo thời gian và mức log
- lỗi được truy vết được đúng container hoặc pod

## 11. Tiêu chí hoàn thành

- Có hệ thống thu thập log tập trung.
- Có thể xem log ứng dụng từ Grafana.
- Có thể tìm log theo thời gian và mức độ lỗi.
- Log đủ chi tiết để debug nhưng không quá lộn xộn.

## 12. Definition of Done

Giai đoạn 8 hoàn thành khi đội phát triển có thể truy vấn log của ứng dụng một cách tập trung, nhanh chóng và có thể xác định nguyên nhân lỗi mà không cần ssh vào container từng lần.
