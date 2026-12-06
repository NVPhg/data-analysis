"""
02 - TẠO CỘT MỚI
 a) Ghép giá trị các cột đang có (string concat)
 b) Công thức từ các cột số (+ - * /)
 c) apply một hàm (lên 1 cột hoặc theo từng dòng axis=1)
 d) np.where / np.select / map / lambda / cột ngày tháng / groupby-transform
Chạy:  python 02_new_columns.py
"""
# %% setup
import numpy as np
import pandas as pd
import config
from utils import load_data, num_cols, cat_cols, title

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
