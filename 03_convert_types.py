"""
03 - HÀM CHUYỂN ĐỔI KIỂU DỮ LIỆU
 - to_categorical : chuyển cột về kiểu category (và mã hóa số)
 - to_number      : chuyển chuỗi -> số (xử lý "1,234", "12 USD", "N/A"...)
 - to_bin         : chia cột số thành các khoảng (bin) bằng pd.cut / pd.qcut
 - category -> number: Label encoding, One-hot (get_dummies)
Chạy:  python 03_convert_types.py
"""
# %% setup
import numpy as np
import pandas as pd
import config
from utils import load_data, num_cols, cat_cols, pick_category_col, pick_numeric_col, title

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
