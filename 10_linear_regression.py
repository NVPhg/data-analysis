"""
10 - DỰ BÁO HỒI QUY: LINEAR REGRESSION
 1. Hồi quy tuyến tính ĐƠN (1 biến) - dễ giải thích phương trình y = a*x + b
 2. Hồi quy tuyến tính BỘI (nhiều biến) với Pipeline tiền xử lý
 3. Đánh giá: MAE, MSE, RMSE, R²
 4. Biểu đồ Thực tế vs Dự đoán, phần dư (residuals)
 5. Dự báo cho mẫu mới
Chạy:  python 10_linear_regression.py

Giải thích chỉ số:
 * MAE  = trung bình |thực tế - dự đoán|  (cùng đơn vị với y, dễ hiểu).
 * MSE  = trung bình bình phương sai số (phạt nặng lỗi lớn).
 * RMSE = căn MSE (cùng đơn vị với y).
 * R²   = % biến động của y được mô hình giải thích (1 = hoàn hảo, 0 = không hơn đoán trung bình).
 * Hệ số b_i: giữ các biến khác cố định, x_i tăng 1 đơn vị -> y thay đổi b_i đơn vị.
"""
# %% setup
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import config
from utils import load_data, pick_reg_target, num_cols, show_or_save, title
from preprocess import prepare_xy, build_preprocessor, feature_names


def evaluate(y_true, y_pred, name=""):
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_true, y_pred)
    print(f"{name:12s} MAE={mae:.4f} | MSE={mse:.4f} | RMSE={rmse:.4f} | R²={r2:.4f}")
    return {"MAE": mae, "MSE": mse, "RMSE": rmse, "R2": r2}


df = load_data()
target = pick_reg_target(df)
X, y, nums, cats = prepare_xy(df, target, extra_drop=config.REG_DROP)
print("Target:", target, "| Số đặc trưng:", X.shape[1])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE)
print("Train:", X_train.shape, "| Test:", X_test.shape)

# %% 1. Hồi quy tuyến tính ĐƠN
title("1. HỒI QUY TUYẾN TÍNH ĐƠN")
best_x = X[nums].corrwith(y).abs().idxmax()   # biến tương quan mạnh nhất
xtr = X_train[[best_x]].fillna(X_train[best_x].median())
xte = X_test[[best_x]].fillna(X_train[best_x].median())
lr1 = LinearRegression().fit(xtr, y_train)
a, b = lr1.coef_[0], lr1.intercept_
print(f"Biến x = '{best_x}'.  Phương trình: {target} = {a:.4f} * {best_x} + {b:.4f}")
print(f"=> {best_x} tăng 1 đơn vị thì {target} {'tăng' if a > 0 else 'giảm'} {abs(a):.4f}.")
evaluate(y_test, lr1.predict(xte), "Đơn (test)")

fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(xte, y_test, alpha=0.6, label="Thực tế (test)")
xs = np.linspace(xte.min().iloc[0], xte.max().iloc[0], 100).reshape(-1, 1)
ax.plot(xs, lr1.predict(pd.DataFrame(xs, columns=[best_x])), color="red", lw=2,
        label=f"y = {a:.2f}x + {b:.2f}")
ax.set_xlabel(best_x)
ax.set_ylabel(target)
ax.set_title("Hồi quy tuyến tính đơn")
ax.legend()
show_or_save(fig, "10_simple_regression")

# %% 2. Hồi quy tuyến tính BỘI
title("2. HỒI QUY TUYẾN TÍNH BỘI")
model = Pipeline([
    ("pre", build_preprocessor(nums, cats)),
    ("reg", LinearRegression()),
])
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

# %% 3. Đánh giá
title("3. ĐÁNH GIÁ")
m_train = evaluate(y_train, model.predict(X_train), "Bội (train)")
m_test = evaluate(y_test, y_pred, "Bội (test)")
cv = cross_val_score(model, X, y, cv=5, scoring="r2")
print(f"Cross-validation 5-fold R²: {cv.mean():.4f} ± {cv.std():.4f}")
print(f"Baseline (luôn đoán mean): MAE = {mean_absolute_error(y_test, np.full(len(y_test), y_train.mean())):.4f}")
r2 = m_test["R2"]
level = "rất tốt" if r2 >= 0.8 else "khá" if r2 >= 0.6 else "trung bình" if r2 >= 0.4 else "yếu"
print(f"GIẢI THÍCH: Mô hình giải thích được {r2:.1%} biến động của '{target}' ({level}). "
      f"Sai số dự báo trung bình khoảng ±{m_test['MAE']:.3f} đơn vị (MAE). "
      + ("R² train và test gần nhau -> không overfitting."
         if abs(m_train["R2"] - r2) < 0.1 else "R² train cao hơn test nhiều -> có dấu hiệu overfitting."))

# %% 4. Hệ số
title("4. HỆ SỐ HỒI QUY")
names = feature_names(model.named_steps["pre"])
reg = model.named_steps["reg"]
if names is not None:
    coef = pd.DataFrame({"feature": names, "coef": reg.coef_})
    coef = coef.reindex(coef["coef"].abs().sort_values(ascending=False).index)
    print(coef.round(4).to_string(index=False))
    print("Intercept:", round(reg.intercept_, 4))
    print("(Biến số đã chuẩn hóa: hệ số = thay đổi của y khi biến tăng 1 độ lệch chuẩn.)")

# %% 5. Biểu đồ đánh giá
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].scatter(y_test, y_pred, alpha=0.6)
lims = [min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())]
axes[0].plot(lims, lims, "r--", label="Dự đoán hoàn hảo (y = x)")
axes[0].set_xlabel("Thực tế")
axes[0].set_ylabel("Dự đoán")
axes[0].set_title(f"Thực tế vs Dự đoán (R² = {r2:.3f})")
axes[0].legend()
resid = y_test - y_pred
sns.histplot(resid, kde=True, ax=axes[1])
axes[1].axvline(0, color="red", ls="--")
axes[1].set_title("Phân phối phần dư (residuals)")
show_or_save(fig, "10_actual_vs_pred_residuals")
print("GIẢI THÍCH biểu đồ: điểm càng sát đường đỏ y=x thì dự đoán càng chính xác. "
      f"Phần dư có mean = {resid.mean():.3f} (gần 0 là tốt) và phân phối "
      "gần chuẩn quanh 0 cho thấy mô hình tuyến tính phù hợp.")

# %% 6. Dự báo mẫu mới
title("6. DỰ BÁO MẪU MỚI")
new = X_test.iloc[[0]].copy()
# new = pd.DataFrame([{"gender": "Nam", "age": 20, "study_hours": 18, ...}])
print(new)
print(f"Dự báo {target} = {model.predict(new)[0]:.4f} | Thực tế = {y_test.iloc[0]}")
