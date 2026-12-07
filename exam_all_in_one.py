"""
EXAM ALL-IN-ONE: file tự chứa, gộp từ config.py + utils.py + preprocess.py + db_1, db_2, 01..10.
FILE NÀY ĐƯỢC SINH TỰ ĐỘNG bởi build_all_in_one.py - sửa ở các file gốc rồi build lại.
Chỉ cần sửa phần "class config" ngay bên dưới rồi chạy:  python exam_all_in_one.py
Trong VS Code / Spyder có thể chạy từng khối "# %%".
"""
# %% ======================= CONFIG (SỬA Ở ĐÂY) =======================
class config:
    # 1) Đường dẫn file dữ liệu (.csv / .xlsx / .xls / .json / .txt)
    DATA_PATH = "data/students.csv"

    # Nếu file CSV dùng dấu ; hoặc tab thì đặt SEP = ";" hoặc "\t". None = tự đoán.
    SEP = None
    # Excel: tên sheet hoặc số thứ tự sheet (0 = sheet đầu tiên)
    SHEET_NAME = 0

    # 2) Cột mục tiêu (target)
    #    - TARGET_CLASS: cột nhãn cho Logistic Regression (phân lớp), vd "passed", "churn", "Survived"
    #    - TARGET_REG  : cột số cần dự báo cho Linear Regression, vd "final_score", "price"
    TARGET_CLASS = "passed"
    TARGET_REG = "final_score"

    # 3) Các cột cần BỎ khi train model (ID, tên, cột gây "rò rỉ" đáp án...)
    #    Cột ID / text gần như duy nhất mỗi dòng sẽ tự bị loại, nhưng ghi rõ vẫn an toàn hơn.
    DROP_COLS = ["student_id", "first_name", "last_name", "enroll_date"]
    #    Cột bỏ thêm RIÊNG cho từng bài (tránh leakage: passed được tính từ final_score)
    CLASS_DROP = ["final_score"]   # khi dự đoán passed thì không được dùng final_score
    REG_DROP = ["passed"]          # khi dự báo final_score thì không được dùng passed

    # 4) Cột dùng cho các ví dụ (None = tự chọn)
    CONCAT_COLS = ["last_name", "first_name"]   # ghép 2 cột chữ thành cột mới
    CATEGORY_COL = "major"                      # cột phân loại cho bar/pie/groupby
    NUMERIC_COL = "final_score"                 # cột số chính cho histogram/bin/filter

    # 5) Tham số chung
    TEST_SIZE = 0.2          # 20% dữ liệu làm tập kiểm tra
    RANDOM_STATE = 42
    N_BINS = 4               # số nhóm khi chia bin
    OUTPUT_DIR = "outputs"   # nơi lưu ảnh biểu đồ
    SHOW_PLOTS = True        # True: hiện cửa sổ biểu đồ; False: chỉ lưu ảnh

# %% ======================= utils.py =======================
import os
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt


warnings.filterwarnings("ignore")
pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 200)

# In tiếng Việt không lỗi trên console Windows
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Chạy kiểu "không hiện cửa sổ" (vd: run_all.py) => set biến môi trường NO_SHOW=1
if os.environ.get("NO_SHOW") == "1":
    matplotlib.use("Agg")
    config.SHOW_PLOTS = False

try:
    PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:            # đang chạy trong Jupyter (không có __file__)
    PROJECT_DIR = os.getcwd()


def _resolve(path):
    """Tìm file theo đường dẫn hiện tại, nếu không có thì tìm trong thư mục project."""
    if os.path.exists(path):
        return path
    alt = os.path.join(PROJECT_DIR, path)
    return alt if os.path.exists(alt) else path


# ---------------------------------------------------------------- ĐỌC DỮ LIỆU
def load_data(path=None):
    """Đọc csv/xlsx/json. Tự thử nhiều encoding và tự đoán dấu phân cách."""
    path = _resolve(path or config.DATA_PATH)
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xlsx", ".xls"):
        df = pd.read_excel(path, sheet_name=config.SHEET_NAME)   # cần openpyxl/xlrd
    elif ext == ".json":
        df = pd.read_json(path)
    else:
        df = None
        for enc in ("utf-8", "utf-8-sig", "latin1", "cp1252"):
            try:
                if config.SEP is None:
                    df = pd.read_csv(path, sep=None, engine="python", encoding=enc)
                else:
                    df = pd.read_csv(path, sep=config.SEP, encoding=enc)
                break
            except UnicodeDecodeError:
                continue
        if df is None:
            raise ValueError("Không đọc được file: " + path)
    df.columns = [str(c).strip() for c in df.columns]       # bỏ khoảng trắng thừa ở tên cột
    return df


# ---------------------------------------------------------------- TÁCH CỘT
def num_cols(df, exclude=()):
    """Danh sách cột kiểu số (bỏ cột bool)."""
    cols = df.select_dtypes(include="number").columns
    return [c for c in cols if c not in exclude and df[c].dtype != bool]


def cat_cols(df, exclude=()):
    """Danh sách cột KHÔNG phải số (chữ / category / bool)."""
    nums = set(df.select_dtypes(include="number").columns)
    return [c for c in df.columns if c not in exclude
            and (c not in nums or df[c].dtype == bool)
            and not pd.api.types.is_datetime64_any_dtype(df[c])]


def id_like_cols(df):
    """Cột gần như duy nhất mỗi dòng (ID, tên...) => không nên đưa vào model."""
    out = []
    for c in df.columns:
        ratio = df[c].nunique() / max(len(df), 1)
        if ratio > 0.9 and not pd.api.types.is_float_dtype(df[c]):
            out.append(c)
    return out


def pick_category_col(df, max_unique=15):
    """Chọn cột phân loại: ưu tiên config.CATEGORY_COL, không có thì lấy cột ít giá trị."""
    if config.CATEGORY_COL in df.columns:
        return config.CATEGORY_COL
    cands = [c for c in cat_cols(df) if 2 <= df[c].nunique() <= max_unique]
    return cands[0] if cands else None


def pick_numeric_col(df):
    """Chọn cột số chính: ưu tiên config.NUMERIC_COL, không có thì cột số có nhiều giá trị nhất."""
    if config.NUMERIC_COL in df.columns:
        return config.NUMERIC_COL
    cols = [c for c in num_cols(df) if c not in id_like_cols(df)]
    return max(cols, key=lambda c: df[c].nunique()) if cols else None


def pick_class_target(df):
    if config.TARGET_CLASS in df.columns:
        return config.TARGET_CLASS
    for c in reversed(df.columns):                 # thường target nằm ở cột cuối
        if df[c].nunique() == 2:
            return c
    raise ValueError("Hãy đặt TARGET_CLASS trong config.py")


def pick_reg_target(df):
    if config.TARGET_REG in df.columns:
        return config.TARGET_REG
    cols = [c for c in num_cols(df) if df[c].nunique() > 10]
    if not cols:
        raise ValueError("Hãy đặt TARGET_REG trong config.py")
    return cols[-1]


# ---------------------------------------------------------------- BIỂU ĐỒ
def show_or_save(fig, name):
    """Lưu biểu đồ vào outputs/<name>.png và hiện ra nếu SHOW_PLOTS=True."""
    out_dir = _resolve(config.OUTPUT_DIR)
    if not os.path.isdir(out_dir):
        out_dir = os.path.join(PROJECT_DIR, config.OUTPUT_DIR)
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + ".png")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    print(f"   -> Đã lưu biểu đồ: {path}")
    if config.SHOW_PLOTS:
        plt.show()
    plt.close(fig)


def title(text):
    print("\n" + "=" * 70 + "\n " + text + "\n" + "=" * 70)


# ---------------------------------------------------------------- GIẢI THÍCH
def corr_strength(r):
    """Diễn giải hệ số tương quan Pearson r."""
    a = abs(r)
    if a >= 0.7:
        s = "rất mạnh / mạnh"
    elif a >= 0.5:
        s = "khá mạnh"
    elif a >= 0.3:
        s = "trung bình"
    elif a >= 0.1:
        s = "yếu"
    else:
        s = "gần như không có"
    d = "thuận (cùng tăng)" if r > 0 else "nghịch (một tăng, một giảm)"
    return f"tương quan {s}, chiều {d}"


def explain_distribution(s):
    """Giải thích phân phối của 1 cột số (dùng cho histogram)."""
    s = s.dropna()
    skew = s.skew()
    if skew > 0.5:
        shape = "lệch PHẢI (đuôi dài bên phải: có ít giá trị rất lớn, mean > median)"
    elif skew < -0.5:
        shape = "lệch TRÁI (đuôi dài bên trái: có ít giá trị rất nhỏ, mean < median)"
    else:
        shape = "khá CÂN ĐỐI, gần phân phối chuẩn (mean ≈ median)"
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    n_out = ((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum()
    return (f"'{s.name}': mean={s.mean():.2f}, median={s.median():.2f}, std={s.std():.2f}, "
            f"min={s.min():.2f}, max={s.max():.2f}, skew={skew:.2f} -> phân phối {shape}. "
            f"50% giá trị nằm trong [{q1:.2f}, {q3:.2f}]. Số ngoại lai (IQR): {n_out}.")


def explain_counts(vc):
    """Giải thích bar/pie từ value_counts()."""
    total = vc.sum()
    top, low = vc.idxmax(), vc.idxmin()
    return (f"Có {len(vc)} nhóm. Nhóm nhiều nhất: '{top}' ({vc.max()} ~ {vc.max() / total:.1%}); "
            f"ít nhất: '{low}' ({vc.min()} ~ {vc.min() / total:.1%}). "
            + ("Phân bố khá đồng đều giữa các nhóm." if vc.max() / max(vc.min(), 1) < 1.5
               else "Phân bố KHÔNG đều, có nhóm chiếm ưu thế."))


# %% ======================= preprocess.py =======================
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder



def make_onehot():
    """OneHotEncoder tương thích nhiều phiên bản sklearn (sparse vs sparse_output)."""
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:                       # sklearn < 1.2
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def prepare_xy(df, target, extra_drop=(), max_cat_unique=30):
    """Trả về X, y, danh sách cột số, danh sách cột phân loại."""
    df = df.dropna(subset=[target]).copy()
    # cột chữ nhưng thực chất là số (vd "1,234" / " ") -> chuyển sang số
    for c in cat_cols(df, exclude=[target]):
        as_num = pd.to_numeric(df[c].astype(str).str.replace(",", "", regex=False).str.strip(),
                               errors="coerce")
        if as_num.notna().sum() > 0 and as_num.notna().mean() > 0.9:
            df[c] = as_num
    drop = set(config.DROP_COLS) | set(extra_drop) | {target}
    drop |= {c for c in id_like_cols(df) if c != target}          # cột ID tự động
    X = df.drop(columns=[c for c in drop if c in df.columns])
    # bỏ cột ngày tháng & cột chữ có quá nhiều giá trị (text tự do)
    X = X[[c for c in X.columns
           if not pd.api.types.is_datetime64_any_dtype(X[c])
           and not (c in cat_cols(X) and X[c].nunique() > max_cat_unique)]]
    y = df[target]
    nums = num_cols(X)
    cats = cat_cols(X)
    for c in cats:                                      # ép về str để OneHot không lỗi
        X[c] = X[c].astype(str).where(X[c].notna(), None)
    return X, y, nums, cats


def build_preprocessor(nums, cats, scale=True):
    """Số: điền median + StandardScaler.  Phân loại: điền mode + OneHot."""
    num_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale:
        num_steps.append(("scaler", StandardScaler()))
    return ColumnTransformer([
        ("num", Pipeline(num_steps), nums),
        ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                          ("onehot", make_onehot())]), cats),
    ])


def feature_names(preprocessor):
    try:
        return [n.split("__", 1)[-1] for n in preprocessor.get_feature_names_out()]
    except Exception:
        return None



# ######################################################################
# db_1_tables_constraints.py
# ######################################################################
# DB 1 - "CƠ SỞ DỮ LIỆU" BẰNG PANDAS: TẠO BẢNG, RÀNG BUỘC, QUAN HỆ
#  1. Tạo bảng = tạo DataFrame (từ dict / list / đọc CSV), đặt kiểu dữ liệu từng cột
#  2. Ràng buộc (viết hàm kiểm tra):
#       PRIMARY KEY (duy nhất + không rỗng), khóa chính ghép,
#       UNIQUE, NOT NULL, CHECK (miền giá trị), DEFAULT, FOREIGN KEY (tham chiếu bảng cha)
#  3. Thêm dòng có kiểm tra ràng buộc (insert), cập nhật (update), xóa (delete, cascade)
#  4. Quan hệ: 1-nhiều (KHOA - SINHVIEN), nhiều-nhiều (SINHVIEN - MONHOC qua KETQUA)
#  5. Lưu bảng ra CSV / đọc lại
# Chạy:  python db_1_tables_constraints.py
# 
# Mô hình QUẢN LÝ SINH VIÊN:
#    KHOA(MaKhoa PK, TenKhoa UNIQUE NOT NULL, NamThanhLap)
#    SINHVIEN(MaSV PK, HoTen NOT NULL, NgaySinh, GioiTinh CHECK in (Nam, Nu) DEFAULT Nam,
#             Email UNIQUE, DiemTB CHECK 0..10, MaKhoa FK -> KHOA)
#    MONHOC(MaMH PK, TenMH NOT NULL, SoTinChi CHECK 1..6)
#    KETQUA(MaSV FK, MaMH FK, LanThi DEFAULT 1, Diem CHECK 0..10, PK = (MaSV, MaMH, LanThi))
# %% setup
import os
import numpy as np
import pandas as pd

# %% 1. TẠO BẢNG (DataFrame)
title("1. TẠO BẢNG")
# Cách 1: từ dict (mỗi key = 1 cột)
khoa = pd.DataFrame({
    "MaKhoa": ["CNTT", "KT", "NN", "CK"],
    "TenKhoa": ["Cong nghe thong tin", "Kinh te", "Ngoai ngu", "Co khi"],
    "NamThanhLap": [1995, 1990, 2000, 1985],
})

# Cách 2: từ list các dòng + danh sách tên cột
monhoc = pd.DataFrame([
    ["CSDL", "Co so du lieu", 3],
    ["PTDL", "Phan tich du lieu", 3],
    ["TOAN", "Toan cao cap", 4],
    ["ANH", "Tieng Anh", 2],
    ["KTVM", "Kinh te vi mo", 3],
], columns=["MaMH", "TenMH", "SoTinChi"])

sinhvien = pd.DataFrame([
    ["SV01", "Nguyen Van An", "2003-05-12", "Nam", "an@uni.edu", 7.8, "CNTT"],
    ["SV02", "Tran Thi Binh", "2004-01-20", "Nu", "binh@uni.edu", 8.5, "CNTT"],
    ["SV03", "Le Van Cuong", "2003-11-02", "Nam", "cuong@uni.edu", 6.2, "KT"],
    ["SV04", "Pham Thi Dung", "2004-07-15", "Nu", "dung@uni.edu", 9.1, "KT"],
    ["SV05", "Hoang Van Em", "2002-03-30", "Nam", "em@uni.edu", 5.4, "NN"],
    ["SV06", "Vu Thi Giang", "2003-09-09", "Nu", "giang@uni.edu", 7.0, "CNTT"],
    ["SV07", "Dang Van Hung", "2004-12-25", "Nam", "hung@uni.edu", 4.8, "CK"],
    ["SV08", "Bui Thi Lan", "2003-06-18", "Nu", None, None, None],      # chưa có khoa
], columns=["MaSV", "HoTen", "NgaySinh", "GioiTinh", "Email", "DiemTB", "MaKhoa"])

ketqua = pd.DataFrame([
    ["SV01", "CSDL", 1, 8.0], ["SV01", "PTDL", 1, 7.5], ["SV01", "TOAN", 1, 6.0],
    ["SV02", "CSDL", 1, 9.0], ["SV02", "PTDL", 1, 8.5], ["SV02", "ANH", 1, 7.0],
    ["SV03", "KTVM", 1, 6.5], ["SV03", "TOAN", 1, 3.5], ["SV03", "TOAN", 2, 5.5],
    ["SV04", "KTVM", 1, 9.5], ["SV04", "ANH", 1, 8.0],
    ["SV05", "ANH", 1, 5.0], ["SV05", "CSDL", 1, 4.0],
    ["SV06", "CSDL", 1, 7.0], ["SV06", "PTDL", 1, 6.5],
    ["SV07", "TOAN", 1, 4.5],
], columns=["MaSV", "MaMH", "LanThi", "Diem"])

# Đặt kiểu dữ liệu cho cột (giống khai báo kiểu khi CREATE TABLE)
sinhvien["NgaySinh"] = pd.to_datetime(sinhvien["NgaySinh"])
sinhvien["GioiTinh"] = sinhvien["GioiTinh"].astype("category")
sinhvien["DiemTB"] = sinhvien["DiemTB"].astype(float)
ketqua["LanThi"] = ketqua["LanThi"].astype(int)

for name, t in [("KHOA", khoa), ("MONHOC", monhoc), ("SINHVIEN", sinhvien), ("KETQUA", ketqua)]:
    print(f"\n{name}: {t.shape[0]} dòng x {t.shape[1]} cột")
    print(t.dtypes.to_string())
print("\n", sinhvien)

# Bảng rỗng có sẵn cột (giống CREATE TABLE chưa có dữ liệu)
lop = pd.DataFrame(columns=["MaLop", "TenLop", "MaKhoa"])


# %% 2. HÀM KIỂM TRA RÀNG BUỘC
def check_primary_key(df, cols):
    """PRIMARY KEY: không rỗng + không trùng (cols có thể là 1 cột hoặc list nhiều cột)."""
    cols = [cols] if isinstance(cols, str) else list(cols)
    null_rows = df[df[cols].isnull().any(axis=1)]
    dup_rows = df[df.duplicated(subset=cols, keep=False)]
    return null_rows.empty and dup_rows.empty, pd.concat([null_rows, dup_rows])


def check_unique(df, col):
    """UNIQUE: không trùng (cho phép nhiều NULL như SQL)."""
    s = df[col].dropna()
    dup = s[s.duplicated(keep=False)]
    return dup.empty, df.loc[dup.index]


def check_not_null(df, col):
    bad = df[df[col].isnull()]
    return bad.empty, bad


def check_values(df, col, condition):
    """CHECK: condition là hàm nhận Series trả về Series True/False. NULL được bỏ qua."""
    s = df[col]
    bad = df[s.notna() & ~condition(s)]
    return bad.empty, bad


def check_foreign_key(child, col, parent, parent_col):
    """FOREIGN KEY: giá trị (khác NULL) ở bảng con phải tồn tại ở bảng cha."""
    s = child[col]
    bad = child[s.notna() & ~s.isin(parent[parent_col])]
    return bad.empty, bad


def validate_all():
    """Chạy toàn bộ ràng buộc của CSDL, in OK / VI PHẠM."""
    rules = [
        ("PK KHOA(MaKhoa)", check_primary_key(khoa, "MaKhoa")),
        ("UNIQUE KHOA(TenKhoa)", check_unique(khoa, "TenKhoa")),
        ("NOT NULL KHOA(TenKhoa)", check_not_null(khoa, "TenKhoa")),
        ("PK MONHOC(MaMH)", check_primary_key(monhoc, "MaMH")),
        ("CHECK SoTinChi 1..6", check_values(monhoc, "SoTinChi", lambda s: s.between(1, 6))),
        ("PK SINHVIEN(MaSV)", check_primary_key(sinhvien, "MaSV")),
        ("NOT NULL SINHVIEN(HoTen)", check_not_null(sinhvien, "HoTen")),
        ("UNIQUE SINHVIEN(Email)", check_unique(sinhvien, "Email")),
        ("CHECK GioiTinh in (Nam, Nu)",
         check_values(sinhvien, "GioiTinh", lambda s: s.isin(["Nam", "Nu"]))),
        ("CHECK DiemTB 0..10", check_values(sinhvien, "DiemTB", lambda s: s.between(0, 10))),
        ("FK SINHVIEN.MaKhoa -> KHOA", check_foreign_key(sinhvien, "MaKhoa", khoa, "MaKhoa")),
        ("PK KETQUA(MaSV, MaMH, LanThi)", check_primary_key(ketqua, ["MaSV", "MaMH", "LanThi"])),
        ("CHECK Diem 0..10", check_values(ketqua, "Diem", lambda s: s.between(0, 10))),
        ("FK KETQUA.MaSV -> SINHVIEN", check_foreign_key(ketqua, "MaSV", sinhvien, "MaSV")),
        ("FK KETQUA.MaMH -> MONHOC", check_foreign_key(ketqua, "MaMH", monhoc, "MaMH")),
    ]
    all_ok = True
    for name, (ok, bad) in rules:
        print(f"  [{'OK' if ok else 'VI PHẠM'}] {name}")
        if not ok:
            all_ok = False
            print(bad.to_string())
    return all_ok


title("2. KIỂM TRA RÀNG BUỘC")
print("=> Toàn bộ CSDL hợp lệ:", validate_all())


# %% 3. INSERT / UPDATE / DELETE có kiểm tra ràng buộc
class ConstraintError(Exception):
    pass


def insert_sinhvien(row):
    """Thêm 1 sinh viên, kiểm tra ràng buộc TRƯỚC khi thêm (giống DBMS từ chối INSERT sai)."""
    global sinhvien
    row = dict(row)
    row.setdefault("GioiTinh", "Nam")                         # DEFAULT
    if not row.get("MaSV") or row["MaSV"] in set(sinhvien["MaSV"]):
        raise ConstraintError(f"PRIMARY KEY: MaSV '{row.get('MaSV')}' rỗng hoặc đã tồn tại")
    if not row.get("HoTen"):
        raise ConstraintError("NOT NULL: HoTen không được rỗng")
    if row["GioiTinh"] not in ("Nam", "Nu"):
        raise ConstraintError(f"CHECK: GioiTinh '{row['GioiTinh']}' không hợp lệ")
    if row.get("DiemTB") is not None and not 0 <= row["DiemTB"] <= 10:
        raise ConstraintError(f"CHECK: DiemTB {row['DiemTB']} ngoài [0, 10]")
    if row.get("Email") and row["Email"] in set(sinhvien["Email"].dropna()):
        raise ConstraintError(f"UNIQUE: Email '{row['Email']}' đã tồn tại")
    if row.get("MaKhoa") and row["MaKhoa"] not in set(khoa["MaKhoa"]):
        raise ConstraintError(f"FOREIGN KEY: MaKhoa '{row['MaKhoa']}' không có trong KHOA")
    new = pd.DataFrame([row]).reindex(columns=sinhvien.columns)
    new["NgaySinh"] = pd.to_datetime(new["NgaySinh"])
    sinhvien = pd.concat([sinhvien.astype({"GioiTinh": object}), new], ignore_index=True)
    sinhvien["GioiTinh"] = sinhvien["GioiTinh"].astype("category")
    print(f"  [OK] Đã thêm {row['MaSV']}")


title("3. INSERT / UPDATE / DELETE")
insert_sinhvien({"MaSV": "SV09", "HoTen": "Ngo Van Khoa", "NgaySinh": "2004-02-02",
                 "Email": "khoa@uni.edu", "DiemTB": 6.8, "MaKhoa": "KT"})   # GioiTinh = DEFAULT
tests = [
    {"MaSV": "SV01", "HoTen": "Trung khoa chinh"},
    {"MaSV": "SV90", "HoTen": "Sai gioi tinh", "GioiTinh": "Khac"},
    {"MaSV": "SV91", "HoTen": "Sai khoa", "MaKhoa": "XXX"},
    {"MaSV": "SV92", "HoTen": "Trung email", "Email": "an@uni.edu"},
    {"MaSV": "SV93", "HoTen": None},
    {"MaSV": "SV94", "HoTen": "Diem sai", "DiemTB": 11},
]
for t in tests:
    try:
        insert_sinhvien(t)
    except ConstraintError as e:
        print("  [BỊ CHẶN]", e)

# Thêm nhiều dòng 1 lúc (không kiểm tra): pd.concat([df, df_moi], ignore_index=True)
# Thêm 1 dòng nhanh: df.loc[len(df)] = [giá trị theo đúng thứ tự cột]

# UPDATE ... SET ... WHERE ...
sinhvien.loc[sinhvien["MaSV"] == "SV01", "DiemTB"] = 8.0
ketqua.loc[(ketqua["MaMH"] == "TOAN") & (ketqua["Diem"] < 10), "Diem"] += 0.5
print("  UPDATE: SV01 DiemTB =", sinhvien.loc[sinhvien["MaSV"] == "SV01", "DiemTB"].iloc[0])

# DELETE ... WHERE ...   (ON DELETE CASCADE: xóa SV thì xóa luôn kết quả của SV đó)
xoa = "SV07"
sinhvien = sinhvien[sinhvien["MaSV"] != xoa].reset_index(drop=True)
ketqua = ketqua[ketqua["MaSV"].isin(sinhvien["MaSV"])].reset_index(drop=True)
print(f"  DELETE {xoa} (cascade) -> SINHVIEN còn {len(sinhvien)} dòng, KETQUA còn {len(ketqua)} dòng")
# ON DELETE SET NULL: xóa khoa thì MaKhoa của SV thành NULL
# sinhvien.loc[~sinhvien["MaKhoa"].isin(khoa["MaKhoa"]), "MaKhoa"] = None

print("\nKiểm tra lại sau khi sửa:", validate_all())

# %% 4. QUAN HỆ
title("4. QUAN HỆ")
# 1 - nhiều: mỗi KHOA có nhiều SINHVIEN (đếm số SV mỗi khoa)
print("KHOA (1) - (n) SINHVIEN:")
print(sinhvien.groupby("MaKhoa")["MaSV"].apply(list))
# Kiểm tra quan hệ khi merge: validate="one_to_many" báo lỗi nếu bên trái bị trùng khóa
kh_sv = khoa.merge(sinhvien, on="MaKhoa", how="inner", validate="one_to_many")
print("merge validate='one_to_many': OK,", len(kh_sv), "dòng")

# nhiều - nhiều: SINHVIEN - MONHOC thông qua bảng trung gian KETQUA
print("\nSINHVIEN (n) - (n) MONHOC qua KETQUA:")
print("  Mỗi SV học các môn:", ketqua.groupby("MaSV")["MaMH"].unique().to_dict())
print("  Mỗi môn có các SV :", ketqua.groupby("MaMH")["MaSV"].unique().to_dict())

# Đặt khóa chính làm index (tra cứu nhanh theo khóa)
sv_idx = sinhvien.set_index("MaSV")
print("\nTra cứu theo khóa chính sv_idx.loc['SV02']:\n", sv_idx.loc["SV02"])
print("Index là duy nhất (PK hợp lệ):", sv_idx.index.is_unique)

# %% 5. LƯU / ĐỌC BẢNG
title("5. LƯU BẢNG RA CSV")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals()
                   else os.getcwd(), "outputs", "db")
os.makedirs(out, exist_ok=True)
for name, t in [("khoa", khoa), ("monhoc", monhoc), ("sinhvien", sinhvien), ("ketqua", ketqua)]:
    t.to_csv(os.path.join(out, name + ".csv"), index=False)
print("Đã lưu vào", out)
# Đọc lại: sinhvien = pd.read_csv("outputs/db/sinhvien.csv", parse_dates=["NgaySinh"])



# ######################################################################
# db_2_queries_join_groupby.py
# ######################################################################
# DB 2 - TRUY VẤN BẰNG PANDAS: TRUY VẤN ĐƠN, JOIN (merge), GROUP BY
#  A. Truy vấn đơn : chọn cột, đổi tên, lọc, sắp xếp, distinct, top N, LIKE, NULL, CASE WHEN
#  B. JOIN         : inner / left / right / outer, 3-4 bảng, anti-join, khác tên cột, concat
#  C. GROUP BY     : count/sum/mean/min/max, nhiều hàm, HAVING, nhiều cột, pivot_table, crosstab
#  D. "Truy vấn lồng": so với trung bình, max mỗi nhóm, NOT IN, top 1 mỗi nhóm
#  E. Áp dụng JOIN + GROUP BY lên file dữ liệu của đề (config.DATA_PATH)
# Chạy:  python db_2_queries_join_groupby.py
# (Mỗi lệnh có comment "SQL:" tương đương để dễ hiểu, không cần chạy SQL.)
# %% setup
import numpy as np
import pandas as pd

khoa = pd.DataFrame({
    "MaKhoa": ["CNTT", "KT", "NN", "CK", "SP"],
    "TenKhoa": ["Cong nghe thong tin", "Kinh te", "Ngoai ngu", "Co khi", "Su pham"],
})
monhoc = pd.DataFrame({
    "MaMH": ["CSDL", "PTDL", "TOAN", "ANH", "KTVM", "TRIET"],
    "TenMH": ["Co so du lieu", "Phan tich du lieu", "Toan cao cap", "Tieng Anh",
              "Kinh te vi mo", "Triet hoc"],
    "SoTinChi": [3, 3, 4, 2, 3, 2],
})
sinhvien = pd.DataFrame({
    "MaSV": ["SV01", "SV02", "SV03", "SV04", "SV05", "SV06", "SV07", "SV08"],
    "HoTen": ["Nguyen Van An", "Tran Thi Binh", "Le Van Cuong", "Pham Thi Dung",
              "Hoang Van Em", "Vu Thi Giang", "Dang Van Hung", "Bui Thi Lan"],
    "GioiTinh": ["Nam", "Nu", "Nam", "Nu", "Nam", "Nu", "Nam", "Nu"],
    "NgaySinh": pd.to_datetime(["2003-05-12", "2004-01-20", "2003-11-02", "2004-07-15",
                                "2002-03-30", "2003-09-09", "2004-12-25", "2003-06-18"]),
    "DiemTB": [7.8, 8.5, 6.2, 9.1, 5.4, 7.0, 4.8, np.nan],
    "MaKhoa": ["CNTT", "CNTT", "KT", "KT", "NN", "CNTT", "CK", None],
})
ketqua = pd.DataFrame(
    [["SV01", "CSDL", 8.0], ["SV01", "PTDL", 7.5], ["SV01", "TOAN", 6.0],
     ["SV02", "CSDL", 9.0], ["SV02", "PTDL", 8.5], ["SV02", "ANH", 7.0],
     ["SV03", "KTVM", 6.5], ["SV03", "TOAN", 3.5], ["SV04", "KTVM", 9.5],
     ["SV04", "ANH", 8.0], ["SV05", "ANH", 5.0], ["SV05", "CSDL", 4.0],
     ["SV06", "CSDL", 7.0], ["SV06", "PTDL", 6.5], ["SV07", "TOAN", 4.5]],
    columns=["MaSV", "MaMH", "Diem"])

# %% A. TRUY VẤN ĐƠN
title("A. TRUY VẤN ĐƠN")
print(sinhvien)                                                     # SQL: SELECT * FROM SINHVIEN

print(sinhvien[["MaSV", "HoTen", "DiemTB"]])                       # SELECT MaSV, HoTen, DiemTB
print(sinhvien[["MaSV", "HoTen"]].rename(columns={"HoTen": "HoVaTen"}))   # AS (alias)

q = sinhvien[sinhvien["DiemTB"] >= 7].sort_values("DiemTB", ascending=False)
print("\nDiemTB >= 7, giảm dần:\n", q[["MaSV", "HoTen", "DiemTB"]])   # WHERE ... ORDER BY ... DESC

print(sinhvien[sinhvien["DiemTB"].between(5, 8)])                  # BETWEEN 5 AND 8
print(sinhvien[sinhvien["MaKhoa"].isin(["CNTT", "KT"])])           # IN ('CNTT','KT')
print(sinhvien[~sinhvien["MaKhoa"].isin(["CNTT", "KT"])])          # NOT IN
print(sinhvien[sinhvien["HoTen"].str.startswith("Nguyen")])        # LIKE 'Nguyen%'
print(sinhvien[sinhvien["HoTen"].str.contains("Thi", case=False)])  # LIKE '%Thi%'
print(sinhvien[sinhvien["MaKhoa"].isnull()])                       # IS NULL
print(sinhvien[(sinhvien["GioiTinh"] == "Nu") &                     # AND / OR (nhớ ngoặc)
               ((sinhvien["DiemTB"] > 8) | (sinhvien["MaKhoa"] == "CNTT"))])
print(sinhvien.query("DiemTB > 7 and GioiTinh == 'Nam'"))          # viết kiểu câu điều kiện

print("DISTINCT MaKhoa:", sinhvien["MaKhoa"].dropna().unique())    # SELECT DISTINCT
print("COUNT DISTINCT:", sinhvien["MaKhoa"].nunique())
print(sinhvien.drop_duplicates(subset=["MaKhoa", "GioiTinh"])[["MaKhoa", "GioiTinh"]])

print("\nTop 3 điểm cao nhất:\n", sinhvien.nlargest(3, "DiemTB")[["HoTen", "DiemTB"]])  # TOP 3 / LIMIT 3
print(sinhvien.sort_values("DiemTB", ascending=False).head(3))      # cách khác

# Cột tính toán + CASE WHEN
sv = sinhvien.copy()
sv["Tuoi"] = 2025 - sv["NgaySinh"].dt.year                           # YEAR(NgaySinh)
sv["XepLoai"] = np.select(
    [sv["DiemTB"] >= 8, sv["DiemTB"] >= 6.5, sv["DiemTB"] >= 5, sv["DiemTB"].isnull()],
    ["Gioi", "Kha", "Trung binh", "Chua co"], default="Yeu")
print(sv[["HoTen", "Tuoi", "DiemTB", "XepLoai"]])
print("Tổng số SV:", len(sinhvien), "| Điểm TB chung:", round(sinhvien["DiemTB"].mean(), 2))  # COUNT(*), AVG

# %% B. JOIN (pd.merge)
title("B. JOIN")
# INNER JOIN: chỉ giữ dòng khớp ở CẢ 2 bảng (SV08 không có khoa, khoa SP không có SV -> bị loại)
inner = pd.merge(sinhvien, khoa, on="MaKhoa", how="inner")
print("INNER JOIN SINHVIEN-KHOA:\n", inner[["MaSV", "HoTen", "TenKhoa"]])

# LEFT JOIN: giữ TẤT CẢ dòng bảng trái; không khớp thì cột bảng phải = NaN
left = sinhvien.merge(khoa, on="MaKhoa", how="left")
print("\nLEFT JOIN (SV08 có TenKhoa = NaN):\n", left[["MaSV", "HoTen", "TenKhoa"]])

# RIGHT JOIN: giữ tất cả dòng bảng phải (khoa SP vẫn hiện)
right = sinhvien.merge(khoa, on="MaKhoa", how="right")
print("\nRIGHT JOIN:\n", right[["MaKhoa", "TenKhoa", "HoTen"]])

# FULL OUTER JOIN + indicator để biết dòng đến từ đâu
outer = sinhvien.merge(khoa, on="MaKhoa", how="outer", indicator=True)
print("\nOUTER JOIN:\n", outer[["MaSV", "MaKhoa", "TenKhoa", "_merge"]])

# JOIN 3 bảng: bảng điểm chi tiết
bangdiem = (ketqua
            .merge(sinhvien[["MaSV", "HoTen", "MaKhoa"]], on="MaSV")
            .merge(monhoc, on="MaMH"))
print("\nJOIN 3 bảng KETQUA-SINHVIEN-MONHOC:\n",
      bangdiem[["HoTen", "TenMH", "SoTinChi", "Diem"]].sort_values(["HoTen", "TenMH"]))

# JOIN 4 bảng + WHERE: điểm CSDL của SV khoa CNTT
full = bangdiem.merge(khoa, on="MaKhoa")
print("\nĐiểm CSDL của SV khoa CNTT:\n",
      full[(full["MaKhoa"] == "CNTT") & (full["MaMH"] == "CSDL")][["HoTen", "TenKhoa", "TenMH", "Diem"]])

# ANTI JOIN: SV chưa có kết quả thi nào  (LEFT JOIN ... WHERE b.key IS NULL)
a = sinhvien.merge(ketqua[["MaSV"]].drop_duplicates(), on="MaSV", how="left", indicator=True)
print("\nSV chưa thi môn nào:\n", a[a["_merge"] == "left_only"][["MaSV", "HoTen"]])
# Cách ngắn: sinhvien[~sinhvien["MaSV"].isin(ketqua["MaSV"])]
print("Môn chưa ai thi:\n", monhoc[~monhoc["MaMH"].isin(ketqua["MaMH"])])

# Tên cột khóa KHÁC nhau giữa 2 bảng: left_on / right_on
k2 = khoa.rename(columns={"MaKhoa": "Ma"})
print("\nleft_on/right_on:\n", sinhvien.merge(k2, left_on="MaKhoa", right_on="Ma").head(3))

# Trùng tên cột ngoài khóa -> suffixes
# df1.merge(df2, on="id", suffixes=("_trai", "_phai"))
# JOIN theo index: df1.join(df2.set_index("MaKhoa"), on="MaKhoa")
# CROSS JOIN (mọi tổ hợp): khoa.merge(monhoc, how="cross")
# UNION ALL (nối dọc 2 bảng cùng cột): pd.concat([df1, df2], ignore_index=True)
# UNION (bỏ trùng): pd.concat([df1, df2]).drop_duplicates()

# %% C. GROUP BY
title("C. GROUP BY")
# Đếm số SV mỗi khoa (LEFT JOIN từ KHOA để khoa 0 SV vẫn hiện)
so_sv = (khoa.merge(sinhvien, on="MaKhoa", how="left")
             .groupby(["MaKhoa", "TenKhoa"])["MaSV"].count()            # count bỏ qua NaN
             .reset_index(name="SoSinhVien")
             .sort_values("SoSinhVien", ascending=False))
print("Số SV mỗi khoa:\n", so_sv)

print("\nvalue_counts (đếm nhanh):\n", sinhvien["MaKhoa"].value_counts(dropna=False))

# Nhiều hàm thống kê theo môn
tk_mon = (bangdiem.groupby(["MaMH", "TenMH"])["Diem"]
          .agg(["count", "mean", "max", "min"])
          .round(2).sort_values("mean", ascending=False))
print("\nThống kê điểm theo môn:\n", tk_mon)

# Named aggregation: tự đặt tên cột kết quả
tk_sv = bangdiem.groupby("HoTen").agg(
    SoMon=("MaMH", "count"),
    DiemTB=("Diem", "mean"),
    DiemMax=("Diem", "max"),
    TongTinChi=("SoTinChi", "sum"),
).round(2)
print("\nThống kê theo SV:\n", tk_sv)

# HAVING: lọc SAU khi group by (khoa có >= 2 SV)
g = sinhvien.groupby("MaKhoa").agg(SoSV=("MaSV", "count"), TB=("DiemTB", "mean")).round(2)
print("\nHAVING COUNT >= 2:\n", g[g["SoSV"] >= 2])
# Cách khác: sinhvien.groupby("MaKhoa").filter(lambda x: len(x) >= 2)   -> trả về các dòng gốc

# Điểm TB có trọng số tín chỉ của mỗi SV
bangdiem["Diem_x_TC"] = bangdiem["Diem"] * bangdiem["SoTinChi"]
w = bangdiem.groupby("HoTen")[["Diem_x_TC", "SoTinChi"]].sum()
w["DiemTB_TinChi"] = (w["Diem_x_TC"] / w["SoTinChi"]).round(2)
print("\nĐiểm TB theo tín chỉ:\n", w.sort_values("DiemTB_TinChi", ascending=False))

# Group by NHIỀU cột + unstack thành bảng 2 chiều
g2 = sinhvien.groupby(["MaKhoa", "GioiTinh"]).size()
print("\nGroup by MaKhoa, GioiTinh:\n", g2)
print(g2.unstack(fill_value=0))

# pivot_table & crosstab
print("\npivot_table (DiemTB TB theo khoa x giới tính):\n",
      pd.pivot_table(sinhvien, values="DiemTB", index="MaKhoa", columns="GioiTinh",
                     aggfunc="mean", margins=True).round(2))
print("\ncrosstab (đếm):\n", pd.crosstab(sinhvien["MaKhoa"], sinhvien["GioiTinh"], margins=True))

# Đếm có điều kiện: số đạt (>=5) / trượt mỗi môn
dat = bangdiem.assign(Dat=bangdiem["Diem"] >= 5).groupby("MaMH")["Dat"].agg(
    SoDat="sum", SoTruot=lambda s: (~s).sum())
print("\nĐạt / trượt mỗi môn:\n", dat)

# transform: thêm cột TB của nhóm vào từng dòng; rank trong nhóm
bangdiem["TB_Mon"] = bangdiem.groupby("MaMH")["Diem"].transform("mean").round(2)
bangdiem["Hang_trong_mon"] = bangdiem.groupby("MaMH")["Diem"].rank(ascending=False, method="min")
print(bangdiem[["HoTen", "MaMH", "Diem", "TB_Mon", "Hang_trong_mon"]].sort_values(["MaMH", "Hang_trong_mon"]))

# %% D. TRUY VẤN LỒNG (subquery)
title("D. TRUY VẤN LỒNG")
tb = sinhvien["DiemTB"].mean()
print(f"SV có DiemTB > TB chung ({tb:.2f}):\n", sinhvien[sinhvien["DiemTB"] > tb][["HoTen", "DiemTB"]])

csdl = bangdiem[bangdiem["MaMH"] == "CSDL"]
print("\nSV điểm CSDL cao nhất:\n", csdl[csdl["Diem"] == csdl["Diem"].max()][["HoTen", "Diem"]])

da_hoc_csdl = ketqua.loc[ketqua["MaMH"] == "CSDL", "MaSV"]
print("\nSV chưa học CSDL (NOT IN):\n", sinhvien[~sinhvien["MaSV"].isin(da_hoc_csdl)][["MaSV", "HoTen"]])

# Top 1 mỗi nhóm: SV điểm cao nhất mỗi môn
top1 = bangdiem.loc[bangdiem.groupby("MaMH")["Diem"].idxmax(), ["MaMH", "HoTen", "Diem"]]
print("\nĐiểm cao nhất mỗi môn:\n", top1)
# Top 2 mỗi nhóm: bangdiem.sort_values("Diem", ascending=False).groupby("MaMH").head(2)

tb_khoa = sinhvien.groupby("MaKhoa")["DiemTB"].mean()
print(f"\nKhoa có điểm TB cao nhất: {tb_khoa.idxmax()} ({tb_khoa.max():.2f})")

# %% E. ÁP DỤNG LÊN DỮ LIỆU CỦA ĐỀ
title("E. JOIN + GROUP BY TRÊN FILE DỮ LIỆU CỦA ĐỀ")
df = load_data()
cat = pick_category_col(df)
num = pick_numeric_col(df)
print(f"Cột phân loại: '{cat}', cột số: '{num}'")

# Tạo bảng "danh mục" từ cột phân loại (giống tách bảng cha) rồi JOIN ngược lại
dm = (df.groupby(cat)[num].agg(SoLuong="count", TB_Nhom="mean").round(2)
        .reset_index())
dm.insert(0, "Ma_" + cat, range(1, len(dm) + 1))                    # khóa chính tự tăng
print("Bảng danh mục:\n", dm)
df_join = df.merge(dm, on=cat, how="left")
df_join["Tren_TB_Nhom"] = df_join[num] > df_join["TB_Nhom"]
print("\nSau JOIN:\n", df_join[[cat, num, "Ma_" + cat, "TB_Nhom", "Tren_TB_Nhom"]].head())

# Group by + HAVING trên dữ liệu đề
g = df.groupby(cat)[num].agg(["count", "mean", "min", "max"]).round(2)
print(f"\nGROUP BY {cat}:\n", g)
print(f"\nHAVING mean > TB chung ({df[num].mean():.2f}):\n", g[g["mean"] > df[num].mean()])



# ######################################################################
# db_3_sql_exam.py
# ######################################################################
# DB 3 - SQL THẬT (Part 1 của đề): chạy thử các file trong thư mục sql/ mà KHÔNG cần cài SQL Server.
#   sql/1_create_database.sql   : CREATE DATABASE, CREATE TABLE, PK, FK, CHECK, DEFAULT, UNIQUE
#   sql/2_insert_sample_data.sql: dữ liệu mẫu
#   sql/3_queries.sql           : các câu truy vấn, mỗi câu có dòng tiêu đề "-- Q1. ...", "-- Q2. ..." 
# Các file .sql viết bằng T-SQL (SQL Server). File này chạy CHÍNH các file đó trên SQLite
# (có sẵn trong Python) sau khi chuyển vài cú pháp riêng của SQL Server:
#   bỏ GO / CREATE DATABASE / USE, đổi "SELECT TOP n" thành "LIMIT n", thêm hàm YEAR(), MONTH(), DAY(), ISNULL(), LEN(), GETDATE().
# ĐỀ MỚI: sửa 3 file trong sql/, đặt DE_MAU = False (xem HUONG_DAN_DE_MOI.md, mục 3).
# Chạy:  python db_3_sql_exam.py
# %% setup
import os
import re
import sqlite3

import pandas as pd

SQL_DIR = "sql"
# Đề mẫu (Sales DB) có sẵn phần kiểm tra ràng buộc + tự chấm kết quả.
# ĐỀ MỚI: đổi thành False (các kiểm tra đó chỉ đúng với bảng Customers/Orders/... của đề mẫu).
DE_MAU = True
# Đề cho dữ liệu dạng CSV thay vì file INSERT: khai báo {"TenBang": "data/file.csv"}.
# Bảng sẽ được nạp SAU khi chạy 1_create_database.sql (nếu bảng chưa có thì tự tạo theo cột của CSV).
CSV_TABLES = {}


def read_sql_file(name):
    with open(_resolve(f"{SQL_DIR}/{name}"), encoding="utf-8") as f:
        return f.read()


def tsql_to_sqlite(sql):
    """Chuyển các cú pháp riêng của SQL Server sang SQLite."""
    sql = re.sub(r"--\s*\[SQLSERVER-ONLY-BEGIN\].*?--\s*\[SQLSERVER-ONLY-END\]", "", sql, flags=re.S)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.S)                 # bỏ comment /* */
    sql = re.sub(r"--[^\n]*", "", sql)                               # bỏ comment --
    sql = re.sub(r"^\s*GO\s*$", "", sql, flags=re.M | re.I)          # bỏ GO
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    out = []
    for s in statements:
        if re.match(r"(CREATE\s+DATABASE|USE\s|IF\s+DB_ID|DECLARE\s)", s, flags=re.I):
            continue                                                 # lệnh chỉ có trên SQL Server
        m = re.match(r"SELECT\s+TOP\s+(\d+)\s+", s, flags=re.I)
        if m:                                                        # SELECT TOP n ... -> ... LIMIT n
            s = "SELECT " + s[m.end():] + f" LIMIT {m.group(1)}"
        out.append(s)
    return out


def connect():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")                         # SQLite mặc định TẮT kiểm tra FK
    conn.create_function("YEAR", 1, lambda d: int(str(d)[:4]) if d else None)
    conn.create_function("MONTH", 1, lambda d: int(str(d)[5:7]) if d else None)
    conn.create_function("DAY", 1, lambda d: int(str(d)[8:10]) if d else None)
    conn.create_function("ISNULL", 2, lambda x, y: y if x is None else x)
    conn.create_function("LEN", 1, lambda x: None if x is None else len(str(x).rstrip()))
    conn.create_function("GETDATE", 0, lambda: __import__("datetime").date.today().isoformat())
    return conn


conn = connect()

# %% Câu 1: tạo bảng + dữ liệu mẫu
title("PART 1 - CÂU 1: TẠO DATABASE, BẢNG, PK, FK")


def run_script(name):
    for stmt in tsql_to_sqlite(read_sql_file(name)):
        try:
            conn.execute(stmt)
        except sqlite3.Error as e:
            print(f"\nLỖI trong {name}: {e}\nCâu lệnh:\n{stmt}\n")
            raise


run_script("1_create_database.sql")
if os.path.exists(_resolve(f"{SQL_DIR}/2_insert_sample_data.sql")):
    run_script("2_insert_sample_data.sql")
for table, path in CSV_TABLES.items():                               # dữ liệu đề cho dạng CSV
    pd.read_csv(_resolve(path)).to_sql(table, conn, if_exists="append", index=False)
conn.commit()

tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY rowid")]
for t in tables:
    n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    fks = conn.execute(f"PRAGMA foreign_key_list({t})").fetchall()
    fk_txt = ", ".join(f"{r[3]} -> {r[2]}.{r[4]}" for r in fks) or "(không có)"
    print(f"{t:<14} {n:>4} dòng | FK: {fk_txt}")

# %% Kiểm tra ràng buộc hoạt động (đều phải bị TỪ CHỐI)
if DE_MAU:
    title("KIỂM TRA RÀNG BUỘC (các lệnh sai phải bị từ chối)")
    bad = [
        ("Trùng khóa chính", "INSERT INTO Customers (CustomerID, CompanyName) VALUES (1, 'Dup')"),
        ("FK sai: khách 999 không tồn tại",
         "INSERT INTO Orders (OrderID, CustomerID, EmployeeID, OrderDate, Status) "
         "VALUES (99999, 999, 1, '2024-01-01', 'Pending')"),
        ("CHECK: Quantity <= 0",
         "INSERT INTO OrderDetails VALUES (99, 10248, 3, 0, 10.00, 0)"),
        ("CHECK: Discount > 1",
         "INSERT INTO OrderDetails VALUES (99, 10248, 3, 1, 10.00, 1.5)"),
        ("NOT NULL: thiếu ProductName", "INSERT INTO Products (ProductID, Price) VALUES (99, 1)"),
        ("Xóa khách hàng đang có đơn (FK chặn)", "DELETE FROM Customers WHERE CustomerID = 1"),
    ]
    for label, stmt in bad:
        try:
            conn.execute(stmt)
            conn.rollback()
            raise AssertionError(f"Ràng buộc KHÔNG chặn được: {label}")
        except sqlite3.IntegrityError as e:
            print(f"OK - bị từ chối: {label:<40} ({e})")

# %% Các câu truy vấn (tiêu đề lấy từ dòng "-- Q1. ..." trong 3_queries.sql)
query_sql = read_sql_file("3_queries.sql")
query_titles = re.findall(r"^--\s*(Q\d+\..*)$", query_sql, flags=re.M)
queries = tsql_to_sqlite(query_sql)
if len(query_titles) != len(queries):
    print(f"(Có {len(queries)} câu lệnh nhưng {len(query_titles)} dòng tiêu đề '-- Qn. ...': tiêu đề có thể lệch)")

results, errors = {}, []
for i, q in enumerate(queries, start=1):
    name = query_titles[i - 1] if i <= len(query_titles) else f"Câu {i}"
    title(name)
    try:
        if re.match(r"(SELECT|WITH)\b", q, flags=re.I):
            df = pd.read_sql_query(q, conn)
            results[i] = df
            print(df.to_string(index=False))
            print(f"({len(df)} dòng)")
        else:
            conn.execute(q)
            print("OK (lệnh không phải SELECT)")
    except Exception as e:                                           # báo lỗi rồi chạy tiếp câu sau
        errors.append(name)
        print(f"LỖI: {e}\nCâu lệnh:\n{q}")

# %% Tự kiểm tra kết quả theo đúng yêu cầu đề
if DE_MAU and not errors:
    title("TỰ KIỂM TRA KẾT QUẢ")
    r = results
    assert list(r[1].columns) == ["OrderID", "OrderDate", "CustomerID", "Status"]
    assert r[1]["OrderDate"].str[:4].eq("2023").all() and r[1]["OrderDate"].is_monotonic_decreasing
    assert r[2].loc[r[2]["CompanyName"] == "Hanoi Coffee Co", "Total_Orders"].item() == 0
    assert r[2]["Total_Orders"].is_monotonic_decreasing and len(r[2]) == 8
    assert len(r[3]) == 5 and r[3]["Total_Quantity_Sold"].is_monotonic_decreasing
    assert "Buchanan" not in r[4]["LastName"].values and r[4]["Total_Revenue"].is_monotonic_decreasing
    assert (r[5]["Discount"] > 0.1).all() and 0.1 not in r[5]["Discount"].round(2).values
    assert r[6][["Year", "Month"]].apply(tuple, axis=1).is_monotonic_increasing
    assert set(r[7]["Country"]) == {"Germany", "Mexico", "USA"}
    assert set(r[8]["ProductName"]) == {"Pavlova", "Ikura"}
    assert "Vietnam" not in r[9]["Country"].values
    assert (r[10]["OrderID"] == 10248).all() and r[10]["ProductName"].is_monotonic_increasing

    # Đối chiếu Q9 bằng pandas (tính lại từ đầu, độc lập với SQL)
    od = pd.read_sql_query("SELECT * FROM OrderDetails", conn)
    orders = pd.read_sql_query("SELECT * FROM Orders", conn)
    cust = pd.read_sql_query("SELECT * FROM Customers", conn)
    od["rev"] = od["Quantity"] * od["UnitPrice"]
    per_order = orders.merge(od.groupby("OrderID")["rev"].sum(), on="OrderID", how="left").fillna({"rev": 0})
    per_order = per_order.merge(cust[["CustomerID", "Country"]], on="CustomerID")
    check = per_order.groupby("Country").agg(rev=("rev", "sum"), n=("OrderID", "nunique"))
    check = (check["rev"] / check["n"]).round(2)
    got = r[9].set_index("Country")["Average_Order_Value"]
    assert (check.reindex(got.index) - got).abs().max() < 0.01
    print("Tất cả 10 câu đúng yêu cầu đề (cột, lọc, sắp xếp, trường hợp 0 đơn, > 10%, ...).")

conn.close()
if errors:
    print("\nCÁC CÂU BỊ LỖI:", errors)
    raise SystemExit(1)



# ######################################################################
# 01_load_overview.py
# ######################################################################
# 01 - LOAD DỮ LIỆU & TỔNG QUAN
#  - Tổng số bản ghi, số lượng cột, danh sách cột
#  - Kiểu dữ liệu, giá trị thiếu, trùng lặp
#  - MIN / MAX (và describe) của các cột số
# Chạy:  python 01_load_overview.py
# %% setup
import pandas as pd

# %% 1. Load dữ liệu
title("1. LOAD DỮ LIỆU")
df = load_data()                     # = pd.read_csv(config.DATA_PATH)
print(df.head())                     # 5 dòng đầu
# df.tail(), df.sample(5)            # 5 dòng cuối / ngẫu nhiên

# %% 2. Tổng số bản ghi, số cột, danh sách cột
title("2. KÍCH THƯỚC & DANH SÁCH CỘT")
n_rows, n_cols = df.shape
print("Tổng số bản ghi (dòng):", n_rows)        # hoặc len(df)
print("Số lượng cột          :", n_cols)        # hoặc len(df.columns)
print("Danh sách cột         :", list(df.columns))

# %% 3. Kiểu dữ liệu, giá trị thiếu, trùng lặp
title("3. KIỂU DỮ LIỆU / MISSING / DUPLICATE")
df.info()
info = pd.DataFrame({
    "dtype": df.dtypes.astype(str),
    "so_gia_tri_khac_nhau": df.nunique(),
    "so_missing": df.isnull().sum(),
    "ti_le_missing_%": (df.isnull().mean() * 100).round(2),
})
print(info)
print("Số dòng trùng lặp:", df.duplicated().sum())

numeric = num_cols(df)
categorical = cat_cols(df)
print("\nCột số     :", numeric)
print("Cột phân loại/chữ:", categorical)

# %% 4. MIN / MAX của các cột số
title("4. MIN / MAX CÁC CỘT SỐ")
min_max = pd.DataFrame({
    "min": df[numeric].min(),
    "max": df[numeric].max(),
    "mean": df[numeric].mean().round(2),
    "median": df[numeric].median(),
})
min_max["range (max-min)"] = min_max["max"] - min_max["min"]
print(min_max)

# Cách in từng cột (nếu đề yêu cầu in dạng câu)
for c in numeric:
    print(f"  - {c}: min = {df[c].min()}, max = {df[c].max()}")

# %% 5. Thống kê mô tả đầy đủ
title("5. DESCRIBE")
print(df.describe().T)                          # cột số
if categorical:
    print(df[categorical].describe().T)         # cột chữ: count, unique, top, freq
    for c in categorical:
        if df[c].nunique() <= 15:
            print(f"\nvalue_counts của '{c}':\n{df[c].value_counts(dropna=False)}")



# ######################################################################
# 02_new_columns.py
# ######################################################################
# 02 - TẠO CỘT MỚI
#  a) Ghép giá trị các cột đang có (string concat)
#  b) Công thức từ các cột số (+ - * /)
#  c) apply một hàm (lên 1 cột hoặc theo từng dòng axis=1)
#  d) np.where / np.select / map / lambda / cột ngày tháng / groupby-transform
# Chạy:  python 02_new_columns.py
# %% setup
import numpy as np
import pandas as pd

df = load_data()
numeric = num_cols(df)
categorical = cat_cols(df)

# %% a) GHÉP CỘT (concat chuỗi)
title("a) GHÉP CỘT")
if len(config.CONCAT_COLS or []) == 2 and all(c in df.columns for c in config.CONCAT_COLS):
    c1, c2 = config.CONCAT_COLS
else:                                         # tự chọn 2 cột đầu tiên (ưu tiên cột chữ)
    c1, c2 = (categorical + numeric)[:2]
# Cách 1: dùng toán tử +   (astype(str) để ghép được cả cột số)
df["ghep_cot"] = df[c1].astype(str) + " " + df[c2].astype(str)
# Cách 2: str.cat
df["ghep_cot_2"] = df[c1].astype(str).str.cat(df[c2].astype(str), sep=" - ")
# Cách 3: apply theo dòng
df["ghep_cot_3"] = df.apply(lambda r: f"{r[c1]}_{r[c2]}", axis=1)
print(df[[c1, c2, "ghep_cot", "ghep_cot_2", "ghep_cot_3"]].head())
# Ví dụ cụ thể với data mẫu:  df["full_name"] = df["last_name"] + " " + df["first_name"]

# %% b) CÔNG THỨC từ các cột số
title("b) CÔNG THỨC")
a, b = numeric[0], numeric[1]
df["tong_ab"] = df[a] + df[b]
df["ti_le_ab"] = df[a] / df[b].replace(0, np.nan)     # tránh chia cho 0
df["tb_cac_cot_so"] = df[numeric].mean(axis=1)         # trung bình theo dòng
print(df[[a, b, "tong_ab", "ti_le_ab", "tb_cac_cot_so"]].head())
# Ví dụ cụ thể: df["avg_score"] = (df["math_score"] + df["english_score"]) / 2
#               df["BMI"] = df["weight"] / (df["height"] / 100) ** 2
#               df["revenue"] = df["price"] * df["quantity"]

# %% c) APPLY một hàm
title("c) APPLY HÀM")
num_main = config.NUMERIC_COL if config.NUMERIC_COL in df.columns else numeric[0]
mean_val = df[num_main].mean()


def xep_loai(x):
    """Hàm tự viết: chuyển 1 giá trị số thành nhãn."""
    if pd.isna(x):
        return "Khong ro"
    if x >= mean_val + df[num_main].std():
        return "Cao"
    if x >= mean_val:
        return "Kha"
    return "Thap"


df["xep_loai"] = df[num_main].apply(xep_loai)          # apply lên 1 cột (Series)
df["binh_phuong"] = df[num_main].apply(lambda x: x ** 2)


def ham_theo_dong(row):
    """apply theo từng dòng (axis=1): dùng được nhiều cột cùng lúc."""
    return row[a] * 0.6 + row[b] * 0.4


df["diem_trong_so"] = df.apply(ham_theo_dong, axis=1)
print(df[[num_main, "xep_loai", "binh_phuong", "diem_trong_so"]].head())
print(df["xep_loai"].value_counts())

# Ví dụ thang điểm chữ (data điểm 0-10):
# def diem_chu(x): return "A" if x >= 8.5 else "B" if x >= 7 else "C" if x >= 5.5 else "D" if x >= 4 else "F"
# df["grade"] = df["final_score"].apply(diem_chu)

# %% d) np.where / np.select / map
title("d) np.where / np.select / map")
df["tren_tb"] = np.where(df[num_main] >= mean_val, "Tren TB", "Duoi TB")
conds = [df[num_main] < df[num_main].quantile(0.33),
         df[num_main] < df[num_main].quantile(0.66)]
df["muc_do"] = np.select(conds, ["Thap", "Trung binh"], default="Cao")
print(df[[num_main, "tren_tb", "muc_do"]].head())

# map bằng dict (đổi giá trị chữ -> số / chữ khác)
cat_main = config.CATEGORY_COL if config.CATEGORY_COL in df.columns else categorical[0]
mapping = {v: i for i, v in enumerate(df[cat_main].dropna().unique())}
df[cat_main + "_code"] = df[cat_main].map(mapping)
print("mapping:", mapping)
# Ví dụ: df["gender_num"] = df["gender"].map({"Nam": 1, "Nu": 0})

# %% e) Cột ngày tháng (nếu có)
title("e) CỘT NGÀY THÁNG")
date_cols = [c for c in df.columns if "date" in c.lower() or "ngay" in c.lower()]
for c in date_cols:
    df[c] = pd.to_datetime(df[c], errors="coerce")
    df[c + "_year"] = df[c].dt.year
    df[c + "_month"] = df[c].dt.month
    df[c + "_weekday"] = df[c].dt.day_name()
    df[c + "_so_ngay_den_nay"] = (pd.Timestamp("today") - df[c]).dt.days
    print(df[[c, c + "_year", c + "_month", c + "_weekday"]].head())
if not date_cols:
    print("Không có cột ngày tháng.")

# %% f) groupby + transform: thêm cột giá trị trung bình theo nhóm
title("f) GROUPBY-TRANSFORM")
df["tb_theo_nhom"] = df.groupby(cat_main)[num_main].transform("mean")
df["chenh_lech_voi_nhom"] = df[num_main] - df["tb_theo_nhom"]
print(df[[cat_main, num_main, "tb_theo_nhom", "chenh_lech_voi_nhom"]].head())

print("\nSố cột sau khi thêm:", df.shape[1])
# df.to_csv("outputs/data_new_columns.csv", index=False)   # lưu lại nếu đề yêu cầu



# ######################################################################
# 03_convert_types.py
# ######################################################################
# 03 - HÀM CHUYỂN ĐỔI KIỂU DỮ LIỆU
#  - to_categorical : chuyển cột về kiểu category (và mã hóa số)
#  - to_number      : chuyển chuỗi -> số (xử lý "1,234", "12 USD", "N/A"...)
#  - to_bin         : chia cột số thành các khoảng (bin) bằng pd.cut / pd.qcut
#  - category -> number: Label encoding, One-hot (get_dummies)
# Chạy:  python 03_convert_types.py
# %% setup
import numpy as np
import pandas as pd

df = load_data()


# %% CÁC HÀM CHUYỂN ĐỔI
def to_categorical(df, col, order=None):
    """Chuyển 1 cột về kiểu 'category'. order = list thứ tự nếu là biến có thứ bậc."""
    if order is not None:
        df[col] = pd.Categorical(df[col], categories=order, ordered=True)
    else:
        df[col] = df[col].astype("category")
    return df


def to_number(df, col, fill=None):
    """Chuyển chuỗi -> số. Bỏ ký tự không phải số ('1,234 USD' -> 1234).
    Giá trị không đổi được thành NaN (errors='coerce'). fill: 'mean'/'median'/số."""
    s = df[col]
    if not pd.api.types.is_numeric_dtype(s):
        s = (s.astype(str)
              .str.replace(",", "", regex=False)            # bỏ dấu phẩy ngăn cách nghìn
              .str.replace(r"[^0-9.\-eE]", "", regex=True))  # bỏ chữ, ký hiệu tiền...
    s = pd.to_numeric(s, errors="coerce")
    if fill == "mean":
        s = s.fillna(s.mean())
    elif fill == "median":
        s = s.fillna(s.median())
    elif fill is not None:
        s = s.fillna(fill)
    df[col] = s
    return df


def to_bin(df, col, bins=4, labels=None, method="cut", new_col=None):
    """Chia cột số thành nhóm.
    method='cut' : chia theo KHOẢNG GIÁ TRỊ bằng nhau (hoặc bins=list mốc tự đặt)
    method='qcut': chia theo PHÂN VỊ -> mỗi nhóm có số lượng ~ bằng nhau"""
    new_col = new_col or col + "_bin"
    if method == "qcut":
        df[new_col] = pd.qcut(df[col], q=bins, labels=labels, duplicates="drop")
    else:
        df[new_col] = pd.cut(df[col], bins=bins, labels=labels, include_lowest=True)
    return df


def label_encode(df, col, new_col=None):
    """Category -> số nguyên 0,1,2... (giữ NaN = -1)."""
    new_col = new_col or col + "_code"
    df[new_col] = df[col].astype("category").cat.codes
    return df


def one_hot(df, cols, drop_first=False):
    """Category -> nhiều cột 0/1 (one-hot)."""
    return pd.get_dummies(df, columns=cols, drop_first=drop_first, dtype=int)


def convert_dtypes_auto(df, max_unique_cat=20):
    """Tự động: cột chữ ít giá trị -> category; cột chữ nhưng toàn số -> number."""
    for c in df.columns:
        if pd.api.types.is_numeric_dtype(df[c]):
            continue
        as_num = pd.to_numeric(df[c], errors="coerce")
        if as_num.notna().mean() > 0.9:                # >90% đổi được sang số
            df[c] = as_num
        elif df[c].nunique() <= max_unique_cat:
            df[c] = df[c].astype("category")
    return df


# %% DEMO trên dữ liệu
title("KIỂU DỮ LIỆU BAN ĐẦU")
print(df.dtypes)

cat_main = pick_category_col(df)
num_main = pick_numeric_col(df)

title(f"1) to_categorical('{cat_main}')")
df = to_categorical(df, cat_main)
print(df[cat_main].dtype, "| categories:", list(df[cat_main].cat.categories))
# Biến có thứ bậc, ví dụ:
# df = to_categorical(df, "size", order=["S", "M", "L", "XL"])

title("2) to_number")
demo = pd.DataFrame({"gia": ["1,200", "3.5 USD", "N/A", "700đ", None]})
print("Trước:", demo["gia"].tolist())
demo = to_number(demo, "gia", fill="median")
print("Sau  :", demo["gia"].tolist(), demo["gia"].dtype)
# Chuyển cả bảng: các cột số bị đọc thành chữ
# df = to_number(df, "TotalCharges", fill="median")

title(f"3) to_bin('{num_main}')")
# 3a. cut: chia khoảng đều
df = to_bin(df, num_main, bins=config.N_BINS, method="cut", new_col=num_main + "_cut")
# 3b. qcut: chia theo phân vị
labels = ["Q1-Thap", "Q2", "Q3", "Q4-Cao"][:config.N_BINS] if config.N_BINS == 4 else None
df = to_bin(df, num_main, bins=config.N_BINS, labels=labels, method="qcut",
            new_col=num_main + "_qcut")
# 3c. mốc tự đặt + nhãn (ví dụ điểm 0-10)
lo, hi = df[num_main].min(), df[num_main].max()
edges = list(np.linspace(lo, hi, 4))
df = to_bin(df, num_main, bins=edges, labels=["Thap", "Trung binh", "Cao"],
            new_col=num_main + "_nhom")
print(df[[num_main, num_main + "_cut", num_main + "_qcut", num_main + "_nhom"]].head(8))
print("\nSố lượng mỗi bin (cut):\n", df[num_main + "_cut"].value_counts().sort_index())
print("\nSố lượng mỗi bin (qcut):\n", df[num_main + "_qcut"].value_counts().sort_index())
# Ví dụ tuổi: df = to_bin(df, "age", bins=[0, 18, 30, 45, 60, 100],
#                         labels=["<18", "18-30", "31-45", "46-60", "60+"])

title("4) Category -> number")
df = label_encode(df, cat_main)
print(df[[cat_main, cat_main + "_code"]].drop_duplicates().sort_values(cat_main + "_code"))
cats = [c for c in cat_cols(df) if df[c].nunique() <= 10][:2]
print("\nOne-hot các cột:", cats)
print(one_hot(df[cats], cats).head())

title("5) Tự động chuyển kiểu + astype cơ bản")
df = convert_dtypes_auto(df)
# Các lệnh astype hay dùng:
# df["col"] = df["col"].astype(int) / float / str / "category" / bool
# df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)
print(df.dtypes)



# ######################################################################
# 04_correlation.py
# ######################################################################
# 04 - PHÂN TÍCH TƯƠNG QUAN (CORRELATION)
#  - Ma trận tương quan Pearson / Spearman
#  - Tương quan của các biến với biến mục tiêu
#  - Liệt kê các cặp tương quan mạnh nhất + DIỄN GIẢI
#  - Scatter plot cho cặp mạnh nhất
# Chạy:  python 04_correlation.py
# 
# Lý thuyết nhanh (để viết giải thích):
#  * r nằm trong [-1, 1].  r > 0: tương quan thuận; r < 0: tương quan nghịch.
#  * |r| >= 0.7 mạnh; 0.5-0.7 khá mạnh; 0.3-0.5 trung bình; 0.1-0.3 yếu; < 0.1 gần như không.
#  * Pearson đo quan hệ TUYẾN TÍNH; Spearman đo quan hệ đơn điệu (dựa trên thứ hạng, ít bị ngoại lai).
#  * Tương quan KHÔNG phải nhân quả.
#  * Hai biến độc lập tương quan rất cao với nhau (|r|>0.8) => đa cộng tuyến, nên bỏ bớt 1 biến khi hồi quy.
# %% setup
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = load_data()
numeric = [c for c in num_cols(df) if c not in id_like_cols(df)]

# %% 1. Ma trận tương quan
title("1. MA TRẬN TƯƠNG QUAN (Pearson)")
corr = df[numeric].corr(method="pearson")     # "spearman" / "kendall"
print(corr.round(2))

# %% 2. Tương quan với biến mục tiêu
target = config.TARGET_REG if config.TARGET_REG in numeric else numeric[-1]
title(f"2. TƯƠNG QUAN VỚI BIẾN MỤC TIÊU '{target}'")
# bỏ chính target và các cột "rò rỉ" (tính ra từ target, vd passed) khỏi danh sách
leak = [target] + [c for c in config.REG_DROP if c in corr.columns]
corr_t = corr[target].drop(leak).sort_values(key=abs, ascending=False)
for col, r in corr_t.items():
    print(f"  {col:20s} r = {r:+.3f}  -> {corr_strength(r)}")

# Pearson vs Spearman
sp = df[numeric].corr(method="spearman")[target].drop(leak)
print("\nSo sánh Pearson vs Spearman:")
print(pd.DataFrame({"pearson": corr[target].drop(leak), "spearman": sp}).round(3))

# %% 3. Các cặp tương quan mạnh nhất
title("3. TOP CÁC CẶP TƯƠNG QUAN MẠNH NHẤT")
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)        # lấy nửa trên, bỏ đường chéo
pairs = corr.where(mask).stack().dropna().sort_values(key=abs, ascending=False)
for (c1, c2), r in pairs.head(8).items():
    print(f"  {c1} ~ {c2}: r = {r:+.3f} -> {corr_strength(r)}")

high = pairs[pairs.abs() > 0.8]
if len(high):
    print("\n(!) Các cặp |r| > 0.8 có thể gây đa cộng tuyến:", list(high.index))

# %% 4. Biểu đồ: bar tương quan với target + scatter cặp mạnh nhất
fig, ax = plt.subplots(figsize=(8, 5))
corr_t.sort_values().plot(kind="barh", ax=ax,
                          color=["tab:red" if v < 0 else "tab:blue" for v in corr_t.sort_values()])
ax.axvline(0, color="black", lw=0.8)
ax.set_title(f"Hệ số tương quan với '{target}'")
ax.set_xlabel("Pearson r")
show_or_save(fig, "04_corr_with_target")

best = corr_t.index[0]
fig, ax = plt.subplots(figsize=(7, 5))
sns.regplot(data=df, x=best, y=target, ax=ax, scatter_kws={"alpha": 0.5},
            line_kws={"color": "red"})
ax.set_title(f"{best} vs {target} (r = {corr_t.iloc[0]:.2f})")
show_or_save(fig, "04_scatter_best_pair")

# Pairplot (chậm nếu nhiều cột -> chỉ lấy 4 cột liên quan nhất)
g = sns.pairplot(df[[target] + list(corr_t.index[:3])].dropna(), corner=True)
show_or_save(g.fig, "04_pairplot")

# %% 5. GIẢI THÍCH (mẫu để viết vào bài)
title("5. GIẢI THÍCH")
r_best = corr_t.iloc[0]
weak = corr_t[corr_t.abs() < 0.1]
print(f"- Biến có tương quan mạnh nhất với '{target}' là '{best}' (r = {r_best:.2f}): "
      f"{corr_strength(r_best)}. Nghĩa là khi '{best}' tăng thì '{target}' có xu hướng "
      f"{'tăng' if r_best > 0 else 'giảm'}.")
if len(weak):
    print(f"- Các biến gần như không tương quan tuyến tính với '{target}': {list(weak.index)} "
          f"=> ít giá trị dự báo nếu dùng mô hình tuyến tính.")
print("- Lưu ý: tương quan chỉ cho thấy mối liên hệ, không chứng minh quan hệ nhân quả.")



# ######################################################################
# 05_histogram.py
# ######################################################################
# 05 - HISTOGRAM (phân phối của biến số)
#  - Histogram 1 cột (matplotlib & seaborn + đường KDE, mean/median)
#  - Histogram tất cả cột số (df.hist)
#  - Histogram theo nhóm (hue)
#  - Boxplot để thấy ngoại lai
#  + Tự động in GIẢI THÍCH biểu đồ
# Chạy:  python 05_histogram.py
# 
# Cách đọc histogram:
#  * Trục X: khoảng giá trị (bin); trục Y: số lượng (tần suất) bản ghi trong khoảng đó.
#  * Đỉnh cao nhất = khoảng giá trị phổ biến nhất (mode).
#  * Lệch phải (đuôi bên phải dài) => mean > median; lệch trái => mean < median.
#  * Nhiều đỉnh => dữ liệu có thể gồm nhiều nhóm khác nhau.
# %% setup
import matplotlib.pyplot as plt
import seaborn as sns

df = load_data()
numeric = [c for c in num_cols(df) if c not in id_like_cols(df)]
col = pick_numeric_col(df)
cat = pick_category_col(df, max_unique=6)

# %% 1. Histogram 1 cột - matplotlib
title(f"1. HISTOGRAM '{col}'")
fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(df[col].dropna(), bins=20, color="steelblue", edgecolor="black", alpha=0.8)
ax.axvline(df[col].mean(), color="red", ls="--", label=f"Mean = {df[col].mean():.2f}")
ax.axvline(df[col].median(), color="green", ls="-", label=f"Median = {df[col].median():.2f}")
ax.set_title(f"Phân phối của {col}")
ax.set_xlabel(col)
ax.set_ylabel("Tần suất (số bản ghi)")
ax.legend()
show_or_save(fig, "05_hist_matplotlib")
print("GIẢI THÍCH:", explain_distribution(df[col]))

# %% 2. Histogram + KDE - seaborn
fig, ax = plt.subplots(figsize=(8, 5))
sns.histplot(df[col], bins=20, kde=True, ax=ax, color="teal")
ax.set_title(f"Histogram + KDE: {col}")
show_or_save(fig, "05_hist_seaborn_kde")

# %% 3. Histogram tất cả cột số
title("3. HISTOGRAM TẤT CẢ CỘT SỐ")
axes = df[numeric].hist(bins=15, figsize=(14, 10), color="slateblue", edgecolor="black")
fig = axes.flatten()[0].get_figure()
fig.suptitle("Histogram các cột số")
show_or_save(fig, "05_hist_all")
for c in numeric:
    print(" *", explain_distribution(df[c]))

# %% 4. Histogram theo nhóm
if cat:
    title(f"4. HISTOGRAM '{col}' THEO NHÓM '{cat}'")
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(data=df, x=col, hue=cat, bins=20, kde=True, element="step", ax=ax)
    ax.set_title(f"Phân phối {col} theo {cat}")
    show_or_save(fig, "05_hist_by_group")
    print(df.groupby(cat)[col].agg(["count", "mean", "median", "std"]).round(2))
    g = df.groupby(cat)[col].mean()
    print(f"GIẢI THÍCH: nhóm '{g.idxmax()}' có {col} trung bình cao nhất ({g.max():.2f}), "
          f"nhóm '{g.idxmin()}' thấp nhất ({g.min():.2f}).")

# %% 5. Boxplot (xem ngoại lai)
fig, ax = plt.subplots(figsize=(8, 5))
if cat:
    sns.boxplot(data=df, x=cat, y=col, ax=ax)
else:
    sns.boxplot(y=df[col], ax=ax)
ax.set_title(f"Boxplot {col}" + (f" theo {cat}" if cat else ""))
show_or_save(fig, "05_boxplot")
print("Boxplot: hộp = 50% dữ liệu giữa (Q1-Q3), vạch giữa = median, "
      "điểm ngoài râu = ngoại lai (outlier).")



# ######################################################################
# 06_bar_pie.py
# ######################################################################
# 06 - BAR CHART & PIE CHART
#  - Bar: đếm số lượng theo nhóm (value_counts)
#  - Bar: giá trị trung bình của cột số theo nhóm (groupby)
#  - Bar nhóm (grouped / stacked) 2 biến phân loại
#  - Pie: tỉ lệ % các nhóm
#  + Tự động in GIẢI THÍCH
# Chạy:  python 06_bar_pie.py
# 
# Khi nào dùng:
#  * Bar chart: SO SÁNH giá trị giữa các nhóm (số lượng, trung bình, tổng...).
#  * Pie chart: thể hiện TỈ LỆ % của từng phần trong tổng thể (nên <= 6 nhóm).
# %% setup
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = load_data()
cat = pick_category_col(df)
num = pick_numeric_col(df)
# cột phân loại thứ 2 (ít giá trị) cho biểu đồ nhóm/pie
others = [c for c in cat_cols(df) if c != cat and 2 <= df[c].nunique() <= 6]
cat2 = others[0] if others else None

# %% 1. Bar chart: số lượng theo nhóm
title(f"1. BAR CHART: SỐ LƯỢNG THEO '{cat}'")
vc = df[cat].value_counts()
print(vc)
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(vc.index.astype(str), vc.values, color=sns.color_palette("Set2", len(vc)))
ax.bar_label(bars)                                   # ghi số trên đầu cột
ax.set_title(f"Số lượng bản ghi theo {cat}")
ax.set_xlabel(cat)
ax.set_ylabel("Số lượng")
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
show_or_save(fig, "06_bar_count")
print("GIẢI THÍCH:", explain_counts(vc))
# Cách ngắn: df[cat].value_counts().plot(kind="bar")   hoặc   sns.countplot(data=df, x=cat)

# %% 2. Bar chart: trung bình cột số theo nhóm
title(f"2. BAR CHART: TRUNG BÌNH '{num}' THEO '{cat}'")
mean_by = df.groupby(cat)[num].mean().sort_values(ascending=False)
print(mean_by.round(2))
fig, ax = plt.subplots(figsize=(8, 5))
mean_by.plot(kind="bar", ax=ax, color="coral", edgecolor="black")
ax.axhline(df[num].mean(), color="black", ls="--", label=f"TB chung = {df[num].mean():.2f}")
for i, v in enumerate(mean_by.values):
    ax.text(i, v, f"{v:.2f}", ha="center", va="bottom")
ax.set_title(f"{num} trung bình theo {cat}")
ax.set_ylabel(f"Mean {num}")
ax.legend()
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
show_or_save(fig, "06_bar_mean")
print(f"GIẢI THÍCH: '{mean_by.idxmax()}' có {num} TB cao nhất ({mean_by.max():.2f}), "
      f"'{mean_by.idxmin()}' thấp nhất ({mean_by.min():.2f}); chênh lệch "
      f"{mean_by.max() - mean_by.min():.2f}. Đường đứt nét là TB toàn bộ dữ liệu.")

# %% 3. Bar nhóm / bar chồng với 2 biến phân loại
if cat2:
    title(f"3. GROUPED & STACKED BAR: '{cat}' x '{cat2}'")
    ct = pd.crosstab(df[cat], df[cat2])
    print(ct)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    ct.plot(kind="bar", ax=axes[0])
    axes[0].set_title(f"Grouped bar: {cat} theo {cat2}")
    ct_pct = pd.crosstab(df[cat], df[cat2], normalize="index") * 100
    ct_pct.plot(kind="bar", stacked=True, ax=axes[1])
    axes[1].set_title(f"Stacked bar (%): tỉ lệ {cat2} trong mỗi {cat}")
    axes[1].set_ylabel("%")
    show_or_save(fig, "06_bar_grouped_stacked")
    print("Tỉ lệ % theo dòng:\n", ct_pct.round(1))
    # seaborn: sns.countplot(data=df, x=cat, hue=cat2)
    #          sns.barplot(data=df, x=cat, y=num, hue=cat2)   # mean + khoảng tin cậy

# %% 4. Pie chart
pie_col = cat2 or cat
title(f"4. PIE CHART: TỈ LỆ '{pie_col}'")
vc2 = df[pie_col].value_counts()
fig, ax = plt.subplots(figsize=(7, 7))
ax.pie(vc2.values, labels=vc2.index.astype(str), autopct="%1.1f%%", startangle=90,
       colors=sns.color_palette("pastel", len(vc2)),
       explode=[0.05 if i == 0 else 0 for i in range(len(vc2))])
ax.set_title(f"Tỉ lệ % theo {pie_col}")
ax.axis("equal")
show_or_save(fig, "06_pie")
print((vc2 / vc2.sum() * 100).round(1).astype(str) + " %")
print("GIẢI THÍCH:", explain_counts(vc2))

# Pie 2: tỉ lệ biến mục tiêu (nếu có)
if config.TARGET_CLASS in df.columns:
    vt = df[config.TARGET_CLASS].value_counts()
    fig, ax = plt.subplots(figsize=(6, 6))
    vt.plot(kind="pie", autopct="%1.1f%%", ax=ax, startangle=90)
    ax.set_ylabel("")
    ax.set_title(f"Tỉ lệ các lớp của '{config.TARGET_CLASS}'")
    show_or_save(fig, "06_pie_target")
    print(f"Tỉ lệ lớp target: {(vt / vt.sum()).round(3).to_dict()} "
          + ("-> dữ liệu MẤT CÂN BẰNG, nên xem thêm precision/recall/F1 thay vì chỉ accuracy."
             if vt.max() / vt.sum() > 0.7 else "-> các lớp tương đối cân bằng."))



# ######################################################################
# 07_heatmap_groupby_filter.py
# ######################################################################
# 07 - CORRELATION HEATMAP, GROUP BY, FILTER VỚI PANDAS
# Chạy:  python 07_heatmap_groupby_filter.py
# 
# Cách đọc heatmap tương quan:
#  * Mỗi ô = hệ số r giữa 2 biến; màu đỏ đậm = tương quan thuận mạnh, xanh đậm = nghịch mạnh,
#    màu nhạt (gần 0) = không tương quan. Đường chéo luôn = 1 (biến với chính nó).
#  * Ma trận đối xứng -> chỉ cần đọc nửa tam giác.
# %% setup
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = load_data()
numeric = [c for c in num_cols(df) if c not in id_like_cols(df)]
cat = pick_category_col(df)
num = pick_numeric_col(df)

# %% 1. CORRELATION MATRIX HEATMAP
title("1. HEATMAP MA TRẬN TƯƠNG QUAN")
corr = df[numeric].corr()
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1,
            square=True, linewidths=0.5, ax=ax)
ax.set_title("Correlation Matrix Heatmap")
show_or_save(fig, "07_heatmap_full")

# Bản chỉ nửa dưới (gọn hơn)
mask = np.triu(np.ones_like(corr, dtype=bool))
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
ax.set_title("Correlation Heatmap (nửa dưới)")
show_or_save(fig, "07_heatmap_lower")

pairs = corr.where(np.triu(np.ones_like(corr, dtype=bool), k=1)).stack().dropna()
pairs = pairs.sort_values(key=abs, ascending=False)
print("GIẢI THÍCH heatmap - các cặp nổi bật:")
for (a, b), r in pairs.head(5).items():
    print(f"  - {a} & {b}: r = {r:.2f} -> {corr_strength(r)}")
print(f"  - Số cặp có |r| < 0.3 (ô màu nhạt, tương quan yếu): "
      f"{(pairs.abs() < 0.3).sum()}/{len(pairs)} cặp.")

# %% 2. GROUP BY
title(f"2. GROUP BY '{cat}'")
# 2a. 1 hàm
print(df.groupby(cat)[num].mean().round(2))
# 2b. nhiều hàm
g = df.groupby(cat)[num].agg(["count", "mean", "median", "min", "max", "std"]).round(2)
print(g)
# 2c. Named aggregation (đặt tên cột kết quả) - nhiều cột khác nhau
others_num = [c for c in numeric if c != num]
agg = df.groupby(cat).agg(
    so_luong=(num, "size"),
    tb_num=(num, "mean"),
    max_num=(num, "max"),
    tb_khac=(others_num[0], "mean"),
).round(2).sort_values("tb_num", ascending=False)
print(agg)
# 2d. Group by nhiều cột
cat2_list = [c for c in cat_cols(df) if c != cat and 2 <= df[c].nunique() <= 6]
if cat2_list:
    cat2 = cat2_list[0]
    g2 = df.groupby([cat, cat2])[num].mean().round(2)
    print(g2)
    print("\nunstack() -> bảng 2 chiều:\n", g2.unstack())
    # pivot_table tương đương
    pv = pd.pivot_table(df, values=num, index=cat, columns=cat2, aggfunc="mean",
                        margins=True).round(2)
    print("\npivot_table:\n", pv)
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.heatmap(g2.unstack(), annot=True, fmt=".2f", cmap="YlGnBu", ax=ax)
    ax.set_title(f"Mean {num} theo {cat} x {cat2}")
    show_or_save(fig, "07_groupby_heatmap")
# 2e. Tỉ lệ target theo nhóm
if config.TARGET_CLASS in df.columns and pd.api.types.is_numeric_dtype(df[config.TARGET_CLASS]):
    print(f"\nTỉ lệ {config.TARGET_CLASS}=1 theo {cat}:")
    print((df.groupby(cat)[config.TARGET_CLASS].mean() * 100).round(1).astype(str) + " %")
# Reset index để thành DataFrame thường: df.groupby(cat)[num].mean().reset_index()

# %% 3. FILTER
title("3. FILTER")
mean_num = df[num].mean()
top_cat = df[cat].mode()[0]

f1 = df[df[num] > mean_num]                                   # 1 điều kiện
print(f"[{num} > TB {mean_num:.2f}]: {len(f1)} dòng")

f2 = df[(df[num] > mean_num) & (df[cat] == top_cat)]          # VÀ: &   (nhớ ngoặc)
print(f"[{num} > TB VÀ {cat} == '{top_cat}']: {len(f2)} dòng")

f3 = df[(df[num] < df[num].quantile(0.1)) | (df[num] > df[num].quantile(0.9))]   # HOẶC: |
print(f"[{num} < P10 HOẶC > P90]: {len(f3)} dòng")

vals = df[cat].dropna().unique()[:2]
f4 = df[df[cat].isin(vals)]                                   # isin
print(f"[{cat} in {list(vals)}]: {len(f4)} dòng")

f5 = df[~df[cat].isin(vals)]                                  # NOT: ~
print(f"[{cat} NOT in {list(vals)}]: {len(f5)} dòng")

f6 = df[df[num].between(df[num].quantile(0.25), df[num].quantile(0.75))]   # between
print(f"[{num} between Q1 và Q3]: {len(f6)} dòng")

f7 = df.query(f"`{num}` > {mean_num} and `{cat}` == '{top_cat}'")         # query()
print(f"query(): {len(f7)} dòng")

first_char = str(df[cat].dropna().iloc[0])[0]
f8 = df[df[cat].astype(str).str.contains(first_char, case=False, na=False)]   # chuỗi chứa
print(f"[{cat} chứa '{first_char}']: {len(f8)} dòng")

f9 = df[df.isnull().any(axis=1)]                              # dòng có giá trị thiếu
print(f"Dòng có missing: {len(f9)}")

# Top N
print(f"\nTop 5 {num} cao nhất:\n", df.nlargest(5, num))
print(f"\nTop 5 {num} thấp nhất:\n", df.nsmallest(5, num))
# Sắp xếp: df.sort_values([cat, num], ascending=[True, False])
# Chọn cột: df.loc[df[num] > 5, [cat, num]]

# %% 4. Filter + Group by kết hợp
title("4. FILTER + GROUP BY")
res = (df[df[num] > mean_num]
       .groupby(cat)[num]
       .agg(["count", "mean"])
       .sort_values("count", ascending=False)
       .round(2))
print(f"Trong các bản ghi có {num} > TB, số lượng & TB theo {cat}:\n", res)



# ######################################################################
# 08_preprocessing.py
# ######################################################################
# 08 - TIỀN XỬ LÝ DỮ LIỆU (từng bước, làm "bằng tay" để dễ giải thích)
#  1. Xử lý giá trị thiếu (missing)
#  2. Xử lý biến phân loại: Label Encoding / One-Hot Encoding
#  3. Chuẩn hóa: StandardScaler (z-score) / MinMaxScaler (0-1)
#  4. Chia tập huấn luyện / kiểm tra (train_test_split)
#  + Cách gọn bằng Pipeline/ColumnTransformer (dùng trong 09, 10)
# Chạy:  python 08_preprocessing.py
# 
# QUAN TRỌNG: fit scaler/encoder trên TẬP TRAIN, rồi chỉ transform tập TEST (tránh rò rỉ dữ liệu).
# %% setup
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder

df = load_data()
target = pick_class_target(df)

# %% 0. Tách X, y (bỏ ID, cột rò rỉ)
title("0. TÁCH X (đặc trưng) VÀ y (mục tiêu)")
X, y, nums, cats = prepare_xy(df, target, extra_drop=config.CLASS_DROP)
print("Target:", target)
print("Cột số      :", nums)
print("Cột phân loại:", cats)
print("X shape:", X.shape, "| y shape:", y.shape)

# %% 1. Xử lý missing
title("1. XỬ LÝ GIÁ TRỊ THIẾU")
print("Missing trước:\n", X.isnull().sum()[X.isnull().sum() > 0])
X = X.copy()
for c in nums:
    X[c] = X[c].fillna(X[c].median())          # số: median (hoặc mean)
for c in cats:
    X[c] = X[c].fillna(X[c].mode()[0])         # chữ: giá trị xuất hiện nhiều nhất
print("Missing sau:", int(X.isnull().sum().sum()))
# Cách khác: df.dropna()  (xóa dòng thiếu) | df.dropna(subset=["col"]) | df.drop_duplicates()

# %% 2. Mã hóa biến phân loại
title("2. MÃ HÓA BIẾN PHÂN LOẠI")
# 2a. Label Encoding (biến có thứ bậc hoặc mã hóa target dạng chữ)
if cats:
    le = LabelEncoder()
    demo = le.fit_transform(X[cats[0]])
    print(f"LabelEncoder '{cats[0]}':", dict(zip(le.classes_, le.transform(le.classes_))))
# Nếu target là chữ (Yes/No): y = LabelEncoder().fit_transform(y)  hoặc y.map({"Yes":1,"No":0})

# 2b. One-Hot Encoding (biến định danh, không thứ bậc) -> dùng cho model
X_enc = pd.get_dummies(X, columns=cats, drop_first=True, dtype=int)
print("Số cột trước one-hot:", X.shape[1], "-> sau:", X_enc.shape[1])
print(X_enc.head())

# %% 3. Chia train / test
title("3. CHIA TRAIN / TEST")
X_train, X_test, y_train, y_test = train_test_split(
    X_enc, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE,
    stratify=y if y.nunique() <= 20 else None)       # stratify: giữ tỉ lệ lớp
print("Train:", X_train.shape, "| Test:", X_test.shape)
print("Tỉ lệ lớp train:", y_train.value_counts(normalize=True).round(3).to_dict())
print("Tỉ lệ lớp test :", y_test.value_counts(normalize=True).round(3).to_dict())

# %% 4. Chuẩn hóa (chỉ các cột số gốc)
title("4. CHUẨN HÓA")
scaler = StandardScaler()                       # z = (x - mean) / std  -> mean 0, std 1
X_train_s, X_test_s = X_train.copy(), X_test.copy()
X_train_s[nums] = scaler.fit_transform(X_train[nums])    # fit trên train
X_test_s[nums] = scaler.transform(X_test[nums])          # chỉ transform test
print("Sau StandardScaler (train) - mean ~0, std ~1:")
print(X_train_s[nums].describe().loc[["mean", "std"]].round(3))

mm = MinMaxScaler()                             # x' = (x - min) / (max - min) -> [0, 1]
X_train_mm = mm.fit_transform(X_train[nums])
print("\nMinMaxScaler: min =", X_train_mm.min(axis=0).round(2), "max =", X_train_mm.max(axis=0).round(2))

# %% 5. Cách gọn: Pipeline + ColumnTransformer
title("5. PIPELINE (cách gọn, dùng trong 09/10)")
X2, y2, nums2, cats2 = prepare_xy(df, target, extra_drop=config.CLASS_DROP)
Xtr, Xte, ytr, yte = train_test_split(X2, y2, test_size=config.TEST_SIZE,
                                      random_state=config.RANDOM_STATE, stratify=y2)
pre = build_preprocessor(nums2, cats2)
Xtr_t = pre.fit_transform(Xtr)
Xte_t = pre.transform(Xte)
print("Sau pipeline: train", Xtr_t.shape, "| test", Xte_t.shape)
print("Tên đặc trưng:", feature_names(pre))



# ######################################################################
# 09_logistic_regression.py
# ######################################################################
# 09 - MÔ HÌNH PHÂN LỚP: LOGISTIC REGRESSION
#  1. Tiền xử lý (Pipeline: missing + chuẩn hóa + one-hot) & chia train/test
#  2. Huấn luyện LogisticRegression
#  3. Đánh giá: accuracy, precision, recall, F1, confusion matrix, classification report, ROC-AUC
#  4. Hệ số (coefficients) -> biến nào ảnh hưởng nhiều nhất
#  5. Dự đoán cho 1 mẫu mới
# Chạy:  python 09_logistic_regression.py
# 
# Giải thích chỉ số:
#  * Accuracy  = dự đoán đúng / tổng.
#  * Precision = trong các mẫu dự đoán là 1, bao nhiêu % đúng là 1 (ít báo nhầm).
#  * Recall    = trong các mẫu thật sự là 1, bắt được bao nhiêu % (ít bỏ sót).
#  * F1        = trung bình điều hòa precision & recall (tốt khi dữ liệu lệch lớp).
#  * Confusion matrix: hàng = thực tế, cột = dự đoán. Đường chéo = đoán đúng.
#  * ROC-AUC: 0.5 = đoán bừa, 1.0 = hoàn hảo; > 0.8 là tốt.
#  * Hệ số > 0: biến tăng -> xác suất thuộc lớp 1 tăng; < 0: giảm.
#    (Vì đã chuẩn hóa nên |hệ số| so sánh được mức độ ảnh hưởng.)
# %% setup
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             confusion_matrix, classification_report, roc_auc_score, roc_curve)

df = load_data()
target = pick_class_target(df)

# Nếu target là số liên tục (nhiều giá trị) -> chuyển thành nhị phân theo median
if pd.api.types.is_numeric_dtype(df[target]) and df[target].nunique() > 10:
    thr = df[target].median()
    print(f"(!) '{target}' là số liên tục -> tạo nhãn nhị phân: {target} >= {thr}")
    df[target + "_bin"] = (df[target] >= thr).astype(int)
    target = target + "_bin"

# %% 1. Tiền xử lý & chia train/test
title("1. TIỀN XỬ LÝ & CHIA TRAIN/TEST")
X, y, nums, cats = prepare_xy(df, target, extra_drop=config.CLASS_DROP)
print("Target:", target, "| Phân bố:", y.value_counts().to_dict())
print("Cột số:", nums, "\nCột phân loại:", cats)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE, stratify=y)
print("Train:", X_train.shape, "| Test:", X_test.shape)

# %% 2. Huấn luyện
title("2. HUẤN LUYỆN LOGISTIC REGRESSION")
model = Pipeline([
    ("pre", build_preprocessor(nums, cats)),
    ("clf", LogisticRegression(max_iter=1000)),   # class_weight="balanced" nếu lệch lớp
])
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
print("Đã huấn luyện xong.")

# %% 3. Đánh giá
title("3. ĐÁNH GIÁ MÔ HÌNH")
binary = y.nunique() == 2
avg = "binary" if binary else "weighted"
pos = model.classes_[1] if binary else None
kw = {"average": avg, "zero_division": 0}
if binary:
    kw["pos_label"] = pos
acc = accuracy_score(y_test, y_pred)
prec = precision_score(y_test, y_pred, **kw)
rec = recall_score(y_test, y_pred, **kw)
f1 = f1_score(y_test, y_pred, **kw)
print(f"Accuracy : {acc:.4f}")
print(f"Precision: {prec:.4f}")
print(f"Recall   : {rec:.4f}")
print(f"F1-score : {f1:.4f}")
acc_train = model.score(X_train, y_train)
print(f"Accuracy trên train: {acc_train:.4f} -> "
      + ("train >> test: có dấu hiệu OVERFITTING" if acc_train - acc > 0.1
         else "train ≈ test: mô hình tổng quát hóa tốt, không overfitting"))
print("\nClassification report:\n", classification_report(y_test, y_pred, zero_division=0))

cv = cross_val_score(model, X, y, cv=5, scoring="accuracy")
print(f"Cross-validation 5-fold accuracy: {cv.mean():.4f} ± {cv.std():.4f}")

baseline = y_test.value_counts(normalize=True).max()
print(f"Baseline (luôn đoán lớp nhiều nhất): {baseline:.4f} -> model "
      f"{'TỐT HƠN' if acc > baseline else 'KHÔNG tốt hơn'} baseline.")

# Confusion matrix
cm = confusion_matrix(y_test, y_pred, labels=model.classes_)
print("\nConfusion matrix:\n", cm)
fig, ax = plt.subplots(figsize=(6, 5))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
            xticklabels=model.classes_, yticklabels=model.classes_)
ax.set_xlabel("Dự đoán")
ax.set_ylabel("Thực tế")
ax.set_title(f"Confusion Matrix - Logistic Regression (acc = {acc:.2f})")
show_or_save(fig, "09_confusion_matrix")
if binary:
    tn, fp, fn, tp = cm.ravel()
    print(f"GIẢI THÍCH: TP={tp} (đoán đúng lớp {pos}), TN={tn} (đoán đúng lớp còn lại), "
          f"FP={fp} (báo nhầm thành {pos}), FN={fn} (bỏ sót lớp {pos}).")

# ROC curve
if binary:
    proba = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score((y_test == pos).astype(int), proba)
    fpr, tpr, _ = roc_curve((y_test == pos).astype(int), proba)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(fpr, tpr, label=f"AUC = {auc:.3f}")
    ax.plot([0, 1], [0, 1], "k--", label="Đoán ngẫu nhiên")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate (Recall)")
    ax.set_title("ROC Curve")
    ax.legend()
    show_or_save(fig, "09_roc_curve")
    print(f"ROC-AUC = {auc:.4f}")

# %% 4. Hệ số mô hình
title("4. HỆ SỐ (COEFFICIENTS)")
names = feature_names(model.named_steps["pre"])
clf = model.named_steps["clf"]
if names is not None and clf.coef_.shape[0] == 1:
    coef = pd.DataFrame({"feature": names, "coef": clf.coef_[0]})
    coef["odds_ratio"] = np.exp(coef["coef"])
    coef = coef.reindex(coef["coef"].abs().sort_values(ascending=False).index)
    print(coef.round(4).to_string(index=False))
    print("Intercept:", clf.intercept_)
    top = coef.head(10).sort_values("coef")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(top["feature"], top["coef"],
            color=["tab:red" if v < 0 else "tab:green" for v in top["coef"]])
    ax.set_title("Top hệ số Logistic Regression (đã chuẩn hóa)")
    show_or_save(fig, "09_coefficients")
    t = coef.iloc[0]
    print(f"GIẢI THÍCH: '{t.feature}' ảnh hưởng mạnh nhất; tăng 1 độ lệch chuẩn thì odds "
          f"thuộc lớp {pos} nhân với {t.odds_ratio:.2f}.")

# %% 5. Dự đoán mẫu mới
title("5. DỰ ĐOÁN MẪU MỚI")
new = X_test.iloc[[0]].copy()          # lấy 1 dòng làm mẫu; có thể tự tạo DataFrame cùng cột
# new = pd.DataFrame([{"gender": "Nam", "age": 20, "study_hours": 18, ...}])
print(new)
print("Dự đoán:", model.predict(new)[0], "| Xác suất các lớp:",
      dict(zip(model.classes_, model.predict_proba(new)[0].round(3))))



# ######################################################################
# 10_linear_regression.py
# ######################################################################
# 10 - DỰ BÁO HỒI QUY: LINEAR REGRESSION
#  1. Hồi quy tuyến tính ĐƠN (1 biến) - dễ giải thích phương trình y = a*x + b
#  2. Hồi quy tuyến tính BỘI (nhiều biến) với Pipeline tiền xử lý
#  3. Đánh giá: MAE, MSE, RMSE, R²
#  4. Biểu đồ Thực tế vs Dự đoán, phần dư (residuals)
#  5. Dự báo cho mẫu mới
# Chạy:  python 10_linear_regression.py
# 
# Giải thích chỉ số:
#  * MAE  = trung bình |thực tế - dự đoán|  (cùng đơn vị với y, dễ hiểu).
#  * MSE  = trung bình bình phương sai số (phạt nặng lỗi lớn).
#  * RMSE = căn MSE (cùng đơn vị với y).
#  * R²   = % biến động của y được mô hình giải thích (1 = hoàn hảo, 0 = không hơn đoán trung bình).
#  * Hệ số b_i: giữ các biến khác cố định, x_i tăng 1 đơn vị -> y thay đổi b_i đơn vị.
# %% setup
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def evaluate(y_true, y_pred, name=""):
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_true, y_pred)
    print(f"{name:12s} MAE={mae:.4f} | MSE={mse:.4f} | RMSE={rmse:.4f} | R²={r2:.4f}")
    return {"MAE": mae, "MSE": mse, "RMSE": rmse, "R2": r2}


df = load_data()
target = pick_reg_target(df)
X, y, nums, cats = prepare_xy(df, target, extra_drop=config.REG_DROP)
print("Target:", target, "| Số đặc trưng:", X.shape[1])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE)
print("Train:", X_train.shape, "| Test:", X_test.shape)

# %% 1. Hồi quy tuyến tính ĐƠN
title("1. HỒI QUY TUYẾN TÍNH ĐƠN")
best_x = X[nums].corrwith(y).abs().idxmax()   # biến tương quan mạnh nhất
xtr = X_train[[best_x]].fillna(X_train[best_x].median())
xte = X_test[[best_x]].fillna(X_train[best_x].median())
lr1 = LinearRegression().fit(xtr, y_train)
a, b = lr1.coef_[0], lr1.intercept_
print(f"Biến x = '{best_x}'.  Phương trình: {target} = {a:.4f} * {best_x} + {b:.4f}")
print(f"=> {best_x} tăng 1 đơn vị thì {target} {'tăng' if a > 0 else 'giảm'} {abs(a):.4f}.")
evaluate(y_test, lr1.predict(xte), "Đơn (test)")

fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(xte, y_test, alpha=0.6, label="Thực tế (test)")
xs = np.linspace(xte.min().iloc[0], xte.max().iloc[0], 100).reshape(-1, 1)
ax.plot(xs, lr1.predict(pd.DataFrame(xs, columns=[best_x])), color="red", lw=2,
        label=f"y = {a:.2f}x + {b:.2f}")
ax.set_xlabel(best_x)
ax.set_ylabel(target)
ax.set_title("Hồi quy tuyến tính đơn")
ax.legend()
show_or_save(fig, "10_simple_regression")

# %% 2. Hồi quy tuyến tính BỘI
title("2. HỒI QUY TUYẾN TÍNH BỘI")
model = Pipeline([
    ("pre", build_preprocessor(nums, cats)),
    ("reg", LinearRegression()),
])
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

# %% 3. Đánh giá
title("3. ĐÁNH GIÁ")
m_train = evaluate(y_train, model.predict(X_train), "Bội (train)")
m_test = evaluate(y_test, y_pred, "Bội (test)")
cv = cross_val_score(model, X, y, cv=5, scoring="r2")
print(f"Cross-validation 5-fold R²: {cv.mean():.4f} ± {cv.std():.4f}")
print(f"Baseline (luôn đoán mean): MAE = {mean_absolute_error(y_test, np.full(len(y_test), y_train.mean())):.4f}")
r2 = m_test["R2"]
level = "rất tốt" if r2 >= 0.8 else "khá" if r2 >= 0.6 else "trung bình" if r2 >= 0.4 else "yếu"
print(f"GIẢI THÍCH: Mô hình giải thích được {r2:.1%} biến động của '{target}' ({level}). "
      f"Sai số dự báo trung bình khoảng ±{m_test['MAE']:.3f} đơn vị (MAE). "
      + ("R² train và test gần nhau -> không overfitting."
         if abs(m_train["R2"] - r2) < 0.1 else "R² train cao hơn test nhiều -> có dấu hiệu overfitting."))

# %% 4. Hệ số
title("4. HỆ SỐ HỒI QUY")
names = feature_names(model.named_steps["pre"])
reg = model.named_steps["reg"]
if names is not None:
    coef = pd.DataFrame({"feature": names, "coef": reg.coef_})
    coef = coef.reindex(coef["coef"].abs().sort_values(ascending=False).index)
    print(coef.round(4).to_string(index=False))
    print("Intercept:", round(reg.intercept_, 4))
    print("(Biến số đã chuẩn hóa: hệ số = thay đổi của y khi biến tăng 1 độ lệch chuẩn.)")

# %% 5. Biểu đồ đánh giá
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].scatter(y_test, y_pred, alpha=0.6)
lims = [min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())]
axes[0].plot(lims, lims, "r--", label="Dự đoán hoàn hảo (y = x)")
axes[0].set_xlabel("Thực tế")
axes[0].set_ylabel("Dự đoán")
axes[0].set_title(f"Thực tế vs Dự đoán (R² = {r2:.3f})")
axes[0].legend()
resid = y_test - y_pred
sns.histplot(resid, kde=True, ax=axes[1])
axes[1].axvline(0, color="red", ls="--")
axes[1].set_title("Phân phối phần dư (residuals)")
show_or_save(fig, "10_actual_vs_pred_residuals")
print("GIẢI THÍCH biểu đồ: điểm càng sát đường đỏ y=x thì dự đoán càng chính xác. "
      f"Phần dư có mean = {resid.mean():.3f} (gần 0 là tốt) và phân phối "
      "gần chuẩn quanh 0 cho thấy mô hình tuyến tính phù hợp.")

# %% 6. Dự báo mẫu mới
title("6. DỰ BÁO MẪU MỚI")
new = X_test.iloc[[0]].copy()
# new = pd.DataFrame([{"gender": "Nam", "age": 20, "study_hours": 18, ...}])
print(new)
print(f"Dự báo {target} = {model.predict(new)[0]:.4f} | Thực tế = {y_test.iloc[0]}")
