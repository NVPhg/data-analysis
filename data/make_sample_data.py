"""
Tạo bộ dữ liệu MẪU data/students.csv để luyện tập (300 dòng).
Chạy:  python data/make_sample_data.py

Cột:
    student_id, first_name, last_name, gender, age, city, major,
    enroll_date, study_hours, attendance_rate, sleep_hours,
    math_score, english_score, family_income, final_score, passed
Có cố tình chèn vài giá trị thiếu (NaN) để luyện xử lý missing.
"""
import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 300

first = ["An", "Binh", "Chi", "Dung", "Giang", "Ha", "Hung", "Khanh", "Lan", "Minh",
         "Nam", "Ngoc", "Phuong", "Quan", "Son", "Thao", "Trang", "Tuan", "Viet", "Yen"]
last = ["Nguyen", "Tran", "Le", "Pham", "Hoang", "Vu", "Dang", "Bui", "Do", "Ngo"]

df = pd.DataFrame({
    "student_id": [f"SV{i:04d}" for i in range(1, n + 1)],
    "first_name": rng.choice(first, n),
    "last_name": rng.choice(last, n),
    "gender": rng.choice(["Nam", "Nu"], n),
    "age": rng.integers(18, 26, n),
    "city": rng.choice(["Ha Noi", "HCM", "Da Nang", "Hai Phong", "Can Tho"], n,
                       p=[0.35, 0.3, 0.15, 0.1, 0.1]),
    "major": rng.choice(["CNTT", "Kinh te", "Ngon ngu", "Co khi"], n),
    "enroll_date": pd.to_datetime("2020-09-01")
                   + pd.to_timedelta(rng.integers(0, 4 * 365, n), unit="D"),
    "study_hours": np.round(rng.normal(15, 5, n).clip(0, 40), 1),
    "attendance_rate": np.round(rng.normal(80, 12, n).clip(30, 100), 1),
    "sleep_hours": np.round(rng.normal(7, 1.2, n).clip(3, 10), 1),
    "family_income": np.round(rng.lognormal(2.5, 0.5, n), 2),   # triệu VND / tháng
})

df["math_score"] = np.round((2 + 0.18 * df["study_hours"] + 0.03 * df["attendance_rate"]
                             + rng.normal(0, 1.2, n)).clip(0, 10), 1)
df["english_score"] = np.round((3 + 0.10 * df["study_hours"] + 0.02 * df["attendance_rate"]
                                + rng.normal(0, 1.5, n)).clip(0, 10), 1)
df["final_score"] = np.round((0.4 * df["math_score"] + 0.3 * df["english_score"]
                              + 0.04 * df["attendance_rate"] - 2.3
                              + 0.15 * (df["sleep_hours"] - 7)
                              + rng.normal(0, 0.6, n)).clip(0, 10), 2)
df["passed"] = (df["final_score"] >= 5).astype(int)

# Chèn giá trị thiếu
for col, k in [("study_hours", 8), ("city", 6), ("english_score", 5), ("family_income", 7)]:
    idx = rng.choice(n, k, replace=False)
    df.loc[idx, col] = np.nan

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.csv")
df.to_csv(out, index=False)
print("Đã tạo:", out, df.shape)
