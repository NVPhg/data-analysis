"""
05 - HISTOGRAM (phân phối của biến số)
 - Histogram 1 cột (matplotlib & seaborn + đường KDE, mean/median)
 - Histogram tất cả cột số (df.hist)
 - Histogram theo nhóm (hue)
 - Boxplot để thấy ngoại lai
 + Tự động in GIẢI THÍCH biểu đồ
Chạy:  python 05_histogram.py

Cách đọc histogram:
 * Trục X: khoảng giá trị (bin); trục Y: số lượng (tần suất) bản ghi trong khoảng đó.
 * Đỉnh cao nhất = khoảng giá trị phổ biến nhất (mode).
 * Lệch phải (đuôi bên phải dài) => mean > median; lệch trái => mean < median.
 * Nhiều đỉnh => dữ liệu có thể gồm nhiều nhóm khác nhau.
"""
# %% setup
import matplotlib.pyplot as plt
import seaborn as sns
import config
from utils import (load_data, num_cols, id_like_cols, pick_numeric_col, pick_category_col,
                   explain_distribution, show_or_save, title)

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
