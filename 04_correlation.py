"""
04 - PHÂN TÍCH TƯƠNG QUAN (CORRELATION)
 - Ma trận tương quan Pearson / Spearman
 - Tương quan của các biến với biến mục tiêu
 - Liệt kê các cặp tương quan mạnh nhất + DIỄN GIẢI
 - Scatter plot cho cặp mạnh nhất
Chạy:  python 04_correlation.py

Lý thuyết nhanh (để viết giải thích):
 * r nằm trong [-1, 1].  r > 0: tương quan thuận; r < 0: tương quan nghịch.
 * |r| >= 0.7 mạnh; 0.5-0.7 khá mạnh; 0.3-0.5 trung bình; 0.1-0.3 yếu; < 0.1 gần như không.
 * Pearson đo quan hệ TUYẾN TÍNH; Spearman đo quan hệ đơn điệu (dựa trên thứ hạng, ít bị ngoại lai).
 * Tương quan KHÔNG phải nhân quả.
 * Hai biến độc lập tương quan rất cao với nhau (|r|>0.8) => đa cộng tuyến, nên bỏ bớt 1 biến khi hồi quy.
"""
# %% setup
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import config
from utils import load_data, num_cols, id_like_cols, corr_strength, show_or_save, title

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
