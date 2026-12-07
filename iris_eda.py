"""
PART 2 - EDA TRÊN BỘ IRIS (đề Practice 01: Question 1 -> Question 5)
File TỰ CHỨA: chỉ cần pandas, numpy, matplotlib, seaborn, scikit-learn (không import file nào khác của repo).
Nguồn dữ liệu (sửa biến SOURCE ở khối setup):
  SOURCE = "sklearn" -> sklearn.datasets.load_iris()   (đề yêu cầu)
  SOURCE = "csv"     -> data/Iris.csv  (bản Kaggle: Id, SepalLengthCm, ..., Species = "Iris-setosa"...)
Hai nguồn cho cùng 1 DataFrame: 4 cột số + cột target (0, 1, 2).
Lưu ý: Iris.csv (bản UCI/Kaggle) khác sklearn ở 2 dòng (sklearn đã sửa lỗi dòng 35, 38),
nên vài số lẻ (mean sepal_width, mode petal_length, r...) lệch nhẹ. Bình thường, không phải lỗi.
Chạy:  python iris_eda.py   (hoặc từng khối # %% trong VS Code / Spyder; notebook: iris_notebook.ipynb)
Biểu đồ lưu vào outputs/iris_*.png. Mỗi kết quả có dòng GIẢI THÍCH sinh từ số liệu thật.
"""
# %% setup
import os
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib

if os.environ.get("NO_SHOW") == "1":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.datasets import load_iris

warnings.filterwarnings("ignore")
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SOURCE = "sklearn"                  # "sklearn" hoặc "csv"
CSV_PATH = "data/Iris.csv"
SHOW_PLOTS = os.environ.get("NO_SHOW") != "1"
try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:                   # Jupyter
    HERE = os.getcwd()
OUT_DIR = os.path.join(HERE, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

FEATURES = ["sepal_length", "sepal_width", "petal_length", "petal_width"]
ORDER = ["Setosa", "Versicolor", "Virginica"]


def title(text):
    print("\n" + "=" * 70 + "\n " + text + "\n" + "=" * 70)


def save(fig, name):
    fig.tight_layout()
    path = os.path.join(OUT_DIR, name + ".png")
    fig.savefig(path, dpi=110)
    print(f"   -> Đã lưu biểu đồ: {path}")
    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)


def corr_strength(r):
    a = abs(r)
    s = ("rất mạnh" if a >= 0.8 else "mạnh" if a >= 0.6 else "trung bình" if a >= 0.4
         else "yếu" if a >= 0.2 else "gần như không có")
    return f"{s}, {'thuận' if r > 0 else 'nghịch'}"


# %% Question 1a: Load dữ liệu, số bản ghi / số feature, 5 dòng cuối, tên feature và lớp
title("Q1a. LOAD DỮ LIỆU")
if SOURCE == "sklearn":
    data = load_iris()
    X = data.data                      # Features (mảng 150 x 4)
    y = data.target                    # Labels 0, 1, 2
    print(data.DESCR[:600], "...\n")   # print(data.DESCR) để xem đầy đủ
    df = pd.DataFrame(X, columns=FEATURES)
    df["target"] = y
    feature_names = list(data.feature_names)
    target_names = list(data.target_names)
else:
    raw = pd.read_csv(os.path.join(HERE, CSV_PATH))
    feature_names = ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm"]
    df = raw[feature_names].copy()
    df.columns = FEATURES
    species = raw["Species"].str.replace("Iris-", "", regex=False)
    target_names = sorted(species.unique())                      # setosa, versicolor, virginica
    df["target"] = species.map({n: i for i, n in enumerate(target_names)})

n_records, n_features = len(df), len(FEATURES)
print(f"Tổng số bản ghi (samples): {n_records}")
print(f"Số đặc trưng (features)  : {n_features}  -> DataFrame có {df.shape[1]} cột (4 feature + 1 target)")
print("\n5 dòng cuối (df.tail()):")
print(df.tail(5))
print("\nTên feature   :", feature_names)
print("Các lớp target:", {i: n for i, n in enumerate(target_names)})

# %% Question 1b: min/max, kiểm tra missing, cấu trúc dữ liệu
title("Q1b. TÓM TẮT DỮ LIỆU")
summary = df[FEATURES].agg(["min", "max"]).T
summary["range"] = summary["max"] - summary["min"]
print(summary)
print("\nThống kê mô tả đầy đủ (describe):")
print(df[FEATURES].describe().round(2))

n_missing = int(df.isnull().sum().sum())
print("\nSố giá trị thiếu mỗi cột:")
print(df.isnull().sum())
print("=> Có missing không?", "CÓ" if n_missing else "KHÔNG (0 giá trị thiếu)")

print("\nKiểu dữ liệu (df.info()):")
df.info()

print("\nGIẢI THÍCH:")
print(f"- Bộ dữ liệu có {n_records} mẫu hoa, {n_features} đặc trưng số liên tục (float64, đơn vị cm) "
      f"và 1 cột nhãn target kiểu số nguyên (0/1/2) đại diện cho {len(target_names)} loài.")
for c in FEATURES:
    print(f"- {c}: từ {summary.loc[c, 'min']:.1f} đến {summary.loc[c, 'max']:.1f} cm "
          f"(khoảng {summary.loc[c, 'range']:.1f} cm).")
widest = summary["range"].idxmax()
print(f"- '{widest}' có khoảng biến thiên lớn nhất, các đặc trưng cánh hoa (petal) biến thiên rộng hơn "
      f"đài hoa (sepal), nên nhiều khả năng petal phân biệt loài tốt hơn.")
print(f"- Missing = {n_missing}: dữ liệu sạch, không cần xử lý thiếu.")

# %% Question 2a: Xử lý missing (kiểm tra + mô phỏng)
title("Q2a. MISSING VALUE HANDLING")
print("Missing mỗi cột:", df.isnull().sum().to_dict())
assert df.isnull().sum().sum() == 0
print("=> Xác nhận: Iris KHÔNG có giá trị thiếu.")

# Mô phỏng: xóa ngẫu nhiên 8 ô mỗi cột rồi điền lại, so sánh 2 cách
demo = df.copy()
rng = np.random.default_rng(42)
holes = {}
for c in FEATURES:
    idx = rng.choice(demo.index, size=8, replace=False)
    holes[c] = idx
    demo.loc[idx, c] = np.nan
print("\nSau khi mô phỏng missing:", demo.isnull().sum().to_dict())

fill_mean = demo.copy()
fill_mean[FEATURES] = fill_mean[FEATURES].fillna(fill_mean[FEATURES].mean())       # cách 1: mean cả cột

fill_group = demo.copy()
for c in FEATURES:                                                                    # cách 2: mean theo loài
    fill_group[c] = fill_group[c].fillna(fill_group.groupby("target")[c].transform("mean"))

err = pd.DataFrame({
    "MAE_mean_toàn_cột": [np.abs(fill_mean.loc[holes[c], c] - df.loc[holes[c], c]).mean() for c in FEATURES],
    "MAE_mean_theo_loài": [np.abs(fill_group.loc[holes[c], c] - df.loc[holes[c], c]).mean() for c in FEATURES],
}, index=FEATURES).round(3)
print("\nSai số khi điền (so với giá trị thật):")
print(err)
print("\nGIẢI THÍCH:")
print("- Cột số bị thiếu ít (< 5%) thì điền bằng MEAN (dữ liệu cân đối, ít ngoại lai) hoặc MEDIAN "
      "(nếu lệch / có ngoại lai). Cách này giữ nguyên số mẫu, không làm lệch trung bình của cột.")
print("- Tốt hơn: điền mean THEO TỪNG LOÀI (groupby('target').transform('mean')) vì kích thước hoa "
      "khác nhau rất nhiều giữa các loài. Bảng trên cho thấy sai số nhỏ hơn rõ rệt.")
print("- Cột phân loại thì điền MODE. Nếu thiếu quá nhiều (> 30-40%) thì cân nhắc bỏ cột; "
      "nếu chỉ vài dòng thiếu cả nhãn thì có thể dropna().")

# %% Question 2b: Hàm chuyển đổi tự viết + apply()
title("Q2b. CUSTOM TRANSFORMATION FUNCTIONS")


def map_species(label):
    """0 -> 'Setosa', 1 -> 'Versicolor', 2 -> 'Virginica'"""
    mapping = {0: "Setosa", 1: "Versicolor", 2: "Virginica"}
    return mapping.get(int(label), "Unknown")


def to_one_based(label):
    """Cách khác (số): 0 -> 1, 1 -> 2, 2 -> 3"""
    if label == 0:
        return 1
    elif label == 1:
        return 2
    elif label == 2:
        return 3
    return None


df["Species_Name"] = df["target"].apply(map_species)
df["target_1to3"] = df["target"].apply(to_one_based)
print(df[["target", "target_1to3", "Species_Name"]].drop_duplicates().to_string(index=False))
print("\nMẫu ngẫu nhiên sau khi thêm cột:")
print(df.sample(5, random_state=1))

# %% Question 3a: value_counts + kiểm tra cân bằng
title("Q3a. PHÂN BỐ LỚP (value_counts)")
vc = df["Species_Name"].value_counts().reindex(ORDER)
pct = (vc / vc.sum() * 100).round(2)
print(pd.DataFrame({"count": vc, "percent_%": pct}))
ratio = vc.max() / vc.min()
print("\nGIẢI THÍCH:")
print(f"- Mỗi loài có {vc.min()}-{vc.max()} mẫu ({pct.min():.1f}%-{pct.max():.1f}%), tỉ lệ lớn nhất/nhỏ nhất = {ratio:.2f}.")
print("- => Dữ liệu " + ("CÂN BẰNG hoàn toàn: không cần oversampling/undersampling, accuracy là thước đo hợp lý."
                         if ratio <= 1.5 else "MẤT CÂN BẰNG: cần stratify, xem thêm precision/recall."))

# %% Question 3b: Chia bin Petal Length theo phân vị + bar chart + mean/median/mode
title("Q3b. BINNING PETAL LENGTH THEO PHÂN VỊ")
col = "petal_length"
labels = ["Low", "Medium", "High", "Very High"]
edges = df[col].quantile([0, 0.25, 0.50, 0.75, 1.0])
print("Các mốc phân vị (0, 25, 50, 75, 100%):")
print(edges.round(3).to_string())

df["PetalLength_Bin"] = pd.qcut(df[col], q=[0, 0.25, 0.5, 0.75, 1.0], labels=labels)
# Cách tương đương: pd.cut(df[col], bins=edges.values, labels=labels, include_lowest=True)
bin_counts = df["PetalLength_Bin"].value_counts().reindex(labels)
print("\nSố mẫu mỗi bin:")
print(bin_counts)

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(bin_counts.index.astype(str), bin_counts.values,
              color=["#9ecae1", "#6baed6", "#3182bd", "#08519c"])
ax.bar_label(bars)
ax.set_title("Phân bố Petal Length theo bin phân vị")
ax.set_xlabel("Bin")
ax.set_ylabel("Số mẫu")
save(fig, "iris_q3b_petal_length_bins")

mean_v, median_v = df[col].mean(), df[col].median()
modes = df[col].mode().tolist()
print(f"\nMean   = {mean_v:.3f}")
print(f"Median = {median_v:.3f}")
print(f"Mode   = {modes}  (xuất hiện {int((df[col] == modes[0]).sum())} lần)")
print("\nBin x Loài (crosstab):")
print(pd.crosstab(df["PetalLength_Bin"], df["Species_Name"]).reindex(columns=ORDER))
print("\nGIẢI THÍCH:")
print(f"- Chia theo phân vị nên lý thuyết mỗi bin có ~25% mẫu (~{len(df) // 4}); thực tế {bin_counts.min()}-"
      f"{bin_counts.max()} mẫu vì nhiều hoa có giá trị trùng đúng mốc phân vị (vd {edges[0.25]:.2f}, "
      f"{edges[0.75]:.2f}), mà các giá trị trùng nhau bắt buộc vào cùng 1 bin.")
print(f"- Mean ({mean_v:.2f}) < median ({median_v:.2f}) và mode ({modes}) rất nhỏ: phân phối KHÔNG chuẩn "
      "mà có 2 cụm: một cụm cánh hoa ngắn (Setosa ~1-2 cm) và một cụm dài (Versicolor/Virginica ~3-7 cm).")
ct = pd.crosstab(df["PetalLength_Bin"], df["Species_Name"])
print(f"- Crosstab: bin 'Low' có {ct.loc['Low'].get('Setosa', 0)}/{ct.loc['Low'].sum()} mẫu là Setosa, "
      f"'Very High' có {ct.loc['Very High'].get('Virginica', 0)}/{ct.loc['Very High'].sum()} mẫu là Virginica "
      "-> chia bin petal length gần như đã phân được loài.")

# %% Question 4a: Ma trận tương quan + heatmap + tương quan với target
title("Q4a. CORRELATION MATRIX + HEATMAP")
corr = df[FEATURES + ["target"]].corr()
print(corr.round(3))

fig, ax = plt.subplots(figsize=(7, 5.5))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, square=True, ax=ax)
for i in range(len(corr)):                                   # đóng khung các cặp |r| >= 0.8
    for j in range(len(corr)):
        if i != j and abs(corr.iloc[i, j]) >= 0.8:
            ax.add_patch(plt.Rectangle((j, i), 1, 1, fill=False, edgecolor="black", lw=2.5))
ax.set_title("Correlation heatmap (khung đen: |r| >= 0.8)")
save(fig, "iris_q4a_corr_heatmap")

pairs = (corr.loc[FEATURES, FEATURES].where(np.triu(np.ones((4, 4), dtype=bool), k=1))
         .stack().dropna().sort_values(key=abs, ascending=False))
print("\nCác cặp đặc trưng xếp theo |r|:")
for (a, b), r in pairs.items():
    flag = "  <== TƯƠNG QUAN MẠNH" if abs(r) >= 0.8 else ""
    print(f"  {a:<13} vs {b:<13} r = {r:+.3f} ({corr_strength(r)}){flag}")


def correlation_ratio(categories, values):
    """Eta (η): mức độ 1 biến SỐ khác nhau giữa các NHÓM, thuộc [0, 1]."""
    values = pd.Series(values)
    grand = values.mean()
    ss_between = sum(len(g) * (g.mean() - grand) ** 2 for _, g in values.groupby(categories))
    ss_total = ((values - grand) ** 2).sum()
    return float(np.sqrt(ss_between / ss_total))


def cramers_v(x, y):
    """Cramér's V: liên hệ giữa 2 biến PHÂN LOẠI, thuộc [0, 1]."""
    tab = pd.crosstab(x, y).values.astype(float)
    n = tab.sum()
    expected = tab.sum(axis=1, keepdims=True) @ tab.sum(axis=0, keepdims=True) / n
    chi2 = ((tab - expected) ** 2 / expected).sum()
    return float(np.sqrt(chi2 / (n * (min(tab.shape) - 1))))


assoc = pd.DataFrame({
    "pearson_r_voi_target(0/1/2)": [corr.loc[c, "target"] for c in FEATURES],
    "eta(η)": [correlation_ratio(df["Species_Name"], df[c]) for c in FEATURES],
    "cramers_V(feature chia 4 bin)": [cramers_v(pd.qcut(df[c], 4, duplicates="drop"), df["Species_Name"])
                                      for c in FEATURES],
}, index=FEATURES).round(3)
print("\nLiên hệ giữa từng đặc trưng và LOÀI (target phân loại):")
print(assoc)

within = df.groupby("Species_Name")[["sepal_length", "sepal_width"]].apply(
    lambda g: g["sepal_length"].corr(g["sepal_width"])).reindex(ORDER)
print("\nr(sepal_length, sepal_width) TRONG TỪNG LOÀI:")
print(within.round(3))

top = pairs.index[0]
print("\nGIẢI THÍCH:")
print(f"- Mạnh nhất: {top[0]} vs {top[1]} (r = {pairs.iloc[0]:+.2f}): cánh hoa dài thì cũng rộng, gần như "
      "tỉ lệ thuận -> 2 biến mang thông tin trùng lặp (đa cộng tuyến nếu đưa cả hai vào hồi quy).")
print(f"- sepal_length cũng tương quan mạnh với petal_length (r = {corr.loc['sepal_length', 'petal_length']:+.2f}) "
      f"và petal_width (r = {corr.loc['sepal_length', 'petal_width']:+.2f}): hoa to thì mọi chiều đều lớn.")
print(f"- sepal_width tương quan YẾU và NGHỊCH với các biến còn lại "
      f"(r với sepal_length = {corr.loc['sepal_length', 'sepal_width']:+.2f}). Nhưng trong từng loài "
      f"r lại DƯƠNG ({within.min():+.2f} đến {within.max():+.2f}): tương quan toàn bộ bị đảo chiều do trộn 3 loài "
      "(nghịch lý Simpson), vì Setosa có đài NGẮN nhưng RỘNG, còn 2 loài kia đài DÀI nhưng HẸP hơn.")
print("- Target là biến PHÂN LOẠI: Pearson với mã 0/1/2 chỉ có nghĩa khi mã có thứ tự. Ở Iris mã tình cờ "
      "tăng theo kích thước hoa (Setosa < Versicolor < Virginica) nên r cao, nhưng nếu đổi mã thì r đổi theo.")
eta, cv = assoc["eta(η)"], assoc["cramers_V(feature chia 4 bin)"]
print("  Cách đúng hơn: eta (η, biến số vs nhóm) hoặc Cramér's V (sau khi chia bin biến số), đều thuộc [0, 1].")
print(f"  petal_length: η = {eta['petal_length']:.2f}, V = {cv['petal_length']:.2f}; "
      f"petal_width: η = {eta['petal_width']:.2f}, V = {cv['petal_width']:.2f} (rất mạnh). "
      f"sepal_width thấp nhất (η = {eta['sepal_width']:.2f}, V = {cv['sepal_width']:.2f}) "
      "-> petal là đặc trưng phân biệt loài tốt nhất.")

# %% Question 4b: groupby() trung bình theo loài (và theo bin)
title("Q4b. GROUPBY: TRUNG BÌNH THEO LOÀI")
g = df.groupby("Species_Name")[FEATURES].mean().reindex(ORDER).round(3)
print(g)
print("\nTrung bình theo bin Petal Length:")
print(df.groupby("PetalLength_Bin", observed=False)[FEATURES].mean().round(3))

fig, ax = plt.subplots(figsize=(9, 4.5))
g.T.plot(kind="bar", ax=ax, rot=0)
ax.set_title("Kích thước trung bình theo loài")
ax.set_ylabel("cm")
save(fig, "iris_q4b_mean_by_species")

print("\nGIẢI THÍCH:")
for c in FEATURES:
    hi, lo = g[c].idxmax(), g[c].idxmin()
    print(f"- {c}: cao nhất {hi} ({g.loc[hi, c]:.2f}), thấp nhất {lo} ({g.loc[lo, c]:.2f}), "
          f"gấp {g.loc[hi, c] / g.loc[lo, c]:.1f} lần.")
print(f"- Petal của Setosa nhỏ hơn hẳn (petal_width TB {g.loc['Setosa', 'petal_width']:.2f} cm so với "
      f"{g.loc['Virginica', 'petal_width']:.2f} cm ở Virginica), nên chỉ cần petal là tách được Setosa.")
print("- Versicolor nằm giữa Setosa và Virginica ở hầu hết các số đo. Riêng sepal_width thì ngược lại: "
      f"Setosa lại có đài RỘNG nhất ({g.loc['Setosa', 'sepal_width']:.2f} cm).")
print("- Kích thước tăng dần Setosa < Versicolor < Virginica (trừ sepal_width).")

# %% Question 5a: Phân bố Species (bar + pie) + KDE từng đặc trưng theo loài
title("Q5a. BIỂU ĐỒ PHÂN BỐ SPECIES + KDE")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
sns.countplot(data=df, x="Species_Name", order=ORDER, ax=axes[0])
for p in axes[0].patches:
    axes[0].annotate(int(p.get_height()), (p.get_x() + p.get_width() / 2, p.get_height()),
                     ha="center", va="bottom")
axes[0].set_title("Count plot: số mẫu mỗi loài")
axes[1].pie(vc.values, labels=vc.index, autopct="%1.1f%%", startangle=90)
axes[1].set_title("Pie chart: tỉ lệ mỗi loài")
save(fig, "iris_q5a_species_bar_pie")

fig, axes = plt.subplots(2, 2, figsize=(11, 7))
for ax, c in zip(axes.ravel(), FEATURES):
    sns.kdeplot(data=df, x=c, hue="Species_Name", hue_order=ORDER, fill=True, common_norm=False, ax=ax)
    ax.set_title(f"KDE: {c} theo loài")
save(fig, "iris_q5a_kde_by_species")
print("GIẢI THÍCH:")
print("- Bar/pie: 3 loài bằng nhau (33.3% mỗi loài), dữ liệu cân bằng.")
print("- KDE: với petal_length và petal_width, đường của Setosa tách HẲN khỏi 2 loài còn lại; "
      "Versicolor và Virginica chồng lấn một phần nhỏ. Với sepal_width, 3 đường chồng lấn nhiều.")

# %% Question 5b: Seaborn + hue: phân bố Sepal Width theo loài
title("Q5b. SEPAL WIDTH THEO LOÀI (seaborn, hue)")
feat = "sepal_width"
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
sns.stripplot(data=df, x="Species_Name", y=feat, hue="Species_Name", order=ORDER, hue_order=ORDER,
              dodge=False, jitter=0.25, ax=axes[0, 0])
sns.boxplot(data=df, x="Species_Name", y=feat, hue="Species_Name", order=ORDER, hue_order=ORDER,
            dodge=False, ax=axes[0, 1])
sns.violinplot(data=df, x="Species_Name", y=feat, hue="Species_Name", order=ORDER, hue_order=ORDER,
               dodge=False, ax=axes[1, 0])
sns.histplot(data=df, x=feat, hue="Species_Name", hue_order=ORDER, kde=True, element="step", ax=axes[1, 1])
for ax, name in zip(axes.ravel(), ["stripplot", "boxplot", "violinplot", "histplot + KDE"]):
    ax.set_title(f"{name}: {feat} theo loài")
    if name != "histplot + KDE" and ax.get_legend() is not None:
        ax.get_legend().remove()
save(fig, "iris_q5b_sepal_width_by_species")

stats = df.groupby("Species_Name")[feat].describe().reindex(ORDER)[["min", "25%", "50%", "75%", "max"]]
print(stats.round(2))


def iqr_overlap(a, b):
    lo, hi = max(stats.loc[a, "25%"], stats.loc[b, "25%"]), min(stats.loc[a, "75%"], stats.loc[b, "75%"])
    return max(0.0, hi - lo)


print("\nGIẢI THÍCH:")
print(f"- Setosa có sepal_width cao nhất (median {stats.loc['Setosa', '50%']:.2f} cm), "
      f"Versicolor thấp nhất (median {stats.loc['Versicolor', '50%']:.2f}), "
      f"Virginica ở giữa ({stats.loc['Virginica', '50%']:.2f}).")
print(f"- Hộp (50% giữa) của Versicolor và Virginica chồng nhau {iqr_overlap('Versicolor', 'Virginica'):.2f} cm. "
      f"Hộp của Setosa không chồng với 2 loài kia ({iqr_overlap('Setosa', 'Virginica'):.2f} cm), "
      "nhưng râu (min-max) của cả 3 loài vẫn giao nhau "
      f"(Setosa {stats.loc['Setosa', 'min']:.1f}-{stats.loc['Setosa', 'max']:.1f}, "
      f"Virginica {stats.loc['Virginica', 'min']:.1f}-{stats.loc['Virginica', 'max']:.1f}).")
print("- => Chỉ dùng sepal_width thì KHÔNG tách được các loài (nhất là Versicolor vs Virginica). "
      "Nó chỉ giúp phần nào nhận ra Setosa. Ngược lại petal_length/petal_width tách Setosa hoàn toàn (Q4a, Q5a).")
print("- Violin/strip cho thấy thêm hình dạng phân phối: mỗi loài gần chuẩn, có vài điểm ngoại lai "
      f"(mẫu Setosa thấp nhất chỉ {stats.loc['Setosa', 'min']:.1f} cm, nằm ngoài râu boxplot).")

# %% Kết luận
title("KẾT LUẬN EDA")
print("1. 150 mẫu, 4 đặc trưng số, 3 loài cân bằng (50/50/50), không có missing.")
print("2. Petal length và petal width tương quan rất mạnh với nhau và là 2 đặc trưng phân biệt loài tốt nhất.")
print("3. Setosa tách biệt hoàn toàn nhờ cánh hoa nhỏ. Versicolor và Virginica chồng lấn một phần.")
print("4. Sepal width là đặc trưng yếu nhất. Tương quan âm toàn bộ của nó là do trộn các loài (Simpson).")
