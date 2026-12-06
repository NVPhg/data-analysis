"""
00 - KIỂM TRA MÁY (chạy trong 10 phút đầu giờ)
Chạy:  python 00_check_env.py
Nếu thiếu thư viện:  pip install pandas numpy scikit-learn seaborn matplotlib openpyxl
"""
import sys
import importlib

print("Python:", sys.version)
libs = ["numpy", "pandas", "matplotlib", "seaborn", "sklearn", "scipy", "openpyxl"]
missing = []
for name in libs:
    try:
        m = importlib.import_module(name)
        print(f"  [OK] {name:12s} {getattr(m, '__version__', '')}")
    except ImportError:
        print(f"  [THIẾU] {name}")
        missing.append(name)

# Thử nhanh từng chức năng
try:
    import numpy as np
    import pandas as pd
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns
    from sklearn.linear_model import LogisticRegression, LinearRegression

    df = pd.DataFrame({"x": np.arange(20), "y": np.arange(20) * 2 + 1, "c": [0, 1] * 10})
    sns.heatmap(df.corr())
    plt.close("all")
    LogisticRegression().fit(df[["x"]], df["c"])
    LinearRegression().fit(df[["x"]], df["y"])
    print("\n=> Test pandas + seaborn + sklearn: OK")
except Exception as e:
    print("\n=> LỖI khi test:", e)

if missing:
    print("\nCài thêm:  pip install " + " ".join(
        "scikit-learn" if m == "sklearn" else m for m in missing))
