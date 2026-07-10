# Giai đoạn 3 — Xây dựng Prediction API

## Mục tiêu

Cung cấp HTTP API để kiểm tra trạng thái dịch vụ và dự đoán khả năng khách hàng
rời dịch vụ từ model artifact của Giai đoạn 1/2.

## Chạy API

Train model trước nếu chưa có `artifacts/model.joblib`:

```powershell
python -m src.train
```

Khởi động API:

```powershell
uvicorn src.api:app --host 127.0.0.1 --port 8000 --reload
```

Swagger UI: `http://127.0.0.1:8000/docs`.

Có thể chọn artifact khác bằng biến môi trường:

```powershell
$env:MODEL_PATH = "artifacts/model.joblib"
uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Chỉ load file Joblib do chính pipeline tin cậy tạo ra. Joblib/Pickle có thể thực
thi mã trong quá trình deserialize và không an toàn với artifact không rõ nguồn.

## Endpoints

### `GET /health`

```json
{
  "status": "ok",
  "model_loaded": true
}
```

Ứng dụng load model một lần trong FastAPI lifespan. Nếu model bị thiếu hoặc sai
định dạng, process dừng ngay lúc startup thay vì nhận request trong trạng thái
không sẵn sàng.

### `POST /predict`

Ví dụ PowerShell:

```powershell
$body = @{
  gender = "Female"
  SeniorCitizen = 0
  Partner = "Yes"
  Dependents = "No"
  tenure = 12
  PhoneService = "Yes"
  MultipleLines = "No"
  InternetService = "Fiber optic"
  OnlineSecurity = "No"
  OnlineBackup = "Yes"
  DeviceProtection = "No"
  TechSupport = "No"
  StreamingTV = "Yes"
  StreamingMovies = "No"
  Contract = "Month-to-month"
  PaperlessBilling = "Yes"
  PaymentMethod = "Electronic check"
  MonthlyCharges = 79.85
  TotalCharges = 958.20
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/predict `
  -ContentType "application/json" `
  -Body $body
```

Response:

```json
{
  "prediction": "Yes",
  "churn_probability": 0.73
}
```

Giá trị probability ở trên chỉ minh họa; kết quả thật phụ thuộc model artifact.
Request thiếu field, có field lạ, category không hợp lệ hoặc numeric âm trả về
HTTP `422` với chi tiết validation.

## Kiểm thử

```powershell
pytest -q
```

Test API tạo model tạm, kiểm tra health, prediction, validation và hành vi khi
artifact bị thiếu; không phụ thuộc model production trong `artifacts/`.

## Tiêu chí hoàn thành

- Model được load đúng một lần lúc startup.
- `GET /health` xác nhận model sẵn sàng.
- `POST /predict` validate đủ 19 feature.
- Response trả nhãn churn và xác suất lớp positive.
- Input không hợp lệ trả HTTP `422`.
- Test tự động vượt qua.
