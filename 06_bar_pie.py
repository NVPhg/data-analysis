"""
06 - BAR CHART & PIE CHART
 - Bar: đếm số lượng theo nhóm (value_counts)
 - Bar: giá trị trung bình của cột số theo nhóm (groupby)
 - Bar nhóm (grouped / stacked) 2 biến phân loại
 - Pie: tỉ lệ % các nhóm
 + Tự động in GIẢI THÍCH
Chạy:  python 06_bar_pie.py

Khi nào dùng:
 * Bar chart: SO SÁNH giá trị giữa các nhóm (số lượng, trung bình, tổng...).
 * Pie chart: thể hiện TỈ LỆ % của từng phần trong tổng thể (nên <= 6 nhóm).
"""
# %% setup
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import config
from utils import (load_data, cat_cols, pick_category_col, pick_numeric_col,
                   explain_counts, show_or_save, title)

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
