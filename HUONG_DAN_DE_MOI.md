# Hướng dẫn: có ĐỀ MỚI + DATA MỚI thì sửa code ở đâu, sửa thế nào

File này trả lời đúng một câu hỏi: **gặp đề khác, dữ liệu khác thì mở file nào, sửa dòng nào**. Đọc mục 1 để biết mình thuộc trường hợp nào, rồi nhảy tới mục tương ứng.

---

## 1. Đề hỏi gì → sửa file nào

| Đề yêu cầu | Trường hợp | File cần sửa | Đọc mục |
|---|---|---|---|
| Có **sơ đồ bảng**, "viết câu lệnh SQL tạo bảng / truy vấn" | SQL | `sql/1_create_database.sql`, `sql/2_insert_sample_data.sql`, `sql/3_queries.sql`, 1 dòng trong `db_3_sql_exam.py` | [3](#3-đề-sql-sơ-đồ-bảng--câu-truy-vấn) |
| EDA dạng "Question 1 → 5" giống đề Iris: load, missing, hàm map nhãn, `value_counts`, bin phân vị, heatmap, `groupby`, biểu đồ theo `hue` (dữ liệu có **cột nhãn phân loại**) | EDA theo câu | `eda_template.py`: **chỉ khối CẤU HÌNH** ở đầu file | [4](#4-đề-eda-dạng-question-1--5-như-đề-iris) |
| Đề Python tổng quát: thống kê, tạo cột, chuyển kiểu, histogram, bar/pie, heatmap, tiền xử lý, **Logistic / Linear Regression** | Python tổng quát | `config.py` (+ thêm code vào đúng khối trong `01_…` → `10_…`) | [5](#5-đề-python-tổng-quát-01--10--configpy) |
| Cho **nhiều file CSV**, yêu cầu JOIN / GROUP BY **bằng pandas** (không phải SQL) | CSDL bằng pandas | `db_2_queries_join_groupby.py` | [6](#6-đề-csdl-làm-bằng-pandas-nhiều-file-csv) |

Một đề thường có cả SQL và Python, nên sẽ làm 2 trường hợp. Ví dụ đề mẫu Practice 01 = mục 3 + mục 4.

---

## 2. Việc làm đầu tiên với mọi đề (5 phút)

1. Chép file dữ liệu của đề vào thư mục `data/` (ví dụ `data/khach_hang.csv`).
2. Xem nhanh dữ liệu để biết **tên cột chính xác, cột nào là nhãn, cột nào là ID**:

```bash
python -c "import pandas as pd; df = pd.read_csv('data/khach_hang.csv'); print(df.shape); print(df.head()); print(df.dtypes); print(df.isnull().sum())"
```

3. Ghi ra giấy 4 thứ, vì đó là những gì sẽ phải điền vào code:
   - **cột nhãn** (target): cột đề bảo dự báo / phân loại, ví dụ `Default`, `Species`, `Churn`
   - **cột ID / tên**: phải bỏ khi phân tích, ví dụ `CustomerID`, `Id`
   - **cột số** và **cột chữ**
   - các **cột đề nhắc tên** trong câu hỏi, ví dụ "bin Petal Length", "boxplot Sepal Width"

> Tên cột phải gõ **đúng từng ký tự** (hoa/thường, khoảng trắng). Sai tên là lỗi `KeyError` phổ biến nhất.

---

## 3. Đề SQL (sơ đồ bảng + câu truy vấn)

Ba file trong `sql/` là bài làm thật (viết bằng SQL Server / T-SQL). `db_3_sql_exam.py` chỉ là **công cụ chạy thử** các file đó trên máy mà không cần cài SQL Server.

### Bước 1. Sửa `sql/1_create_database.sql`: tạo bảng theo sơ đồ

Sửa 3 chỗ:

**a) Tên database** (khối đầu file, giữ nguyên 2 dòng `[SQLSERVER-ONLY-...]`):

```sql
-- [SQLSERVER-ONLY-BEGIN]
IF DB_ID(N'BankDB') IS NULL        -- đổi SalesDB thành tên đề cho
    CREATE DATABASE BankDB;
GO
USE BankDB;
GO
-- [SQLSERVER-ONLY-END]
```

**b) Danh sách `DROP TABLE IF EXISTS`**: ghi các bảng của đề, **bảng con trước, bảng cha sau**.

**c) Các `CREATE TABLE`**: viết **bảng cha trước** (bảng không có khóa ngoại), bảng con sau. Mẫu một bảng:

```sql
CREATE TABLE Accounts (
    AccountID   INT            NOT NULL,
    CustomerID  INT            NOT NULL,
    OpenDate    DATE           NOT NULL,
    Balance     DECIMAL(18, 2) NOT NULL DEFAULT 0,
    Status      NVARCHAR(10)   NOT NULL DEFAULT 'Active',
    CONSTRAINT PK_Accounts PRIMARY KEY (AccountID),
    CONSTRAINT FK_Accounts_Customers FOREIGN KEY (CustomerID) REFERENCES Customers (CustomerID),
    CONSTRAINT CK_Accounts_Balance CHECK (Balance >= 0)
);
```

Cách đọc sơ đồ:

| Trong sơ đồ | Viết thành |
|---|---|
| Cột có hình **chìa khóa** | `CONSTRAINT PK_Bang PRIMARY KEY (Cot)` |
| Đường nối, đầu **1** (chìa vàng) ở bảng A, đầu **∞** ở bảng B | Bảng B có `FOREIGN KEY (CotCuaA) REFERENCES A (CotCuaA)` |
| Cột tên `...ID` trùng tên khóa chính của bảng khác | Gần như chắc chắn là khóa ngoại |

Chọn kiểu dữ liệu:

| Loại cột | Kiểu |
|---|---|
| ID, số lượng, số tháng | `INT` |
| Tên, mô tả, trạng thái | `NVARCHAR(50)` / `NVARCHAR(100)` |
| Tiền (VND rất lớn) | `DECIMAL(18, 2)` (không dùng `INT`: tổng có thể vượt 2,1 tỉ) |
| Đơn giá, tỉ lệ, lãi suất, discount | `DECIMAL(10, 2)` / `DECIMAL(5, 2)` |
| Ngày | `DATE` (có giờ: `DATETIME`) |

### Bước 2. Dữ liệu: `sql/2_insert_sample_data.sql` hoặc CSV

- **Đề cho file INSERT**: **xóa hết** nội dung cũ trong `sql/2_insert_sample_data.sql`, dán các lệnh INSERT của đề vào.
- **Đề KHÔNG cho dữ liệu**: xóa hết nội dung file đó (để trống), rồi tự viết vài dòng INSERT để thử. Mỗi bảng 3-5 dòng là đủ, nhớ tạo cả trường hợp "bẫy": khách chưa có đơn, sản phẩm chưa bán…
- **Đề cho dữ liệu dạng CSV** (mỗi bảng 1 file): để trống file 2, chép CSV vào `data/`, rồi khai báo trong `db_3_sql_exam.py`:

```python
CSV_TABLES = {"Customers": "data/customers.csv", "Orders": "data/orders.csv"}   # bảng cha trước
```

### Bước 3. Viết `sql/3_queries.sql`: các câu truy vấn

Xóa 10 câu cũ, viết câu của đề. **Quy tắc bắt buộc** để công cụ chạy thử đọc được:

- mỗi câu bắt đầu bằng **một dòng tiêu đề** `-- Q1. ...`, `-- Q2. ...`
- mỗi câu **kết thúc bằng dấu `;`**
- ghi chú thì để sau `--` hoặc trong `/* ... */`

```sql
-- Q1. Accounts opened in 2025
SELECT AccountID, CustomerID, OpenDate
FROM Accounts
WHERE YEAR(OpenDate) = 2025
ORDER BY OpenDate DESC;

-- Q2. Number of accounts per customer, kể cả 0
SELECT c.FullName, COUNT(a.AccountID) AS Total_Accounts
FROM Customers AS c
LEFT JOIN Accounts AS a ON a.CustomerID = c.CustomerID
GROUP BY c.CustomerID, c.FullName
ORDER BY Total_Accounts DESC;
```

**Bảng tra: câu chữ trong đề → mẫu SQL**

| Đề viết | Dùng |
|---|---|
| "in the year 2023" | `WHERE YEAR(d) = 2023` |
| "between 1/3 and 31/5" | `WHERE d >= '2025-03-01' AND d < '2025-06-01'` |
| "sort … newest first / descending" | `ORDER BY d DESC` |
| "Display: A, B, and C" | `SELECT` **đúng thứ tự và đúng tên**; cột tính toán đặt tên bằng `AS Ten_Cot` |
| "for each X / by X" | `GROUP BY X` (mọi cột không nằm trong `SUM/COUNT/AVG` ở SELECT phải có trong GROUP BY) |
| "include X with no Y (show 0)" | `FROM X LEFT JOIN Y ... COUNT(Y.ID)` (**không** `COUNT(*)`) |
| "top 5" | `SELECT TOP 5 ... ORDER BY ... DESC` (MySQL: `LIMIT 5` ở cuối) |
| "at least one / more than N" (sau khi gộp) | `HAVING COUNT(...) >= 1` / `HAVING SUM(...) > N` |
| "greater than 10%" (discount lưu 0.1) | `WHERE Discount > 0.10` |
| "at least 50,000,000" | `>=` (không phải `>`) |
| "located in A, B or C" | `WHERE Country IN ('A', 'B', 'C')` |
| "never ordered / do not appear in" | `WHERE NOT EXISTS (SELECT 1 FROM Y WHERE Y.ID = X.ID)` |
| "number of orders" khi đã JOIN bảng chi tiết | `COUNT(DISTINCT o.OrderID)` |
| "average order value" | `SUM(doanh thu) * 1.0 / COUNT(DISTINCT OrderID)` (không dùng `AVG` trên dòng chi tiết) |
| "round to 2 decimals" | `CAST(ROUND(x, 2) AS DECIMAL(12, 2))` |
| "each month" | `GROUP BY YEAR(d), MONTH(d)` |
| "deposit minus withdrawal" trong 1 câu | `SUM(CASE WHEN Type = 'Deposit' THEN Amount ELSE 0 END)` |
| "running total / cumulative" | `SUM(x) OVER (ORDER BY d, ID)` |
| "rank / top N in each group" | `ROW_NUMBER() OVER (PARTITION BY nhom ORDER BY x DESC)` trong subquery, rồi `WHERE rn <= N` |
| "exact age on date D" | `YEAR(D) - YEAR(dob) - CASE WHEN MONTH(dob) > m OR (MONTH(dob) = m AND DAY(dob) > dd) THEN 1 ELSE 0 END` |
| "for a specific ID (e.g. 10248)" | `WHERE o.OrderID = 10248` |

### Bước 4. Chạy thử

Mở `db_3_sql_exam.py`, sửa **một dòng**:

```python
DE_MAU = False      # True chỉ dùng cho đề mẫu Sales DB (có phần tự chấm riêng)
```

Rồi chạy:

```bash
python db_3_sql_exam.py
```

- In ra số dòng và khóa ngoại của từng bảng (kiểm tra câu tạo bảng), sau đó kết quả từng câu `Q1`, `Q2`…
- Câu nào sai sẽ in `LỖI:` kèm câu lệnh, rồi **vẫn chạy tiếp** các câu khác. Cuối cùng in danh sách câu bị lỗi.

**Tự kiểm tra kết quả**: tên cột có đúng "Display" không, thứ tự sắp xếp, có đủ trường hợp 0 / ranh giới (`>=`), số dòng hợp lý không.

### Lưu ý: chạy thử là SQLite, không phải SQL Server

Công cụ tự xử lý: `GO`, `CREATE DATABASE`, `USE`, `DECLARE`, `SELECT TOP n`, `YEAR()`, `MONTH()`, `DAY()`, `ISNULL()`, `LEN()`, `GETDATE()`, `[Ten cot]`. Window function (`OVER`), `CASE`, `COALESCE`, `CAST`, `ROUND`, CTE (`WITH`) chạy bình thường.

**Không chạy được khi thử** (nhưng đúng trên SQL Server): `DATEDIFF`, `DATEADD`, `FORMAT`, `CONVERT`, `TOP n WITH TIES`, `@bien`. Nếu gặp:

- viết cách tương đương để thử (ví dụ tuổi dùng công thức `YEAR - YEAR - CASE` ở bảng trên), **hoặc**
- để bản SQL Server trong bài làm, chép ra file khác để thử.

Lỗi hay gặp khi chạy thử:

| Thông báo | Nguyên nhân |
|---|---|
| `no such table: X` | Sai tên bảng, hoặc tạo bảng con trước bảng cha |
| `no such column: X` | Sai tên cột, quên alias (`c.`), hoặc dùng hàm SQLite không có (`DATEDIFF`) |
| `FOREIGN KEY constraint failed` | INSERT bảng con trước bảng cha, hoặc ID tham chiếu không tồn tại |
| `UNIQUE constraint failed` | Trùng khóa chính trong dữ liệu INSERT |
| `Có N câu lệnh nhưng M dòng tiêu đề` | Thiếu dòng `-- Qn. ...` hoặc thiếu / thừa dấu `;` |

---

## 4. Đề EDA dạng "Question 1 → 5" (như đề Iris)

Dùng `eda_template.py`. File này làm đủ các câu của đề Iris (load + tail + tên lớp, min/max, missing, hàm map nhãn + `apply`, `value_counts`, bin phân vị + bar chart, mean/median/mode, heatmap + eta / Cramér's V, `groupby`, count/pie, KDE, strip/box/violin với `hue`). **Mọi câu GIẢI THÍCH tự sinh từ số liệu**, nên đổi dữ liệu thì **chỉ sửa khối CẤU HÌNH ở đầu file**:

```python
# %% CẤU HÌNH - ĐỀ MỚI CHỈ SỬA KHỐI NÀY
SOURCE = "sklearn"                 # "sklearn" hoặc "csv"
SKLEARN_DATASET = "load_iris"      # load_iris / load_wine / load_breast_cancer
CSV_PATH = "data/Iris.csv"         # dùng khi SOURCE = "csv"
CSV_SEP = None                     # None = tự đoán; hoặc ";"
TARGET = "Species"                 # cột nhãn trong CSV
DROP_COLS = ["Id"]                 # cột ID / không dùng
CLASS_NAMES = {0: "Setosa", 1: "Versicolor", 2: "Virginica"}   # None = tự lấy
LABEL_COL = "Species_Name"         # tên cột nhãn chữ mà đề yêu cầu tạo
BIN_COL = "petal_length"           # cột đề bảo chia bin (None = tự chọn)
BIN_LABELS = ["Low", "Medium", "High", "Very High"]
HUE_COL = "sepal_width"            # cột đề bảo vẽ theo hue (None = tự chọn)
UNIT = "cm"
```

Cách điền từng dòng:

| Dòng | Điền gì |
|---|---|
| `SOURCE` | Đề ghi `load_xxx()` thì `"sklearn"`, đề cho file thì `"csv"` |
| `SKLEARN_DATASET` | Đúng tên hàm đề ghi, ví dụ `"load_wine"` |
| `CSV_PATH`, `TARGET`, `DROP_COLS` | Đường dẫn file, cột nhãn, cột ID (lấy từ mục 2) |
| `CLASS_NAMES` | Đề ghi "0 → 'Setosa', 1 → …" thì chép y nguyên thành dict; không ghi thì `None` |
| `LABEL_COL` | Tên cột mới đề yêu cầu (ví dụ "create a column named Species_Name") |
| `BIN_COL`, `BIN_LABELS` | Cột và nhãn đề bảo chia bin |
| `HUE_COL` | Cột đề bảo vẽ stripplot/boxplot/violinplot theo lớp |

**Tên cột được chuẩn hóa tự động** thành chữ thường, nối bằng `_`, bỏ đơn vị: `sepal length (cm)` → `sepal_length`, `PetalLengthCm` → `petal_length`, `MonthlyIncome` → `monthly_income`. `BIN_COL` và `HUE_COL` phải ghi **theo tên đã chuẩn hóa**. Không chắc thì chạy khối Q1a xem bảng `tail()` in ra tên gì.

Ví dụ đề mới "EDA trên bộ Wine (`load_wine`), bin cột alcohol, boxplot cột ash theo lớp":

```python
SOURCE = "sklearn"
SKLEARN_DATASET = "load_wine"
CLASS_NAMES = None                  # tự lấy class_0, class_1, class_2
LABEL_COL = "Wine_Class"
BIN_COL = "alcohol"
HUE_COL = "ash"
UNIT = ""
```

Ví dụ đề cho CSV có cột nhãn 0/1, ID và dữ liệu bẩn:

```python
SOURCE = "csv"
CSV_PATH = "data/khach_hang.csv"
TARGET = "Default"
DROP_COLS = ["CustomerID"]
CLASS_NAMES = {0: "Non-default", 1: "Default"}
LABEL_COL = "Default_Label"
BIN_COL = "monthly_income"
HUE_COL = "credit_score"
UNIT = ""
```

Với CSV bẩn, khối Q2a tự làm 3 việc:
- xóa dòng trùng
- gộp các cách viết khác nhau của cột chữ (`male`, ` MALE ` → `Male`)
- điền missing: cột số bằng median theo lớp, cột chữ bằng mode

**Nếu đề chỉ định cách làm khác** thì sửa đúng khối đó:

| Đề yêu cầu khác | Sửa ở |
|---|---|
| Điền missing theo cách đề chỉ định (mean, median theo cột khác…) | Khối `# %% Question 2a`, 2 vòng `for` trong nhánh `if n_missing:` |
| Hàm đổi nhãn khác (ví dụ 0 → 1, 1 → 2) | Khối `# %% Question 2b`, hàm `map_label` / `to_one_based` |
| Chia bin bằng mốc cố định thay vì phân vị | Khối `# %% Question 3b`: thay `pd.qcut(...)` bằng `pd.cut(df[BIN], bins=[0, 2, 5, 10], labels=BIN_LABELS)` |
| Groupby theo cột khác (không phải nhãn) | Khối `# %% Question 4b`: đổi `df.groupby(LABEL_COL)` |
| Thêm biểu đồ khác (scatter, pairplot) | Thêm khối `# %%` mới ở cuối, theo mẫu `fig, ax = plt.subplots()` … `save(fig, "ten")` |

Chạy:

```bash
python eda_template.py
```

Ảnh lưu ở `outputs/eda_*.png`. Đã thử với: Iris (sklearn và CSV), Wine, Breast Cancer (30 cột), và một file CSV có dòng trùng, missing, cột chữ lộn xộn.

> `iris_eda.py` là bài giải **riêng cho đề Iris**, phần giải thích viết tay rất chi tiết. Đề Iris thì dùng file đó. Đề khác thì dùng `eda_template.py`, đừng sửa `iris_eda.py` vì có rất nhiều dòng ghi cứng tên loài hoa.

---

## 5. Đề Python tổng quát (01 → 10 + `config.py`)

Các file `01_…` → `10_…` đọc cấu hình từ `config.py` và tự nhận cột số / cột chữ. **Bước 1 luôn là sửa `config.py`**:

```python
DATA_PATH = "data/khach_hang.csv"      # file dữ liệu (csv / xlsx / json)
SEP = None                             # None = tự đoán; file dùng ; thì ";"
TARGET_CLASS = "Default"               # cột nhãn cho Logistic Regression (0/1, Yes/No...)
TARGET_REG = "LoanAmount"              # cột SỐ cần dự báo cho Linear Regression
DROP_COLS = ["CustomerID"]             # ID, tên người, text tự do, cột ngày
CLASS_DROP = []                        # cột "lộ đáp án" khi dự báo TARGET_CLASS
REG_DROP = ["Default"]                 # cột "lộ đáp án" khi dự báo TARGET_REG
CONCAT_COLS = ["Region", "Education"]  # 2 cột chữ để ghép (đề bảo "tạo cột ghép")
CATEGORY_COL = "Education"             # cột phân loại chính cho bar/pie/groupby
NUMERIC_COL = "MonthlyIncome"          # cột số chính cho histogram/bin/filter
N_BINS = 4
```

- `CLASS_DROP` / `REG_DROP`: cột **tính ra từ target**. Ví dụ `passed` tính từ `final_score`, thì dự báo `final_score` phải bỏ `passed` và ngược lại. Quên bỏ thì accuracy / R² gần 1.0 bất thường.
- Không chắc thì để `None` / `[]`, code tự chọn.

Sau đó chạy thử toàn bộ:

```bash
python run_all.py
```

Phải in `KẾT QUẢ: TẤT CẢ OK`.

**Đề hỏi gì → khối nào → thêm code thế nào**

| Đề hỏi | File, khối `# %%` | Thêm code (ví dụ) |
|---|---|---|
| Số dòng / cột, min/max, kiểu, missing, trùng | `01_load_overview.py` (khối 2-5) | Có sẵn, không cần sửa |
| Tạo cột ghép chuỗi | `02_new_columns.py`, khối a | `df["ho_ten"] = df["ho"] + " " + df["ten"]` |
| Tạo cột công thức | `02_new_columns.py`, khối b | `df["BMI"] = df["weight"] / (df["height"] / 100) ** 2` |
| Tạo cột bằng hàm tự viết + `apply` | `02_new_columns.py`, khối c | `def xep_loai(x): ...` rồi `df["xep_loai"] = df["diem"].apply(xep_loai)` |
| Đổi mã (0/1 → chữ), `np.where` | `02_new_columns.py`, khối d | `df["gt"] = df["gender"].map({"M": 1, "F": 0})` |
| Cột ngày: năm, tháng, số ngày | `02_new_columns.py`, khối e | `df["nam"] = pd.to_datetime(df["ngay"]).dt.year` |
| Chuyển kiểu: số, category, chia bin | `03_convert_types.py`, khối DEMO | `df = to_number(df, "cot")`, `df = to_categorical(df, "cot")`, `df = to_bin(df, "age", bins=[0, 18, 30, 60, 100], labels=[...], new_col="nhom_tuoi")` |
| Correlation + giải thích | `04_correlation.py` | Có sẵn; đổi target qua `config.TARGET_REG` |
| Histogram / KDE / boxplot | `05_histogram.py` | Đổi cột qua `config.NUMERIC_COL` |
| Bar / pie | `06_bar_pie.py` | Đổi cột qua `config.CATEGORY_COL` |
| Heatmap, groupby, filter | `07_heatmap_groupby_filter.py` | Lọc theo đề ở khối 3: `df[(df["age"] > 50) & (df["city"] == "Hanoi")]` |
| Tiền xử lý: missing, scale, one-hot, train/test | `08_preprocessing.py` | Có sẵn |
| Logistic Regression | `09_logistic_regression.py` | Có sẵn; `class_weight="balanced"` thêm vào `LogisticRegression(...)` ở khối 2 nếu dữ liệu lệch |
| Linear Regression | `10_linear_regression.py` | Đổi biến hồi quy đơn ở khối 1 nếu đề chỉ định cột |

Mỗi file có sẵn các dòng `# Ví dụ: ...` ngay chỗ cần thêm code: tìm chữ "Ví dụ" là thấy.

---

## 6. Đề CSDL làm bằng pandas (nhiều file CSV)

Mở `db_2_queries_join_groupby.py`, thêm khối mới ở cuối theo mẫu:

```python
# %% ĐỀ MỚI
khach = load_data("data/customers.csv")
don = load_data("data/orders.csv")
ct = load_data("data/order_details.csv")

# JOIN 3 bảng
full = don.merge(khach, on="CustomerID", how="left").merge(ct, on="OrderID", how="inner")
# Tổng tiền mỗi khách, kể cả khách chưa có đơn (LEFT JOIN từ bảng khách)
full["ThanhTien"] = full["Quantity"] * full["UnitPrice"]
tong = khach.merge(full.groupby("CustomerID")["ThanhTien"].sum().reset_index(), on="CustomerID", how="left")
tong["ThanhTien"] = tong["ThanhTien"].fillna(0)
print(tong.sort_values("ThanhTien", ascending=False))
```

Bảng đổi SQL → pandas nằm ở `README.md`, mục 4 ("CSDL bằng pandas"). Kiểm tra khóa chính / khóa ngoại bằng các hàm `check_*` trong `db_1_tables_constraints.py`.

---

## 7. Sửa xong: kiểm tra và đồng bộ

```bash
python run_all.py
```

```bash
python build_all_in_one.py
```

- `run_all.py` chạy mọi file (db_1, db_2, db_3, 01→10, iris_eda, eda_template), phải ra `TẤT CẢ OK`.
- `build_all_in_one.py` cập nhật `exam_all_in_one.py`, `exam_notebook.ipynb`, `iris_notebook.ipynb` theo code mới.
- `eda_template.py` mở bằng VS Code / Spyder rồi chạy **từng khối `# %%`** (Shift+Enter), không cần notebook.

---

## 8. Lỗi thường gặp → cách sửa

| Lỗi | Nguyên nhân | Sửa |
|---|---|---|
| `FileNotFoundError` | Sai đường dẫn file | Kiểm tra `DATA_PATH` / `CSV_PATH`, file nằm trong `data/` |
| Đọc ra chỉ 1 cột | Sai dấu phân cách | `SEP = ";"` (config) / `CSV_SEP = ";"` (template) |
| `KeyError: 'xxx'` | Sai tên cột | Xem lại tên cột in ra ở Q1a / `01_load_overview.py` (template: tên đã chuẩn hóa) |
| `could not convert string to float` | Cột số lưu dạng chữ (`"1,234"`) | `df = to_number(df, "cot")` (hàm trong `03_convert_types.py`) |
| `Input contains NaN` | Còn missing khi vào mô hình | Dùng Pipeline có imputer (`08`, `09`), hoặc `fillna` trước |
| Accuracy / R² ≈ 1.0 | Rò rỉ đáp án | Thêm cột suy ra từ target vào `CLASS_DROP` / `REG_DROP` |
| Accuracy cao nhưng recall ≈ 0 | Dữ liệu lệch lớp | Báo cáo recall/F1, thử `class_weight="balanced"` |
| `The least populated class in y has only 1 member` | Lớp quá ít mẫu | Bỏ `stratify=y` |
| `ValueError: Bin edges must be unique` | Nhiều giá trị trùng mốc phân vị | Template đã tự xử lý; tự viết thì `pd.qcut(df[c].rank(method="first"), 4, labels=...)` |
| Không hiện biểu đồ | Môi trường không có cửa sổ | Ảnh vẫn ở `outputs/`; Jupyter thêm `%matplotlib inline` |
| SQL: `no such column` với `DATEDIFF` | SQLite không có hàm này | Xem mục 3, "Lưu ý: chạy thử là SQLite" |

---

## 9. Checklist trước khi nộp

- [ ] Tên cột kết quả đúng y như "Display" của đề (SQL và DataFrame)
- [ ] Sắp xếp đúng chiều (`DESC` / `ascending=False`)
- [ ] Câu "include … with 0" dùng LEFT JOIN và `COUNT(cot)`
- [ ] Ranh giới: "at least" là `>=`, "greater than" là `>`
- [ ] Đã bỏ dòng trùng, xử lý missing **trước** khi thống kê
- [ ] Mỗi biểu đồ / bảng có 2-3 câu giải thích (template và 01→10 đã in sẵn dòng `GIẢI THÍCH:` để chép)
- [ ] Mô hình: chia train/test với `random_state`, dữ liệu lệch thì có `stratify`, báo cáo đủ chỉ số đề hỏi
