"""
Hàm tiền xử lý dùng chung cho 09 (Logistic) và 10 (Linear).
 - prepare_xy        : tách X, y; bỏ cột ID/cột rò rỉ; bỏ dòng thiếu target
 - build_preprocessor: Pipeline điền missing + chuẩn hóa (số) + One-hot (phân loại)
"""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

import config
from utils import num_cols, cat_cols, id_like_cols


def make_onehot():
    """OneHotEncoder tương thích nhiều phiên bản sklearn (sparse vs sparse_output)."""
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:                       # sklearn < 1.2
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def prepare_xy(df, target, extra_drop=(), max_cat_unique=30):
    """Trả về X, y, danh sách cột số, danh sách cột phân loại."""
    df = df.dropna(subset=[target]).copy()
    # cột chữ nhưng thực chất là số (vd "1,234" / " ") -> chuyển sang số
    for c in cat_cols(df, exclude=[target]):
        as_num = pd.to_numeric(df[c].astype(str).str.replace(",", "", regex=False).str.strip(),
                               errors="coerce")
        if as_num.notna().sum() > 0 and as_num.notna().mean() > 0.9:
            df[c] = as_num
    drop = set(config.DROP_COLS) | set(extra_drop) | {target}
    drop |= {c for c in id_like_cols(df) if c != target}          # cột ID tự động
    X = df.drop(columns=[c for c in drop if c in df.columns])
    # bỏ cột ngày tháng & cột chữ có quá nhiều giá trị (text tự do)
    X = X[[c for c in X.columns
           if not pd.api.types.is_datetime64_any_dtype(X[c])
           and not (c in cat_cols(X) and X[c].nunique() > max_cat_unique)]]
    y = df[target]
    nums = num_cols(X)
    cats = cat_cols(X)
    for c in cats:                                      # ép về str để OneHot không lỗi
        X[c] = X[c].astype(str).where(X[c].notna(), None)
    return X, y, nums, cats


def build_preprocessor(nums, cats, scale=True):
    """Số: điền median + StandardScaler.  Phân loại: điền mode + OneHot."""
    num_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale:
        num_steps.append(("scaler", StandardScaler()))
    return ColumnTransformer([
        ("num", Pipeline(num_steps), nums),
        ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                          ("onehot", make_onehot())]), cats),
    ])


def feature_names(preprocessor):
    try:
        return [n.split("__", 1)[-1] for n in preprocessor.get_feature_names_out()]
    except Exception:
        return None
