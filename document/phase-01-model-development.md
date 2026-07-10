# Giai đoạn 1 — Xây dựng mô hình Machine Learning

## 1. Mục tiêu

Giai đoạn này xây dựng một mô hình phân loại có thể tái lập và sẵn sàng tích hợp với MLflow, FastAPI, Docker ở các giai đoạn sau.

Bài toán được chọn: **Customer Churn Prediction** — dự đoán khách hàng có rời bỏ dịch vụ hay không.

Kết quả cần có:

- Script tải hoặc chuẩn bị dữ liệu.
- Script huấn luyện có thể chạy lại từ command line.
- Pipeline chứa cả bước tiền xử lý và mô hình.
- Các chỉ số đánh giá trên tập test: accuracy, precision, recall, F1 và ROC-AUC.
- File mô hình `artifacts/model.joblib`.
- File chỉ số `artifacts/metrics.json`.
- Notebook chỉ dùng để khám phá dữ liệu, không phải cách duy nhất để train mô hình.

## 2. Phạm vi

Trong giai đoạn 1, chưa cần MLflow, API, Docker hoặc Kubernetes. Mục tiêu là tạo một baseline đơn giản, đúng quy trình và dễ tái lập. Không tối ưu mô hình quá sâu trước khi pipeline end-to-end hoạt động.

## 3. Cấu trúc thư mục đề xuất

```text
mlops-platform/
├── artifacts/                 # Model và metrics sinh ra sau khi train
│   ├── metrics.json
│   └── model.joblib
├── data/
│   ├── raw/                   # Dữ liệu gốc, không chỉnh sửa trực tiếp
│   └── processed/             # Dữ liệu đã xử lý nếu cần lưu trung gian
├── document/
│   └── phase-01-model-development.md
├── notebooks/
│   └── 01_eda.ipynb           # Khám phá dữ liệu
├── src/
│   ├── __init__.py
│   ├── data.py                # Đọc và kiểm tra dữ liệu
│   ├── evaluate.py            # Tính metrics
│   └── train.py               # Huấn luyện và lưu model
├── tests/
│   ├── test_data.py
│   └── test_train.py
├── .gitignore
├── README.md
└── requirements.txt
```

> Không commit dữ liệu nhạy cảm hoặc dataset có dung lượng lớn. Có thể commit một file mẫu nhỏ phục vụ test và ghi rõ cách tải dataset thật.

## 4. Chuẩn bị môi trường

Yêu cầu Python 3.11 hoặc 3.12.

Trên PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Nội dung tối thiểu của `requirements.txt`:

```text
joblib
jupyter
matplotlib
numpy
pandas
pytest
scikit-learn
seaborn
```

Cài dependency:

```powershell
pip install -r requirements.txt
```

Để kết quả dễ tái lập, sau khi cài và kiểm tra thành công nên khóa phiên bản:

```powershell
pip freeze > requirements-lock.txt
```

## 5. Thu thập dữ liệu

Có thể sử dụng bộ dữ liệu **Telco Customer Churn**. Đặt file CSV gốc tại:

```text
data/raw/telco_customer_churn.csv
```

Trước khi sử dụng, cần ghi lại trong README:

- Tên và nguồn dataset.
- Ngày tải.
- Giấy phép sử dụng nếu có.
- Ý nghĩa của cột mục tiêu.
- Các hạn chế đã biết của dữ liệu.

Với Telco Customer Churn, cột mục tiêu thường là `Churn`, trong đó `Yes` là khách hàng rời bỏ và `No` là khách hàng tiếp tục sử dụng dịch vụ.

## 6. Khám phá dữ liệu (EDA)

Tạo notebook `notebooks/01_eda.ipynb` và kiểm tra tối thiểu:

1. Số dòng, số cột và kiểu dữ liệu.
2. Tỷ lệ giá trị thiếu theo từng cột.
3. Dòng trùng lặp.
4. Phân bố của biến mục tiêu `Churn`.
5. Phân bố biến số và tần suất biến phân loại.
6. Các giá trị bất thường, ví dụ cột số đang có kiểu chuỗi.
7. Nguy cơ rò rỉ dữ liệu (data leakage).

Ví dụ mã kiểm tra nhanh:

```python
import pandas as pd

df = pd.read_csv("../data/raw/telco_customer_churn.csv")

print(df.shape)
print(df.dtypes)
print(df.isna().mean().sort_values(ascending=False).head(10))
print(df.duplicated().sum())
print(df["Churn"].value_counts(normalize=True))
```

Các nhận định quan trọng phải được ghi lại bằng Markdown trong notebook, không chỉ hiển thị biểu đồ.

## 7. Làm sạch và chuẩn bị dữ liệu

Quy tắc đề xuất:

- Loại bỏ cột định danh như `customerID` khỏi feature.
- Chuyển `TotalCharges` sang kiểu số bằng `pd.to_numeric(..., errors="coerce")` nếu cột này đang là chuỗi.
- Không điền dữ liệu thiếu trên toàn bộ dataset trước khi chia train/test.
- Ánh xạ target: `Yes -> 1`, `No -> 0`.
- Dùng `train_test_split(..., stratify=y, random_state=42)` để giữ tỷ lệ hai lớp.
- Fit toàn bộ transformer chỉ trên tập train bằng `Pipeline` và `ColumnTransformer`.

Chia dữ liệu:

```python
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    stratify=y,
    random_state=42,
)
```

## 8. Xây dựng preprocessing pipeline

Với dữ liệu dạng bảng có cả số và chuỗi:

- Cột số: điền median và chuẩn hóa bằng `StandardScaler`.
- Cột phân loại: điền giá trị xuất hiện nhiều nhất và dùng `OneHotEncoder(handle_unknown="ignore")`.

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

numeric_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]
)

categorical_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features),
    ]
)
```

Việc lưu chung preprocessing và classifier trong một pipeline giúp API sau này nhận dữ liệu thô đúng schema mà không phải viết lại logic xử lý.

## 9. Huấn luyện baseline

Bắt đầu bằng `LogisticRegression`. Đây là mô hình nhanh, dễ giải thích và phù hợp làm baseline cho bài toán phân loại nhị phân.

```python
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42,
                solver="liblinear",
            ),
        ),
    ]
)

model.fit(X_train, y_train)
```

Sau khi baseline chạy ổn định, có thể so sánh thêm Random Forest hoặc Gradient Boosting. Chỉ chọn mô hình mới nếu cải thiện trên cùng một cách chia dữ liệu và cùng bộ metrics.

## 10. Đánh giá mô hình

Không chỉ dùng accuracy vì dữ liệu churn thường mất cân bằng. Tối thiểu cần báo cáo:

- **Precision:** trong số khách hàng được dự đoán churn, bao nhiêu người thực sự churn.
- **Recall:** trong số khách hàng thực sự churn, mô hình phát hiện được bao nhiêu.
- **F1-score:** cân bằng giữa precision và recall.
- **ROC-AUC:** khả năng xếp hạng mẫu dương cao hơn mẫu âm ở nhiều threshold.
- **Confusion matrix:** số lượng true/false positive/negative.

```python
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

y_pred = model.predict(X_test)
y_score = model.predict_proba(X_test)[:, 1]

metrics = {
    "accuracy": accuracy_score(y_test, y_pred),
    "precision": precision_score(y_test, y_pred, zero_division=0),
    "recall": recall_score(y_test, y_pred, zero_division=0),
    "f1": f1_score(y_test, y_pred, zero_division=0),
    "roc_auc": roc_auc_score(y_test, y_score),
}
```

Ngưỡng chấp nhận ban đầu đề xuất:

- F1-score của lớp churn >= 0.60.
- ROC-AUC >= 0.75.
- Mô hình phải tốt hơn baseline luôn dự đoán lớp phổ biến.

Đây là ngưỡng kỹ thuật để hoàn thành giai đoạn, không phải cam kết nghiệp vụ. Nếu dataset hoặc bài toán thay đổi, cần điều chỉnh và giải thích ngưỡng.

## 11. Lưu model và metrics

Lưu **toàn bộ pipeline**, không chỉ classifier:

```python
import json
from pathlib import Path

import joblib

artifact_dir = Path("artifacts")
artifact_dir.mkdir(parents=True, exist_ok=True)

joblib.dump(model, artifact_dir / "model.joblib")

with (artifact_dir / "metrics.json").open("w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=2)
```

Nên lưu thêm metadata để phục vụ truy vết:

- Thời gian train.
- Phiên bản Python và scikit-learn.
- Tên/phiên bản dataset.
- `random_state`.
- Danh sách feature đầu vào.
- Tên và tham số chính của thuật toán.

## 12. Kiểm tra model đã lưu

Sau khi lưu, luôn load lại model và dự đoán thử:

```python
import joblib

loaded_model = joblib.load("artifacts/model.joblib")
sample_predictions = loaded_model.predict(X_test.head(5))
print(sample_predictions)
```

Lưu ý: chỉ load file `joblib` từ nguồn tin cậy vì quá trình deserialize có thể thực thi mã độc.

## 13. Giao diện command line mong muốn

Script train nên chạy từ thư mục gốc bằng một lệnh duy nhất:

```powershell
python -m src.train --data-path data/raw/telco_customer_churn.csv --output-dir artifacts
```

Một lần chạy thành công cần:

1. Đọc và validate các cột bắt buộc.
2. Chia train/test cố định.
3. Fit preprocessing và classifier.
4. In metrics ra terminal.
5. Tạo `artifacts/model.joblib` và `artifacts/metrics.json`.
6. Trả exit code khác 0 kèm thông báo rõ ràng nếu dữ liệu sai schema.

## 14. Test tối thiểu

Viết test nhỏ, nhanh, không phụ thuộc dataset đầy đủ:

- Dữ liệu thiếu cột target phải báo lỗi.
- Target không hợp lệ phải báo lỗi.
- Pipeline train được trên một DataFrame mẫu nhỏ.
- Model đã lưu load lại được.
- Kết quả prediction có đúng số dòng đầu vào.
- `predict_proba` trả xác suất trong khoảng `[0, 1]`.

Chạy test:

```powershell
pytest -q
```

## 15. Những lỗi cần tránh

- Fit scaler, imputer hoặc encoder trước khi chia train/test.
- Dùng tập test để chọn feature hoặc tinh chỉnh hyperparameter nhiều lần.
- Chỉ lưu classifier và quên preprocessing.
- Chỉ có notebook, không có script train tái lập được.
- Chỉ báo cáo accuracy trên dữ liệu mất cân bằng.
- Không cố định `random_state`.
- Commit dataset nhạy cảm hoặc artifact quá lớn lên Git.
- Đặt tên file `model.pkl` nhưng không ghi rõ thư viện/phiên bản dùng để serialize.

## 16. Checklist hoàn thành giai đoạn 1

- [ ] Dataset có nguồn và mô tả rõ ràng.
- [ ] EDA ghi lại chất lượng dữ liệu và phân bố target.
- [ ] Train/test được tách có stratify và random seed cố định.
- [ ] Preprocessing và classifier nằm trong cùng một pipeline.
- [ ] Script train chạy được từ command line.
- [ ] Có accuracy, precision, recall, F1 và ROC-AUC.
- [ ] Metrics đạt ngưỡng đã thống nhất hoặc có giải thích nếu chưa đạt.
- [ ] `artifacts/model.joblib` được tạo và load lại thành công.
- [ ] `artifacts/metrics.json` được tạo.
- [ ] Test chạy thành công bằng `pytest -q`.
- [ ] README có hướng dẫn setup và train.
- [ ] Không có data leakage được biết đến.

## 17. Definition of Done

Giai đoạn 1 hoàn thành khi một thành viên mới có thể clone repository, tạo môi trường, chuẩn bị dataset, chạy duy nhất lệnh train, nhận được model cùng metrics, rồi load lại model để dự đoán mà không cần chạy notebook.

Sau đó chuyển sang **Giai đoạn 2 — MLflow** để log parameters, metrics, artifacts và đăng ký model vào Model Registry.
