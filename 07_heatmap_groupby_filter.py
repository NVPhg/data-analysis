"""
07 - CORRELATION HEATMAP, GROUP BY, FILTER VỚI PANDAS
Chạy:  python 07_heatmap_groupby_filter.py

Cách đọc heatmap tương quan:
 * Mỗi ô = hệ số r giữa 2 biến; màu đỏ đậm = tương quan thuận mạnh, xanh đậm = nghịch mạnh,
   màu nhạt (gần 0) = không tương quan. Đường chéo luôn = 1 (biến với chính nó).
 * Ma trận đối xứng -> chỉ cần đọc nửa tam giác.
"""
# %% setup
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import config
from utils import (load_data, num_cols, cat_cols, id_like_cols, pick_category_col,
                   pick_numeric_col, corr_strength, show_or_save, title)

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
