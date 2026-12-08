# Ôn thi Phân tích dữ liệu: SQL + Python (pandas, seaborn, sklearn)

Repo ôn tập cho bài thi gồm **2 phần**:

1. **Cơ sở dữ liệu**
   - **SQL thật** (SQL Server / T-SQL): `CREATE DATABASE/TABLE`, PK, FK, CHECK, JOIN, GROUP BY, HAVING, subquery. Nằm trong thư mục `sql/`.
   - **Bằng pandas**: tạo bảng (DataFrame), ràng buộc, quan hệ, truy vấn đơn, JOIN (`merge`), GROUP BY (`groupby`).
2. **Lập trình Python**: load dữ liệu, thống kê, tạo cột mới, chuyển kiểu, correlation, histogram, bar/pie, heatmap, groupby/filter, giải thích biểu đồ, tiền xử lý, Logistic Regression, Linear Regression

> **Có đề mới + data mới?** Đọc [`HUONG_DAN_DE_MOI.md`](HUONG_DAN_DE_MOI.md): sửa file nào, dòng nào cho từng dạng đề (SQL, EDA kiểu Iris, Python tổng quát, CSDL bằng pandas).

### Đề mẫu Practice 01 (Sales DB + Iris) ↔ file

File đề gốc: [`de thi/Practice 01.pdf`](<de thi/Practice 01.pdf>)

| Đề | File |
|---|---|
| **Part 1, câu 1**: tạo database, bảng Employees / Customers / Products / Orders / OrderDetails, PK, FK | `sql/1_create_database.sql` |
| Dữ liệu mẫu để chạy thử (có sẵn các trường hợp bẫy: khách 0 đơn, sản phẩm chưa bán, discount đúng 10%) | `sql/2_insert_sample_data.sql` |
| **Part 1, Q1 → Q10**: đơn năm 2023, LEFT JOIN đếm 0, top 5, doanh thu theo nhân viên, discount > 10%, doanh thu theo tháng, IN, NOT EXISTS, AOV theo nước, hóa đơn | `sql/3_queries.sql` |
| Chạy thử toàn bộ SQL **không cần cài SQL Server** (chạy trên SQLite có sẵn trong Python, tự kiểm tra kết quả) | `db_3_sql_exam.py` |
| **Part 2, Question 1 → 5** (Iris EDA): load_iris, tail, min/max, missing, hàm map nhãn + `apply`, `value_counts`, bin theo phân vị, mean/median/mode, heatmap, eta / Cramér's V, `groupby`, count/pie, KDE, strip/box/violin với `hue` | `iris_eda.py` / `iris_notebook.ipynb` |
| Dữ liệu Iris dạng CSV (đặt `SOURCE = "csv"` trong `iris_eda.py`) | `data/Iris.csv` |

Mọi file đã được chạy thử trên **2 bộ dữ liệu khác nhau** (`data/students.csv` và một bộ churn có cột `Yes/No`, dấu `;`, số lưu dạng chữ), và không có lỗi.

---

## 1. Cấu trúc repo ↔ yêu cầu đề thi

| Yêu cầu đề | File |
|---|---|
| Kiểm tra máy (10 phút đầu) | `00_check_env.py` |
| **CSDL:** tạo bảng (DataFrame), đặt kiểu cột; hàm kiểm tra ràng buộc PK, khóa ghép, FK, UNIQUE, NOT NULL, CHECK, DEFAULT; insert có kiểm tra, update, delete cascade; quan hệ 1-n, n-n | `db_1_tables_constraints.py` |
| **CSDL:** truy vấn đơn (lọc, sắp xếp, distinct, top N, LIKE, NULL, CASE WHEN); JOIN (`merge` inner/left/right/outer, 3-4 bảng, anti-join); GROUP BY (agg, HAVING, nhiều cột, pivot_table, crosstab, transform, rank); truy vấn lồng; áp dụng lên file dữ liệu của đề | `db_2_queries_join_groupby.py` |
| Load dữ liệu; tổng số bản ghi, số cột, danh sách cột, min/max các cột số | `01_load_overview.py` |
| Tạo cột mới: ghép cột, công thức, `apply` hàm, `np.where`, `map`, ngày tháng | `02_new_columns.py` |
| Hàm chuyển kiểu: **categorical, number, bin** (`cut`/`qcut`), label/one-hot | `03_convert_types.py` |
| Correlation (Pearson/Spearman) + phân tích ý nghĩa | `04_correlation.py` |
| Histogram (+ KDE, theo nhóm, boxplot) + giải thích | `05_histogram.py` |
| Bar chart, Pie chart + giải thích | `06_bar_pie.py` |
| Correlation heatmap, group by, filter với pandas | `07_heatmap_groupby_filter.py` |
| a) Tiền xử lý: missing, chuẩn hóa, mã hóa biến phân loại, train/test split | `08_preprocessing.py` (+ hàm dùng chung `preprocess.py`) |
| b) Phân lớp: **Logistic Regression** (accuracy, precision, recall, F1, confusion matrix, ROC) | `09_logistic_regression.py` |
| c) Hồi quy: **Linear Regression** (đơn + bội, MAE, MSE, RMSE, R²) | `10_linear_regression.py` |
| **SQL thật** (T-SQL): tạo DB/bảng/PK/FK, 10 câu truy vấn; chạy thử trên SQLite | `sql/*.sql` + `db_3_sql_exam.py` |
| EDA bộ Iris (Part 2 đề Practice 01), file tự chứa | `iris_eda.py`, `iris_notebook.ipynb` (tự sinh) |
| EDA dạng Question 1→5 cho **bộ dữ liệu bất kỳ** (chỉ sửa khối CẤU HÌNH đầu file) | `eda_template.py` |
| Chạy tất cả db_1, db_2, db_3, 01→10, iris_eda một lần | `run_all.py` |
| **1 file duy nhất** chứa mọi thứ (tự sinh) | `exam_all_in_one.py` |
| Notebook Jupyter (tự sinh) | `exam_notebook.ipynb` |
| Cấu hình: **file duy nhất cần sửa khi đổi dữ liệu** | `config.py` |
| Hàm dùng chung (load, tách cột, lưu biểu đồ, tự giải thích) | `utils.py` |
| Sinh dữ liệu mẫu | `data/make_sample_data.py` → `data/students.csv` |

Biểu đồ được lưu vào `outputs/*.png`. Mỗi biểu đồ có in kèm đoạn **"GIẢI THÍCH:"** tự động, sinh từ số liệu thật.

---

## 2. Cách chạy

```bash
pip install -r requirements.txt
```

```bash
python 00_check_env.py
```

```bash
python 01_load_overview.py
```

```bash
python run_all.py
```

```bash
python db_2_queries_join_groupby.py
```

```bash
python db_3_sql_exam.py
```

```bash
python iris_eda.py
```

- Trên **SQL Server (SSMS)**: mở và chạy lần lượt `sql/1_create_database.sql` → `sql/2_insert_sample_data.sql` → `sql/3_queries.sql` (bôi đen từng câu rồi F5).

- Mỗi file chia khối bằng `# %%`. Trong **VS Code / Spyder / PyCharm** có thể chạy từng khối (Shift+Enter / Ctrl+Enter).
- Jupyter: mở `exam_notebook.ipynb` (phải nằm cùng thư mục với `config.py`).
- `SHOW_PLOTS = False` trong `config.py` thì chỉ lưu ảnh, không bật cửa sổ.
- Sửa file db_1, db_2, db_3, 01→10, iris_eda.py xong thì chạy `python build_all_in_one.py` để cập nhật các notebook và file all-in-one.

---

## 3. Đổi sang bộ dữ liệu mới: chỉ sửa `config.py`

```python
DATA_PATH = "data/ten_file.csv"   # csv / xlsx / json
SEP = None                        # None = tự đoán; hoặc ";" / "\t"
TARGET_CLASS = "Churn"            # cột nhãn cho Logistic (0/1, Yes/No, nhiều lớp đều được)
TARGET_REG = "price"              # cột số cần dự báo cho Linear Regression
DROP_COLS = ["id", "name"]        # cột ID / tên / text tự do
CLASS_DROP = []                   # cột "rò rỉ đáp án" khi phân lớp (vd cột điểm dùng để tính ra nhãn)
REG_DROP = []                     # cột "rò rỉ đáp án" khi hồi quy
CONCAT_COLS = ["col_a", "col_b"]  # 2 cột để ghép; [] = tự chọn
CATEGORY_COL = None               # None = tự chọn cột phân loại ít giá trị
NUMERIC_COL = None                # None = tự chọn cột số chính
```

Code **tự xử lý**:

- encoding (utf-8, latin1...) và dấu phân cách
- cột ID (tự loại)
- cột số bị lưu dạng chữ (`"1,234"`, `" "`)
- missing (median cho cột số, mode cho cột chữ)
- target dạng chữ (`Yes/No`)
- target liên tục khi đưa vào Logistic (tự chia nhị phân theo median)
- sklearn cũ/mới (`sparse` / `sparse_output`)
- pandas 1.x đến 3.x

---

## 4. Cheat-sheet giải thích (để viết vào bài)

**Correlation r**: thuộc [-1, 1]; |r| ≥ 0.7 mạnh, 0.5–0.7 khá mạnh, 0.3–0.5 trung bình, 0.1–0.3 yếu, < 0.1 gần như không. r > 0 là cùng chiều, r < 0 là ngược chiều. Tương quan không phải nhân quả. |r| > 0.8 giữa 2 biến đầu vào thì có nguy cơ đa cộng tuyến.

**Histogram**: trục X là khoảng giá trị, trục Y là tần suất. Lệch phải thì mean > median, lệch trái thì mean < median. Nhiều đỉnh nghĩa là có thể có nhiều nhóm con.

**Boxplot**: hộp là Q1–Q3 (50% dữ liệu giữa), vạch là median, điểm ngoài râu (1.5×IQR) là ngoại lai.

**Bar** dùng để so sánh giữa các nhóm. **Pie** dùng cho tỉ lệ % của tổng thể (≤ 6 nhóm).

**Heatmap**: màu đậm là tương quan mạnh, nhạt là yếu. Đường chéo = 1. Ma trận đối xứng.

**Logistic metrics**:

- Accuracy = số đúng / tổng
- Precision = TP / (TP + FP): ít báo nhầm
- Recall = TP / (TP + FN): ít bỏ sót
- F1 = 2PR / (P + R)
- AUC: 0.5 là đoán bừa, > 0.8 là tốt
- Hệ số > 0 thì làm tăng xác suất lớp 1; odds ratio = e^coef

**Linear metrics**:

- MAE: sai số trung bình, cùng đơn vị với y
- RMSE: phạt nặng lỗi lớn
- R²: % biến động của y được giải thích
- Hệ số bᵢ: xᵢ tăng 1 đơn vị thì y đổi bᵢ đơn vị (các biến khác giữ nguyên)

**Overfitting**: điểm train cao hơn hẳn điểm test.

**Tiền xử lý**: fit scaler/encoder **chỉ trên train**, rồi `transform` test. StandardScaler cho z = (x − mean) / std; MinMaxScaler đưa về [0, 1]. One-hot dùng cho biến định danh, label encoding dùng cho biến thứ bậc hoặc target.

**SQL (T-SQL) - các mẫu hay gặp**:

| Việc cần làm | SQL |
|---|---|
| Tạo bảng + PK | `CREATE TABLE T (ID INT NOT NULL, ..., CONSTRAINT PK_T PRIMARY KEY (ID))` |
| Khóa ngoại | `CONSTRAINT FK_Con_Cha FOREIGN KEY (ChaID) REFERENCES Cha (ChaID)` (tạo bảng cha trước) |
| Lọc theo năm | `WHERE YEAR(OrderDate) = 2023` hoặc `OrderDate >= '2023-01-01' AND OrderDate < '2024-01-01'` |
| Đếm kể cả nhóm 0 bản ghi | `FROM Cha LEFT JOIN Con ... COUNT(Con.ID)` (không dùng `COUNT(*)`) |
| Top N | `SELECT TOP 5 ... ORDER BY x DESC` (MySQL: `... LIMIT 5`) |
| Đếm đơn khi đã join chi tiết | `COUNT(DISTINCT o.OrderID)` |
| Điều kiện sau khi nhóm | `GROUP BY ... HAVING COUNT(*) >= 1` |
| Không xuất hiện ở bảng kia | `WHERE NOT EXISTS (SELECT 1 FROM Con WHERE Con.ID = Cha.ID)` (tránh `NOT IN` khi có NULL) |
| Theo tháng | `GROUP BY YEAR(d), MONTH(d)` |
| Làm tròn / tránh chia nguyên | `CAST(ROUND(SUM(x) * 1.0 / COUNT(...), 2) AS DECIMAL(12, 2))` |

- Mọi cột không nằm trong hàm gộp (`SUM`, `COUNT`...) ở `SELECT` phải có trong `GROUP BY`.
- Thứ tự viết: `SELECT → FROM → JOIN → WHERE → GROUP BY → HAVING → ORDER BY`.

**CSDL bằng pandas**:

| Việc cần làm | pandas |
|---|---|
| Tạo bảng | `pd.DataFrame({...})` hoặc `pd.DataFrame(rows, columns=[...])` |
| Khóa chính hợp lệ | `df["id"].is_unique and df["id"].notna().all()`; khóa ghép: `df.duplicated(subset=[a, b]).any()` |
| Khóa ngoại hợp lệ | `child["fk"].dropna().isin(parent["pk"]).all()` |
| CHECK | `df["x"].between(0, 10).all()`, `df["gt"].isin(["Nam", "Nu"]).all()` |
| Thêm / sửa / xóa | `pd.concat([df, new])`; `df.loc[cond, "col"] = v`; `df = df[~cond]` |
| Chọn cột / lọc / sắp xếp | `df[["a", "b"]]`, `df[(c1) & (c2)]`, `df.sort_values("a", ascending=False)` |
| Distinct / top N | `df["a"].unique()`, `df.drop_duplicates()`, `df.nlargest(3, "a")` |
| LIKE / NULL | `df["a"].str.contains("x")`, `df["a"].isnull()` |
| JOIN | `df1.merge(df2, on="key", how="inner" / "left" / "right" / "outer")` |
| Không có liên kết (anti-join) | `df1[~df1["key"].isin(df2["key"])]` |
| GROUP BY | `df.groupby("a")["b"].agg(["count", "mean", "max"])` |
| HAVING | `g = df.groupby("a").size(); g[g >= 2]` |
| Bảng 2 chiều | `pd.pivot_table(...)`, `pd.crosstab(...)`, `.unstack()` |

- `groupby(...).count()` bỏ qua NaN; `size()` đếm cả NaN.
- Lọc **trước** khi nhóm = lọc df rồi `groupby`; lọc **sau** khi nhóm = lọc trên kết quả `groupby` (giống HAVING).
- LEFT JOIN từ bảng cha (ví dụ KHOA) để nhóm có 0 bản ghi vẫn hiện ra.

---

## 5. 🤖 HƯỚNG DẪN CHO CHATGPT / AI ASSISTANT (đọc phần này trước)

> **Context for the AI:** This repo is a Vietnamese data-analysis exam template. The user will send you **a dataset (CSV/XLSX) + this GitHub link** and ask you to adapt or fix the code. Follow these rules for the fastest and safest fix.

### Quy trình sửa (theo thứ tự)

1. **Đọc dữ liệu trước**: xem tên cột, kiểu, số dòng, cột nào là ID, cột nào là nhãn.
2. **Chỉ sửa `config.py` là chính.** Mọi file `01_…` → `10_…` đọc cấu hình từ đây và tự nhận cột số/chữ. Cần đặt đúng:
   - `DATA_PATH`, `SEP` (nếu không phải `,`), `SHEET_NAME` (Excel)
   - `TARGET_CLASS`: cột nhãn phân lớp (binary hoặc ít lớp)
   - `TARGET_REG`: cột số liên tục cần dự báo
   - `DROP_COLS`: ID, tên người, text tự do, cột ngày
   - `CLASS_DROP` / `REG_DROP`: các cột **suy ra trực tiếp từ target** (data leakage). Ví dụ `passed` tính từ `final_score`, nên khi dự báo `final_score` phải bỏ `passed` và ngược lại.
   - `CONCAT_COLS` (2 cột chữ để ghép), `CATEGORY_COL` (cột phân loại 2–10 giá trị), `NUMERIC_COL` (cột số chính)
3. Nếu đề yêu cầu **viết câu lệnh SQL**: sửa/thêm vào `sql/1_create_database.sql`, `sql/3_queries.sql` (T-SQL), thêm dữ liệu mẫu vào `sql/2_insert_sample_data.sql`, rồi chạy `python db_3_sql_exam.py` để kiểm tra (nhớ cập nhật `QUERY_TITLES` và phần tự kiểm tra nếu số câu khác 10). Nếu đề cho **nhiều bảng** (nhiều file CSV) và yêu cầu join/group by bằng Python: làm theo mẫu `db_2_queries_join_groupby.py` (đọc từng file bằng `load_data("data/x.csv")`, rồi `merge`, `groupby`). Kiểm tra ràng buộc bằng các hàm `check_*` trong `db_1_tables_constraints.py`.
4. Nếu đề yêu cầu **cột/công thức cụ thể** (ví dụ "tạo cột BMI", "bin tuổi thành 4 nhóm", "lọc khách hàng > 50 tuổi ở Hà Nội") thì thêm vào đúng file tương ứng (bảng ở mục 1), theo đúng mẫu có sẵn. Các ví dụ cụ thể đã được viết sẵn trong comment `# Ví dụ: ...`.
5. Kiểm tra bằng `python run_all.py`. Lệnh này phải in `KẾT QUẢ: TẤT CẢ OK`.
6. Sửa xong thì chạy `python build_all_in_one.py` để đồng bộ `exam_all_in_one.py` và `exam_notebook.ipynb`.

### Quy ước code (giữ nguyên khi sửa)

- Python 3.8+, chỉ dùng: `pandas, numpy, matplotlib, seaborn, scikit-learn` (máy thi **không có mạng**, không cài thêm gì).
- Câu hỏi **SQL** viết bằng T-SQL trong `sql/` (chỉ dùng hàm chạy được cả trên SQL Server và SQLite, hoặc thêm hàm vào `connect()` trong `db_3_sql_exam.py`). Câu hỏi CSDL **bằng Python** làm bằng pandas (`db_1_…`, `db_2_…`). Không dùng R.
- Đề EDA trên Iris: sửa `iris_eda.py` (file tự chứa, không phụ thuộc `config.py`).
- Comment và print bằng **tiếng Việt**, mỗi kết quả có dòng `GIẢI THÍCH:`.
- Biểu đồ: tạo `fig, ax = plt.subplots(...)`, rồi gọi `show_or_save(fig, "ten_file")` (trong `utils.py`).
- Model dùng `Pipeline([("pre", build_preprocessor(nums, cats)), ("clf"/"reg", ...)])` lấy từ `preprocess.py`. X/y lấy bằng `prepare_xy(df, target, extra_drop=...)`.
- Khối code tách bằng `# %%`. Khối `# %% setup` là phần import.
- Tương thích pandas 1.x–3.x: sau `.stack()` luôn `.dropna()`; tách cột chữ bằng `utils.cat_cols()` (không dùng `select_dtypes("object")`).

### Lỗi thường gặp → cách sửa

| Lỗi | Nguyên nhân | Sửa |
|---|---|---|
| `FileNotFoundError` | sai `DATA_PATH` | sửa `config.DATA_PATH` (đường dẫn tương đối từ thư mục repo) |
| Chỉ có 1 cột sau khi load | sai dấu phân cách | `SEP = ";"` |
| `UnicodeDecodeError` | encoding lạ | `load_data` đã thử utf-8/latin1/cp1252; thêm encoding vào vòng lặp |
| `KeyError: 'xxx'` | tên cột trong config không có trong data | sửa config hoặc đặt `None` để tự chọn |
| `could not convert string to float` | cột số lưu dạng chữ | dùng `to_number(df, col)` trong `03_convert_types.py` (`prepare_xy` đã tự xử lý cho model) |
| `The least populated class in y has only 1 member` | lớp quá ít mẫu nên không `stratify` được | bỏ `stratify=y` |
| `ValueError: Input contains NaN` | còn missing | dùng Pipeline (đã có imputer) hoặc `df.fillna` / `dropna` |
| Accuracy/R² gần 1.0 bất thường | **data leakage** | thêm cột rò rỉ vào `CLASS_DROP` / `REG_DROP` |
| `OneHotEncoder ... sparse_output` | sklearn cũ | đã xử lý trong `preprocess.make_onehot()` |
| `ConvergenceWarning` (Logistic) | chưa hội tụ | tăng `max_iter` hoặc kiểm tra đã chuẩn hóa chưa |
| Không hiện biểu đồ | backend không GUI | ảnh vẫn được lưu ở `outputs/`; Jupyter thì thêm `%matplotlib inline` |

### Prompt mẫu để gửi cho ChatGPT

```
Đây là repo template bài thi phân tích dữ liệu của mình: <LINK GITHUB>
Đọc README.md (mục 5 dành cho AI) và config.py trước.
Mình gửi kèm file dữ liệu <ten_file.csv>. Đề yêu cầu:
1) ...
2) ...
Hãy: (a) cho mình nội dung config.py mới phù hợp với dữ liệu này,
(b) code bổ sung cho các yêu cầu riêng của đề, ghi rõ chèn vào file nào, khối # %% nào,
(c) giải thích ngắn bằng tiếng Việt cho từng biểu đồ/kết quả.
Chỉ dùng pandas, numpy, matplotlib, seaborn, sklearn. Giữ đúng quy ước trong README.
```

Raw link để AI đọc nhanh 1 file chứa toàn bộ code:
`https://raw.githubusercontent.com/<USER>/<REPO>/main/exam_all_in_one.py`
