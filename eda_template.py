"""
EDA TEMPLATE - dạng đề "Question 1 -> 5" (như đề Iris) cho BẤT KỲ bộ dữ liệu phân loại nào.
ĐỀ MỚI: CHỈ SỬA KHỐI "CẤU HÌNH" ngay bên dưới (nguồn dữ liệu, cột nhãn, tên lớp, cột để bin, cột để vẽ hue).
Mọi dòng GIẢI THÍCH đều tự sinh từ số liệu, không ghi cứng tên cột / tên lớp.
File tự chứa: chỉ cần pandas, numpy, matplotlib, seaborn, scikit-learn.
Chạy:  python eda_template.py   (hoặc từng khối # %% trong VS Code / Spyder / Jupyter)
Hướng dẫn chi tiết: HUONG_DAN_DE_MOI.md, mục 4.
"""
# %% CẤU HÌNH - ĐỀ MỚI CHỈ SỬA KHỐI NÀY
SOURCE = "sklearn"                 # "sklearn" (dùng load_xxx có sẵn) hoặc "csv"
SKLEARN_DATASET = "load_iris"      # load_iris / load_wine / load_breast_cancer (bộ PHÂN LOẠI)
CSV_PATH = "data/Iris.csv"         # dùng khi SOURCE = "csv"
CSV_SEP = None                     # None = tự đoán dấu phân cách; hoặc ";" / "\t"
TARGET = "Species"                 # cột nhãn trong file CSV (SOURCE = "sklearn" thì bỏ qua)
DROP_COLS = ["Id"]                 # cột ID / không dùng (bỏ qua nếu không có)

# Tên lớp: dict {mã: tên}. None = tự lấy (sklearn: target_names; CSV: giá trị gốc của cột nhãn)
CLASS_NAMES = {0: "Setosa", 1: "Versicolor", 2: "Virginica"}
LABEL_COL = "Species_Name"         # tên cột mới chứa nhãn dạng chữ (đề Iris: Species_Name)

BIN_COL = "petal_length"           # cột số để chia bin theo phân vị (None = tự chọn cột phân biệt lớp tốt nhất)
BIN_LABELS = ["Low", "Medium", "High", "Very High"]
HUE_COL = "sepal_width"            # cột số vẽ strip/box/violin theo lớp (None = tự chọn cột phân biệt KÉM nhất)
UNIT = "cm"                        # đơn vị in trong giải thích ("" nếu không có)

# %% setup
import os
import re
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib

if os.environ.get("NO_SHOW") == "1":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn import datasets

warnings.filterwarnings("ignore")
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SHOW_PLOTS = os.environ.get("NO_SHOW") != "1"
try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:                  # Jupyter
    HERE = os.getcwd()
OUT_DIR = os.path.join(HERE, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
U = f" {UNIT}" if UNIT else ""


def title(text):
    print("\n" + "=" * 70 + "\n " + text + "\n" + "=" * 70)


def save(fig, name):
    fig.tight_layout()
    path = os.path.join(OUT_DIR, "eda_" + name + ".png")
    fig.savefig(path, dpi=110)
    print(f"   -> Đã lưu biểu đồ: {path}")
    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)


def clean_name(c):
    """'sepal length (cm)' -> 'sepal_length'; 'SepalLengthCm' -> 'sepal_length'"""
    c = re.sub(r"\s*\((cm|mm|m|g|kg)\)\s*$", "", str(c).strip())
    c = re.sub(r"Cm$", "", c)
    c = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", c)          # CamelCase -> snake_case
    return re.sub(r"[^0-9a-zA-Z_/]+", "_", c).strip("_").lower()


def corr_strength(r):
    a = abs(r)
    s = ("rất mạnh" if a >= 0.8 else "mạnh" if a >= 0.6 else "trung bình" if a >= 0.4
         else "yếu" if a >= 0.2 else "gần như không có")
    return f"{s}, {'thuận' if r > 0 else 'nghịch'}"


# %% Question 1a: Load dữ liệu, số bản ghi / số feature, 5 dòng cuối, tên feature và lớp
title("Q1a. LOAD DỮ LIỆU")
if SOURCE == "sklearn":
    data = getattr(datasets, SKLEARN_DATASET)()
    X, y = data.data, data.target                   # Features, Labels
    print(data.DESCR[:500], "...\n")                # print(data.DESCR) để xem đầy đủ
    feature_names = list(data.feature_names)
    df = pd.DataFrame(X, columns=[clean_name(c) for c in feature_names])
    df["target"] = y
    names = CLASS_NAMES or {i: str(n).title() for i, n in enumerate(data.target_names)}
else:
    raw = pd.read_csv(os.path.join(HERE, CSV_PATH), sep=CSV_SEP, engine="python")
    raw = raw.drop(columns=[c for c in DROP_COLS if c in raw.columns])
    feature_names = [c for c in raw.columns if c != TARGET]
    df = raw.rename(columns={c: clean_name(c) for c in feature_names})
    labels_raw = df.pop(TARGET)
    if pd.api.types.is_numeric_dtype(labels_raw):
        df["target"] = labels_raw.astype(int)
        names = CLASS_NAMES or {int(v): str(v) for v in sorted(labels_raw.dropna().unique())}
    else:                                           # nhãn là chữ -> mã số 0, 1, 2... theo thứ tự chữ cái
        cats = sorted(labels_raw.dropna().unique())
        df["target"] = labels_raw.map({n: i for i, n in enumerate(cats)})
        names = CLASS_NAMES or {i: re.sub(r"^Iris-", "", str(n)).title() for i, n in enumerate(cats)}

FEATURES = [c for c in df.columns if c != "target" and pd.api.types.is_numeric_dtype(df[c])]
OTHER = [c for c in df.columns if c not in FEATURES + ["target"]]
ORDER = [names[k] for k in sorted(names)]

print(f"Tổng số bản ghi (samples): {len(df)}")
print(f"Số đặc trưng (features)  : {len(df.columns) - 1} ({len(FEATURES)} cột số"
      + (f", {len(OTHER)} cột chữ: {OTHER}" if OTHER else "") + ") + 1 cột nhãn 'target'")
print("\n5 dòng cuối (df.tail()):")
print(df.tail(5))
print("\nTên feature   :", feature_names)
print("Các lớp target:", names)

# %% Question 1b: min/max, kiểm tra missing, cấu trúc dữ liệu
title("Q1b. TÓM TẮT DỮ LIỆU")
summary = df[FEATURES].agg(["min", "max"]).T
summary["range"] = summary["max"] - summary["min"]
print(summary.round(3))
print("\nThống kê mô tả (describe):")
print(df[FEATURES].describe().round(2))
n_missing = int(df.isnull().sum().sum())
print("\nSố giá trị thiếu mỗi cột:")
print(df.isnull().sum())
print(f"Số dòng trùng lặp: {df.duplicated().sum()}")
print("\nKiểu dữ liệu (df.info()):")
df.info()

print("\nGIẢI THÍCH:")
dtypes = df[FEATURES].dtypes.astype(str).value_counts().to_dict()
print(f"- {len(df)} mẫu, {len(FEATURES)} đặc trưng số (kiểu {dtypes}), nhãn 'target' gồm {len(names)} lớp: {ORDER}.")
for c in FEATURES[:12]:
    print(f"- {c}: từ {summary.loc[c, 'min']:.4g} đến {summary.loc[c, 'max']:.4g}{U}.")
if len(FEATURES) > 12:
    print(f"- ... (còn {len(FEATURES) - 12} cột, xem bảng trên)")
scale = summary["max"].max() / max(summary["max"].min(), 1e-9)
print(f"- Cột có khoảng giá trị lớn nhất: '{summary['range'].idxmax()}'."
      + (f" Các cột chênh nhau về thang đo tới ~{scale:.0f} lần -> cần chuẩn hóa nếu dùng cho mô hình."
         if scale > 20 else ""))
print(f"- Missing = {n_missing}: " + ("dữ liệu sạch." if n_missing == 0 else "cần xử lý ở Q2a."))

# %% Question 2a: Xử lý missing
title("Q2a. MISSING VALUE HANDLING")
n_dup = int(df.duplicated().sum())
if n_dup:                                           # dòng trùng hoàn toàn -> xóa trước khi thống kê
    df = df.drop_duplicates().reset_index(drop=True)
    print(f"Đã xóa {n_dup} dòng trùng lặp -> còn {len(df)} dòng.")
for c in OTHER:                                     # cột chữ viết lộn xộn: ' male', 'MALE', 'Male' -> 1 cách viết
    s_ = df[c].astype("string").str.strip()
    key = s_.str.lower()
    if key.nunique() < df[c].nunique():
        canon = s_.groupby(key).agg(lambda v: v.value_counts().index[0])   # cách viết phổ biến nhất
        before = sorted(df[c].dropna().unique().tolist())
        df[c] = key.map(canon).astype(object).where(df[c].notna())
        print(f"Chuẩn hóa cột '{c}': {before} -> {sorted(df[c].dropna().unique().tolist())}")
miss = df.isnull().sum()
print("Missing mỗi cột:", miss[miss > 0].to_dict() or "không có")
if n_missing:                                       # CÓ missing: điền thật
    for c in FEATURES:
        if df[c].isnull().any():
            df[c] = df[c].fillna(df.groupby("target")[c].transform("median")).fillna(df[c].median())
    for c in OTHER:
        if df[c].isnull().any():
            df[c] = df[c].fillna(df[c].mode()[0])
    df = df.dropna(subset=["target"])
    print("Sau khi điền: còn", int(df.isnull().sum().sum()), "giá trị thiếu")
    print("GIẢI THÍCH: cột số điền bằng MEDIAN theo từng lớp (ít bị ảnh hưởng bởi ngoại lai, giữ đặc trưng "
          "riêng của mỗi lớp); cột chữ điền bằng MODE; dòng thiếu nhãn thì bỏ.")
    print("  Lưu ý: điền theo lớp dùng thông tin nhãn, chỉ hợp lý cho EDA. Khi huấn luyện mô hình, điền bằng "
          "median toàn cột tính trên tập train (vd SimpleImputer trong Pipeline) để tránh rò rỉ dữ liệu.")
    print("  Nếu đề chỉ định cách điền (vd median theo một cột khác), sửa 2 vòng for ngay phía trên.")
else:                                               # KHÔNG có missing: mô phỏng để giải thích
    print("=> Xác nhận: dữ liệu KHÔNG có giá trị thiếu.")
    demo = df.copy()
    rng = np.random.default_rng(42)
    holes = {}
    for c in FEATURES:
        idx = rng.choice(demo.index, size=max(3, len(df) // 20), replace=False)
        holes[c] = idx
        demo.loc[idx, c] = np.nan
    fill_mean = demo[FEATURES].fillna(demo[FEATURES].mean())
    fill_group = demo[FEATURES].copy()
    for c in FEATURES:
        fill_group[c] = fill_group[c].fillna(demo.groupby("target")[c].transform("mean"))
    err = pd.DataFrame({
        "MAE_mean_toàn_cột": [np.abs(fill_mean.loc[holes[c], c] - df.loc[holes[c], c]).mean() for c in FEATURES],
        "MAE_mean_theo_lớp": [np.abs(fill_group.loc[holes[c], c] - df.loc[holes[c], c]).mean() for c in FEATURES],
    }, index=FEATURES).round(3)
    print(f"\nMô phỏng: xóa ngẫu nhiên ~5% mỗi cột rồi điền lại. Sai số so với giá trị thật:")
    print(err)
    better = (err["MAE_mean_theo_lớp"] < err["MAE_mean_toàn_cột"]).mean()
    print("\nGIẢI THÍCH:")
    print("- Cột số thiếu ít (< 5%) thì điền bằng MEAN (phân phối cân đối) hoặc MEDIAN (lệch / có ngoại lai) "
          "để giữ nguyên số mẫu.")
    print(f"- Điền mean THEO TỪNG LỚP (groupby('target').transform('mean')) cho sai số nhỏ hơn ở "
          f"{better:.0%} số cột, vì giá trị khác nhau giữa các lớp.")
    print("- Cột chữ điền bằng MODE. Thiếu quá nhiều (> 30-40%) thì cân nhắc bỏ cột.")

# %% Question 2b: Hàm chuyển đổi tự viết + apply()
title("Q2b. CUSTOM TRANSFORMATION FUNCTIONS")


def map_label(code):
    """Mã lớp -> tên lớp, vd 0 -> 'Setosa'"""
    return names.get(int(code), "Unknown")


def to_one_based(code):
    """Cách khác (số): 0 -> 1, 1 -> 2, 2 -> 3, ..."""
    return int(code) + 1


df[LABEL_COL] = df["target"].apply(map_label)
df["target_1based"] = df["target"].apply(to_one_based)
print(df[["target", "target_1based", LABEL_COL]].drop_duplicates().sort_values("target").to_string(index=False))

# %% Question 3a: value_counts + kiểm tra cân bằng
title("Q3a. PHÂN BỐ LỚP (value_counts)")
vc = df[LABEL_COL].value_counts().reindex(ORDER).fillna(0).astype(int)
pct = (vc / vc.sum() * 100).round(2)
print(pd.DataFrame({"count": vc, "percent_%": pct}))
ratio = vc.max() / max(vc.min(), 1)
print("\nGIẢI THÍCH:")
if vc.max() == vc.min():
    print(f"- Mỗi lớp đều có {vc.max()} mẫu ({pct.max():.1f}%); tỉ lệ lớn nhất/nhỏ nhất = 1.00.")
else:
    print(f"- Lớp nhiều nhất '{vc.idxmax()}' ({vc.max()} mẫu, {pct.max():.1f}%), ít nhất '{vc.idxmin()}' "
          f"({vc.min()} mẫu, {pct.min():.1f}%); tỉ lệ lớn nhất/nhỏ nhất = {ratio:.2f}.")
if ratio <= 1.2:
    print("- => CÂN BẰNG: không cần oversampling/undersampling, accuracy là thước đo hợp lý.")
elif ratio <= 1.5:
    print("- => Hơi lệch nhưng vẫn chấp nhận được; nên dùng stratify khi chia train/test.")
else:
    print("- => MẤT CÂN BẰNG: cần stratify, xem precision/recall/F1 thay vì chỉ accuracy, "
          "cân nhắc class_weight='balanced'.")

# %% Tính trước độ phân biệt lớp của từng đặc trưng (dùng cho Q3b, Q4, Q5)


def correlation_ratio(categories, values):
    """Eta (η): biến SỐ khác nhau thế nào giữa các NHÓM, thuộc [0, 1]."""
    values = pd.Series(values)
    grand = values.mean()
    ss_between = sum(len(g) * (g.mean() - grand) ** 2 for _, g in values.groupby(categories))
    ss_total = ((values - grand) ** 2).sum()
    return float(np.sqrt(ss_between / ss_total)) if ss_total else 0.0


def cramers_v(x, y):
    """Cramér's V: liên hệ giữa 2 biến PHÂN LOẠI, thuộc [0, 1]."""
    tab = pd.crosstab(x, y).values.astype(float)
    n = tab.sum()
    expected = tab.sum(axis=1, keepdims=True) @ tab.sum(axis=0, keepdims=True) / n
    chi2 = ((tab - expected) ** 2 / expected).sum()
    return float(np.sqrt(chi2 / (n * (min(tab.shape) - 1))))


eta = pd.Series({c: correlation_ratio(df[LABEL_COL], df[c]) for c in FEATURES}).sort_values(ascending=False)
BIN = BIN_COL if BIN_COL in df.columns else eta.index[0]
HUE = HUE_COL if HUE_COL in df.columns else eta.index[-1]

# %% Question 3b: Chia bin theo phân vị + bar chart + mean/median/mode
title(f"Q3b. BINNING '{BIN}' THEO PHÂN VỊ")
edges = df[BIN].quantile([0, 0.25, 0.50, 0.75, 1.0])
print("Các mốc phân vị (0, 25, 50, 75, 100%):")
print(edges.round(3).to_string())
BIN_NEW = f"{BIN}_bin"
try:
    df[BIN_NEW] = pd.qcut(df[BIN], q=[0, 0.25, 0.5, 0.75, 1.0], labels=BIN_LABELS)
except ValueError:                                  # mốc trùng nhau (nhiều giá trị giống hệt) -> xếp hạng trước
    df[BIN_NEW] = pd.qcut(df[BIN].rank(method="first"), q=4, labels=BIN_LABELS)
    print("(Mốc phân vị bị trùng nên chia theo thứ hạng: rank(method='first'))")
# Cách tương đương: pd.cut(df[BIN], bins=edges.values, labels=BIN_LABELS, include_lowest=True)
bin_counts = df[BIN_NEW].value_counts().reindex(BIN_LABELS)
print("\nSố mẫu mỗi bin:")
print(bin_counts)

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar([str(b) for b in BIN_LABELS], bin_counts.values, color=["#9ecae1", "#6baed6", "#3182bd", "#08519c"])
ax.bar_label(bars)
ax.set_title(f"Phân bố '{BIN}' theo bin phân vị")
ax.set_xlabel("Bin")
ax.set_ylabel("Số mẫu")
save(fig, "q3b_bins")

mean_v, median_v = df[BIN].mean(), df[BIN].median()
modes = df[BIN].mode().tolist()
print(f"\nMean   = {mean_v:.3f}")
print(f"Median = {median_v:.3f}")
print(f"Mode   = {modes[:5]}{' ...' if len(modes) > 5 else ''}  (xuất hiện {int((df[BIN] == modes[0]).sum())} lần)")
ct = pd.crosstab(df[BIN_NEW], df[LABEL_COL]).reindex(index=BIN_LABELS, columns=ORDER).fillna(0).astype(int)
print("\nBin x Lớp (crosstab):")
print(ct)

print("\nGIẢI THÍCH:")
print(f"- Chia theo phân vị nên lý thuyết mỗi bin có ~25% mẫu (~{len(df) // 4}); thực tế {bin_counts.min()}-"
      f"{bin_counts.max()} mẫu" + (" vì nhiều giá trị trùng đúng mốc phân vị." if bin_counts.max() - bin_counts.min() > 2
                                   else "."))
skew = df[BIN].skew()
shape = ("lệch PHẢI (đuôi dài bên phải)" if skew > 0.5 else "lệch TRÁI (đuôi dài bên trái)" if skew < -0.5
         else "khá cân đối")
print(f"- Mean {mean_v:.3f} {'>' if mean_v > median_v else '<' if mean_v < median_v else '='} median {median_v:.3f}, "
      f"skewness = {skew:.2f} -> phân phối {shape}.")
if abs(mean_v - median_v) > 0.25 * df[BIN].std():
    print("- Nhưng mean và median chênh nhau khá xa so với độ lệch chuẩn: xem histogram/KDE, phân phối có thể có "
          "NHIỀU CỤM (mỗi lớp tạo một cụm) chứ không phải một đỉnh.")
for b in BIN_LABELS:
    row = ct.loc[b]
    if row.sum():
        print(f"- Bin '{b}': lớp chiếm nhiều nhất là '{row.idxmax()}' ({row.max()}/{row.sum()} = {row.max() / row.sum():.0%}).")

# %% Question 4a: Ma trận tương quan + heatmap + tương quan với target
title("Q4a. CORRELATION MATRIX + HEATMAP")
corr = df[FEATURES + ["target"]].corr()
print(corr.round(3))

big = len(corr) > 10
fig, ax = plt.subplots(figsize=(max(7, 0.65 * len(corr)), max(5.5, 0.55 * len(corr))))
sns.heatmap(corr, annot=not big, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, square=True, ax=ax)
for i in range(len(corr)):                          # đóng khung các cặp |r| >= 0.8
    for j in range(len(corr)):
        if i != j and abs(corr.iloc[i, j]) >= 0.8:
            ax.add_patch(plt.Rectangle((j, i), 1, 1, fill=False, edgecolor="black", lw=2))
ax.set_title("Correlation heatmap (khung đen: |r| >= 0.8)")
save(fig, "q4a_corr_heatmap")

n = len(FEATURES)
pairs = (corr.loc[FEATURES, FEATURES].where(np.triu(np.ones((n, n), dtype=bool), k=1))
         .stack().dropna().sort_values(key=abs, ascending=False))
print("\nCác cặp đặc trưng xếp theo |r| (tối đa 10 cặp):")
for (a, b), r in pairs.head(10).items():
    print(f"  {a:<22} vs {b:<22} r = {r:+.3f} ({corr_strength(r)})" + ("  <== MẠNH" if abs(r) >= 0.8 else ""))

assoc = pd.DataFrame({
    "pearson_r_voi_target_ma_so": corr.loc[FEATURES, "target"],
    "eta(η)": [correlation_ratio(df[LABEL_COL], df[c]) for c in FEATURES],
    "cramers_V(chia 4 bin)": [cramers_v(pd.qcut(df[c].rank(method="first"), 4), df[LABEL_COL]) for c in FEATURES],
}, index=FEATURES).sort_values("eta(η)", ascending=False).round(3)
print("\nLiên hệ giữa từng đặc trưng và LỚP (target phân loại), xếp theo η:")
print(assoc)

print("\nGIẢI THÍCH:")
(a, b), r = pairs.index[0], pairs.iloc[0]
print(f"- Cặp mạnh nhất: {a} vs {b} (r = {r:+.2f}, {corr_strength(r)}) -> 2 biến mang thông tin trùng lặp "
      "(đa cộng tuyến nếu đưa cả hai vào hồi quy).")
strong = pairs[pairs.abs() >= 0.8]
print(f"- Có {len(strong)} cặp |r| >= 0.8; " +
      (f"cặp yếu nhất: {pairs.index[-1][0]} vs {pairs.index[-1][1]} (r = {pairs.iloc[-1]:+.2f})." if len(pairs) else ""))
# Nghịch lý Simpson: tương quan toàn bộ ngược dấu với tương quan trong từng lớp
for (a, b), r in pairs.head(15).items():
    within = df.groupby(LABEL_COL).apply(lambda g: g[a].corr(g[b])).dropna()
    if len(within) and abs(r) >= 0.1 and (np.sign(within) != np.sign(r)).all():
        print(f"- Chú ý: {a} vs {b} toàn bộ r = {r:+.2f} nhưng TRONG từng lớp r = {within.min():+.2f} đến "
              f"{within.max():+.2f} (ngược dấu) -> nghịch lý Simpson, do trộn các lớp có kích thước khác nhau.")
        break
print("- Target là biến PHÂN LOẠI: Pearson với mã 0/1/2 chỉ có ý nghĩa khi mã có thứ tự; đổi cách đánh mã thì r "
      "đổi theo. Cách đúng hơn: eta (η, biến số vs nhóm) hoặc Cramér's V (sau khi chia bin), đều thuộc [0, 1].")
top, low = assoc.index[0], assoc.index[-1]
print(f"- Phân biệt lớp tốt nhất: '{top}' (η = {assoc.loc[top, 'eta(η)']:.2f}, V = "
      f"{assoc.loc[top, 'cramers_V(chia 4 bin)']:.2f}); kém nhất: '{low}' (η = {assoc.loc[low, 'eta(η)']:.2f}).")

# %% Question 4b: groupby() trung bình theo lớp (và theo bin)
title("Q4b. GROUPBY: TRUNG BÌNH THEO LỚP")
g = df.groupby(LABEL_COL)[FEATURES].mean().reindex(ORDER)
print(g.round(3))
print(f"\nTrung bình theo bin '{BIN}':")
print(df.groupby(BIN_NEW, observed=False)[FEATURES].mean().round(3))

show = list(eta.index[:6])
fig, ax = plt.subplots(figsize=(10, 4.5))
(g[show] / g[show].max().replace(0, 1)).T.plot(kind="bar", ax=ax, rot=20)
ax.set_title("Trung bình theo lớp (chia cho giá trị lớn nhất mỗi cột để cùng thang đo)")
save(fig, "q4b_mean_by_class")

print("\nGIẢI THÍCH:")
for c in eta.index[:8]:
    hi, lo = g[c].idxmax(), g[c].idxmin()
    ratio_txt = f", gấp {g.loc[hi, c] / g.loc[lo, c]:.1f} lần" if g.loc[lo, c] > 0 else ""
    print(f"- {c}: cao nhất '{hi}' ({g.loc[hi, c]:.3g}), thấp nhất '{lo}' ({g.loc[lo, c]:.3g}){ratio_txt}.")
order_main = g[eta.index[0]].sort_values().index.tolist()
print(f"- Theo '{eta.index[0]}' (đặc trưng phân biệt tốt nhất), thứ tự các lớp: {' < '.join(order_main)}.")

# %% Question 5a: Phân bố lớp (bar + pie) + KDE từng đặc trưng theo lớp
title("Q5a. BIỂU ĐỒ PHÂN BỐ LỚP + KDE")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
sns.countplot(data=df, x=LABEL_COL, order=ORDER, ax=axes[0])
for p in axes[0].patches:
    axes[0].annotate(int(p.get_height()), (p.get_x() + p.get_width() / 2, p.get_height()), ha="center", va="bottom")
axes[0].set_title("Count plot: số mẫu mỗi lớp")
axes[1].pie(vc.values, labels=vc.index, autopct="%1.1f%%", startangle=90)
axes[1].set_title("Pie chart: tỉ lệ mỗi lớp")
save(fig, "q5a_class_bar_pie")

kde_cols = list(eta.index[:6])                      # tối đa 6 cột phân biệt tốt nhất
rows = int(np.ceil(len(kde_cols) / 2))
fig, axes = plt.subplots(rows, 2, figsize=(11, 3.4 * rows))
axes = np.array(axes).ravel()
for ax, c in zip(axes, kde_cols):
    sns.kdeplot(data=df, x=c, hue=LABEL_COL, hue_order=ORDER, fill=True, common_norm=False, ax=ax)
    ax.set_title(f"KDE: {c} theo lớp")
for ax in axes[len(kde_cols):]:
    ax.set_visible(False)
save(fig, "q5a_kde_by_class")
print("GIẢI THÍCH:")
print(f"- Bar/pie: xem Q3a (tỉ lệ lớn nhất/nhỏ nhất = {ratio:.2f}).")
print(f"- KDE: '{kde_cols[0]}' (η = {eta.iloc[0]:.2f}) có các đường cong theo lớp tách nhau rõ nhất; "
      f"'{kde_cols[-1]}' (η = {eta[kde_cols[-1]]:.2f}) chồng lấn nhiều hơn. η càng gần 1 thì càng ít chồng lấn.")

# %% Question 5b: Seaborn + hue: phân bố HUE theo lớp
title(f"Q5b. '{HUE}' THEO LỚP (seaborn, hue)")
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
kw = dict(data=df, x=LABEL_COL, y=HUE, hue=LABEL_COL, order=ORDER, hue_order=ORDER, dodge=False)
sns.stripplot(jitter=0.25, ax=axes[0, 0], **kw)
sns.boxplot(ax=axes[0, 1], **kw)
sns.violinplot(ax=axes[1, 0], **kw)
sns.histplot(data=df, x=HUE, hue=LABEL_COL, hue_order=ORDER, kde=True, element="step", ax=axes[1, 1])
for ax, name in zip(axes.ravel(), ["stripplot", "boxplot", "violinplot", "histplot + KDE"]):
    ax.set_title(f"{name}: {HUE} theo lớp")
    if name != "histplot + KDE" and ax.get_legend() is not None:
        ax.get_legend().remove()
save(fig, "q5b_hue_plots")

stats = df.groupby(LABEL_COL)[HUE].describe().reindex(ORDER)[["min", "25%", "50%", "75%", "max"]]
print(stats.round(3))


def iqr_overlap(a, b):
    lo_, hi_ = max(stats.loc[a, "25%"], stats.loc[b, "25%"]), min(stats.loc[a, "75%"], stats.loc[b, "75%"])
    return max(0.0, hi_ - lo_)


print("\nGIẢI THÍCH:")
med = stats["50%"].sort_values()
print(f"- Median '{HUE}': " + ", ".join(f"{k} {v:.3g}{U}" for k, v in med.items()) +
      f" -> '{med.index[-1]}' cao nhất, '{med.index[0]}' thấp nhất.")
for i, a in enumerate(ORDER):
    for b in ORDER[i + 1:]:
        ov = iqr_overlap(a, b)
        print(f"- Hộp (50% giữa) của {a} và {b}: " +
              (f"chồng nhau {ov:.3g}{U}." if ov > 0 else "KHÔNG chồng nhau -> tách khá rõ."))
h = eta[HUE]
verdict = ("tách các lớp RẤT TỐT" if h >= 0.8 else "tách các lớp KHÁ" if h >= 0.6
           else "chỉ tách được một phần, nhiều chồng lấn" if h >= 0.4 else "gần như KHÔNG tách được các lớp")
print(f"- η('{HUE}') = {h:.2f}: dùng riêng đặc trưng này {verdict}. "
      f"Đặc trưng tách tốt nhất là '{eta.index[0]}' (η = {eta.iloc[0]:.2f}).")
print("- Strip/violin cho thấy thêm hình dạng phân phối và các điểm ngoại lai (chấm nằm ngoài râu boxplot).")

# %% Kết luận
title("KẾT LUẬN EDA")
print(f"1. {len(df)} mẫu, {len(FEATURES)} đặc trưng số, {len(names)} lớp "
      f"({'cân bằng' if ratio <= 1.2 else 'không cân bằng'}), missing ban đầu = {n_missing}.")
print(f"2. Cặp tương quan mạnh nhất: {pairs.index[0][0]} - {pairs.index[0][1]} (r = {pairs.iloc[0]:+.2f}).")
print(f"3. Đặc trưng phân biệt lớp tốt nhất: {', '.join(eta.index[:2])}; kém nhất: {eta.index[-1]}.")
print(f"4. Theo '{eta.index[0]}', thứ tự các lớp: {' < '.join(order_main)}.")
