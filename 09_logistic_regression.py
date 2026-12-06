"""
09 - MÔ HÌNH PHÂN LỚP: LOGISTIC REGRESSION
 1. Tiền xử lý (Pipeline: missing + chuẩn hóa + one-hot) & chia train/test
 2. Huấn luyện LogisticRegression
 3. Đánh giá: accuracy, precision, recall, F1, confusion matrix, classification report, ROC-AUC
 4. Hệ số (coefficients) -> biến nào ảnh hưởng nhiều nhất
 5. Dự đoán cho 1 mẫu mới
Chạy:  python 09_logistic_regression.py

Giải thích chỉ số:
 * Accuracy  = dự đoán đúng / tổng.
 * Precision = trong các mẫu dự đoán là 1, bao nhiêu % đúng là 1 (ít báo nhầm).
 * Recall    = trong các mẫu thật sự là 1, bắt được bao nhiêu % (ít bỏ sót).
 * F1        = trung bình điều hòa precision & recall (tốt khi dữ liệu lệch lớp).
 * Confusion matrix: hàng = thực tế, cột = dự đoán. Đường chéo = đoán đúng.
 * ROC-AUC: 0.5 = đoán bừa, 1.0 = hoàn hảo; > 0.8 là tốt.
 * Hệ số > 0: biến tăng -> xác suất thuộc lớp 1 tăng; < 0: giảm.
   (Vì đã chuẩn hóa nên |hệ số| so sánh được mức độ ảnh hưởng.)
"""
# %% setup
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             confusion_matrix, classification_report, roc_auc_score, roc_curve)
import config
from utils import load_data, pick_class_target, show_or_save, title
from preprocess import prepare_xy, build_preprocessor, feature_names

df = load_data()
target = pick_class_target(df)

# Nếu target là số liên tục (nhiều giá trị) -> chuyển thành nhị phân theo median
if pd.api.types.is_numeric_dtype(df[target]) and df[target].nunique() > 10:
    thr = df[target].median()
    print(f"(!) '{target}' là số liên tục -> tạo nhãn nhị phân: {target} >= {thr}")
    df[target + "_bin"] = (df[target] >= thr).astype(int)
    target = target + "_bin"

# %% 1. Tiền xử lý & chia train/test
title("1. TIỀN XỬ LÝ & CHIA TRAIN/TEST")
X, y, nums, cats = prepare_xy(df, target, extra_drop=config.CLASS_DROP)
print("Target:", target, "| Phân bố:", y.value_counts().to_dict())
print("Cột số:", nums, "\nCột phân loại:", cats)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE, stratify=y)
print("Train:", X_train.shape, "| Test:", X_test.shape)

# %% 2. Huấn luyện
title("2. HUẤN LUYỆN LOGISTIC REGRESSION")
model = Pipeline([
    ("pre", build_preprocessor(nums, cats)),
    ("clf", LogisticRegression(max_iter=1000)),   # class_weight="balanced" nếu lệch lớp
])
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
print("Đã huấn luyện xong.")

# %% 3. Đánh giá
title("3. ĐÁNH GIÁ MÔ HÌNH")
binary = y.nunique() == 2
avg = "binary" if binary else "weighted"
pos = model.classes_[1] if binary else None
kw = {"average": avg, "zero_division": 0}
if binary:
    kw["pos_label"] = pos
acc = accuracy_score(y_test, y_pred)
prec = precision_score(y_test, y_pred, **kw)
rec = recall_score(y_test, y_pred, **kw)
f1 = f1_score(y_test, y_pred, **kw)
print(f"Accuracy : {acc:.4f}")
print(f"Precision: {prec:.4f}")
print(f"Recall   : {rec:.4f}")
print(f"F1-score : {f1:.4f}")
acc_train = model.score(X_train, y_train)
print(f"Accuracy trên train: {acc_train:.4f} -> "
      + ("train >> test: có dấu hiệu OVERFITTING" if acc_train - acc > 0.1
         else "train ≈ test: mô hình tổng quát hóa tốt, không overfitting"))
print("\nClassification report:\n", classification_report(y_test, y_pred, zero_division=0))

cv = cross_val_score(model, X, y, cv=5, scoring="accuracy")
print(f"Cross-validation 5-fold accuracy: {cv.mean():.4f} ± {cv.std():.4f}")

baseline = y_test.value_counts(normalize=True).max()
print(f"Baseline (luôn đoán lớp nhiều nhất): {baseline:.4f} -> model "
      f"{'TỐT HƠN' if acc > baseline else 'KHÔNG tốt hơn'} baseline.")

# Confusion matrix
cm = confusion_matrix(y_test, y_pred, labels=model.classes_)
print("\nConfusion matrix:\n", cm)
fig, ax = plt.subplots(figsize=(6, 5))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
            xticklabels=model.classes_, yticklabels=model.classes_)
ax.set_xlabel("Dự đoán")
ax.set_ylabel("Thực tế")
ax.set_title(f"Confusion Matrix - Logistic Regression (acc = {acc:.2f})")
show_or_save(fig, "09_confusion_matrix")
if binary:
    tn, fp, fn, tp = cm.ravel()
    print(f"GIẢI THÍCH: TP={tp} (đoán đúng lớp {pos}), TN={tn} (đoán đúng lớp còn lại), "
          f"FP={fp} (báo nhầm thành {pos}), FN={fn} (bỏ sót lớp {pos}).")

# ROC curve
if binary:
    proba = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score((y_test == pos).astype(int), proba)
    fpr, tpr, _ = roc_curve((y_test == pos).astype(int), proba)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(fpr, tpr, label=f"AUC = {auc:.3f}")
    ax.plot([0, 1], [0, 1], "k--", label="Đoán ngẫu nhiên")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate (Recall)")
    ax.set_title("ROC Curve")
    ax.legend()
    show_or_save(fig, "09_roc_curve")
    print(f"ROC-AUC = {auc:.4f}")

# %% 4. Hệ số mô hình
title("4. HỆ SỐ (COEFFICIENTS)")
names = feature_names(model.named_steps["pre"])
clf = model.named_steps["clf"]
if names is not None and clf.coef_.shape[0] == 1:
    coef = pd.DataFrame({"feature": names, "coef": clf.coef_[0]})
    coef["odds_ratio"] = np.exp(coef["coef"])
    coef = coef.reindex(coef["coef"].abs().sort_values(ascending=False).index)
    print(coef.round(4).to_string(index=False))
    print("Intercept:", clf.intercept_)
    top = coef.head(10).sort_values("coef")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(top["feature"], top["coef"],
            color=["tab:red" if v < 0 else "tab:green" for v in top["coef"]])
    ax.set_title("Top hệ số Logistic Regression (đã chuẩn hóa)")
    show_or_save(fig, "09_coefficients")
    t = coef.iloc[0]
    print(f"GIẢI THÍCH: '{t.feature}' ảnh hưởng mạnh nhất; tăng 1 độ lệch chuẩn thì odds "
          f"thuộc lớp {pos} nhân với {t.odds_ratio:.2f}.")

# %% 5. Dự đoán mẫu mới
title("5. DỰ ĐOÁN MẪU MỚI")
new = X_test.iloc[[0]].copy()          # lấy 1 dòng làm mẫu; có thể tự tạo DataFrame cùng cột
# new = pd.DataFrame([{"gender": "Nam", "age": 20, "study_hours": 18, ...}])
print(new)
print("Dự đoán:", model.predict(new)[0], "| Xác suất các lớp:",
      dict(zip(model.classes_, model.predict_proba(new)[0].round(3))))
