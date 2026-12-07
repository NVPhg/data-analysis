"""
Chạy lần lượt tất cả các file db_1, db_2, db_3 (SQL), 01 -> 10, iris_eda.py, eda_template.py (không mở cửa sổ biểu đồ, chỉ lưu ảnh vào outputs/).
Dùng để KIỂM TRA nhanh toàn bộ code với 1 bộ dữ liệu mới.
Chạy:  python run_all.py
"""
import os
import subprocess
import sys

here = os.path.dirname(os.path.abspath(__file__))
files = (sorted(f for f in os.listdir(here) if f.startswith("db_") and f.endswith(".py"))
         + sorted(f for f in os.listdir(here) if f[:2].isdigit() and f.endswith(".py")
                  and not f.startswith("00"))
         + sorted(f for f in os.listdir(here) if f.startswith(("iris_", "eda_")) and f.endswith(".py")))
env = dict(os.environ, NO_SHOW="1", PYTHONIOENCODING="utf-8")
failed = []
for f in files:
    print(f"\n{'#' * 70}\n# {f}\n{'#' * 70}")
    r = subprocess.run([sys.executable, f], cwd=here, env=env)
    if r.returncode != 0:
        failed.append(f)
print("\n\nKẾT QUẢ:", "TẤT CẢ OK" if not failed else f"LỖI ở: {failed}")
