"""
Các hàm dùng chung: đọc dữ liệu, tách cột số/chữ, lưu biểu đồ, giải thích kết quả.
"""
import os
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

import config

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
