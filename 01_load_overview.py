"""
01 - LOAD DỮ LIỆU & TỔNG QUAN
 - Tổng số bản ghi, số lượng cột, danh sách cột
 - Kiểu dữ liệu, giá trị thiếu, trùng lặp
 - MIN / MAX (và describe) của các cột số
Chạy:  python 01_load_overview.py
"""
# %% setup
import pandas as pd
import config
from utils import load_data, num_cols, cat_cols, title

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
