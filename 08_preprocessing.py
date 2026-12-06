"""
08 - TIỀN XỬ LÝ DỮ LIỆU (từng bước, làm "bằng tay" để dễ giải thích)
 1. Xử lý giá trị thiếu (missing)
 2. Xử lý biến phân loại: Label Encoding / One-Hot Encoding
 3. Chuẩn hóa: StandardScaler (z-score) / MinMaxScaler (0-1)
 4. Chia tập huấn luyện / kiểm tra (train_test_split)
 + Cách gọn bằng Pipeline/ColumnTransformer (dùng trong 09, 10)
Chạy:  python 08_preprocessing.py

QUAN TRỌNG: fit scaler/encoder trên TẬP TRAIN, rồi chỉ transform tập TEST (tránh rò rỉ dữ liệu).
"""
# %% setup
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder
import config
from utils import load_data, num_cols, cat_cols, pick_class_target, title
from preprocess import prepare_xy, build_preprocessor, feature_names

df = load_data()
target = pick_class_target(df)

# %% 0. Tách X, y (bỏ ID, cột rò rỉ)
title("0. TÁCH X (đặc trưng) VÀ y (mục tiêu)")
X, y, nums, cats = prepare_xy(df, target, extra_drop=config.CLASS_DROP)
print("Target:", target)
print("Cột số      :", nums)
print("Cột phân loại:", cats)
print("X shape:", X.shape, "| y shape:", y.shape)

# %% 1. Xử lý missing
title("1. XỬ LÝ GIÁ TRỊ THIẾU")
print("Missing trước:\n", X.isnull().sum()[X.isnull().sum() > 0])
X = X.copy()
for c in nums:
    X[c] = X[c].fillna(X[c].median())          # số: median (hoặc mean)
for c in cats:
    X[c] = X[c].fillna(X[c].mode()[0])         # chữ: giá trị xuất hiện nhiều nhất
print("Missing sau:", int(X.isnull().sum().sum()))
# Cách khác: df.dropna()  (xóa dòng thiếu) | df.dropna(subset=["col"]) | df.drop_duplicates()

# %% 2. Mã hóa biến phân loại
title("2. MÃ HÓA BIẾN PHÂN LOẠI")
# 2a. Label Encoding (biến có thứ bậc hoặc mã hóa target dạng chữ)
if cats:
    le = LabelEncoder()
    demo = le.fit_transform(X[cats[0]])
    print(f"LabelEncoder '{cats[0]}':", dict(zip(le.classes_, le.transform(le.classes_))))
# Nếu target là chữ (Yes/No): y = LabelEncoder().fit_transform(y)  hoặc y.map({"Yes":1,"No":0})

# 2b. One-Hot Encoding (biến định danh, không thứ bậc) -> dùng cho model
X_enc = pd.get_dummies(X, columns=cats, drop_first=True, dtype=int)
print("Số cột trước one-hot:", X.shape[1], "-> sau:", X_enc.shape[1])
print(X_enc.head())

# %% 3. Chia train / test
title("3. CHIA TRAIN / TEST")
X_train, X_test, y_train, y_test = train_test_split(
    X_enc, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE,
    stratify=y if y.nunique() <= 20 else None)       # stratify: giữ tỉ lệ lớp
print("Train:", X_train.shape, "| Test:", X_test.shape)
print("Tỉ lệ lớp train:", y_train.value_counts(normalize=True).round(3).to_dict())
print("Tỉ lệ lớp test :", y_test.value_counts(normalize=True).round(3).to_dict())

# %% 4. Chuẩn hóa (chỉ các cột số gốc)
title("4. CHUẨN HÓA")
scaler = StandardScaler()                       # z = (x - mean) / std  -> mean 0, std 1
X_train_s, X_test_s = X_train.copy(), X_test.copy()
X_train_s[nums] = scaler.fit_transform(X_train[nums])    # fit trên train
X_test_s[nums] = scaler.transform(X_test[nums])          # chỉ transform test
print("Sau StandardScaler (train) - mean ~0, std ~1:")
print(X_train_s[nums].describe().loc[["mean", "std"]].round(3))

mm = MinMaxScaler()                             # x' = (x - min) / (max - min) -> [0, 1]
X_train_mm = mm.fit_transform(X_train[nums])
print("\nMinMaxScaler: min =", X_train_mm.min(axis=0).round(2), "max =", X_train_mm.max(axis=0).round(2))

# %% 5. Cách gọn: Pipeline + ColumnTransformer
title("5. PIPELINE (cách gọn, dùng trong 09/10)")
X2, y2, nums2, cats2 = prepare_xy(df, target, extra_drop=config.CLASS_DROP)
Xtr, Xte, ytr, yte = train_test_split(X2, y2, test_size=config.TEST_SIZE,
                                      random_state=config.RANDOM_STATE, stratify=y2)
pre = build_preprocessor(nums2, cats2)
Xtr_t = pre.fit_transform(Xtr)
Xte_t = pre.transform(Xte)
print("Sau pipeline: train", Xtr_t.shape, "| test", Xte_t.shape)
print("Tên đặc trưng:", feature_names(pre))
