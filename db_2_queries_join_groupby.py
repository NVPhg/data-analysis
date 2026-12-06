"""
DB 2 - TRUY VẤN BẰNG PANDAS: TRUY VẤN ĐƠN, JOIN (merge), GROUP BY
 A. Truy vấn đơn : chọn cột, đổi tên, lọc, sắp xếp, distinct, top N, LIKE, NULL, CASE WHEN
 B. JOIN         : inner / left / right / outer, 3-4 bảng, anti-join, khác tên cột, concat
 C. GROUP BY     : count/sum/mean/min/max, nhiều hàm, HAVING, nhiều cột, pivot_table, crosstab
 D. "Truy vấn lồng": so với trung bình, max mỗi nhóm, NOT IN, top 1 mỗi nhóm
 E. Áp dụng JOIN + GROUP BY lên file dữ liệu của đề (config.DATA_PATH)
Chạy:  python db_2_queries_join_groupby.py
(Mỗi lệnh có comment "SQL:" tương đương để dễ hiểu, không cần chạy SQL.)
"""
# %% setup
import numpy as np
import pandas as pd
from utils import load_data, pick_category_col, pick_numeric_col, title

khoa = pd.DataFrame({
    "MaKhoa": ["CNTT", "KT", "NN", "CK", "SP"],
    "TenKhoa": ["Cong nghe thong tin", "Kinh te", "Ngoai ngu", "Co khi", "Su pham"],
})
monhoc = pd.DataFrame({
    "MaMH": ["CSDL", "PTDL", "TOAN", "ANH", "KTVM", "TRIET"],
    "TenMH": ["Co so du lieu", "Phan tich du lieu", "Toan cao cap", "Tieng Anh",
              "Kinh te vi mo", "Triet hoc"],
    "SoTinChi": [3, 3, 4, 2, 3, 2],
})
sinhvien = pd.DataFrame({
    "MaSV": ["SV01", "SV02", "SV03", "SV04", "SV05", "SV06", "SV07", "SV08"],
    "HoTen": ["Nguyen Van An", "Tran Thi Binh", "Le Van Cuong", "Pham Thi Dung",
              "Hoang Van Em", "Vu Thi Giang", "Dang Van Hung", "Bui Thi Lan"],
    "GioiTinh": ["Nam", "Nu", "Nam", "Nu", "Nam", "Nu", "Nam", "Nu"],
    "NgaySinh": pd.to_datetime(["2003-05-12", "2004-01-20", "2003-11-02", "2004-07-15",
                                "2002-03-30", "2003-09-09", "2004-12-25", "2003-06-18"]),
    "DiemTB": [7.8, 8.5, 6.2, 9.1, 5.4, 7.0, 4.8, np.nan],
    "MaKhoa": ["CNTT", "CNTT", "KT", "KT", "NN", "CNTT", "CK", None],
})
ketqua = pd.DataFrame(
    [["SV01", "CSDL", 8.0], ["SV01", "PTDL", 7.5], ["SV01", "TOAN", 6.0],
     ["SV02", "CSDL", 9.0], ["SV02", "PTDL", 8.5], ["SV02", "ANH", 7.0],
     ["SV03", "KTVM", 6.5], ["SV03", "TOAN", 3.5], ["SV04", "KTVM", 9.5],
     ["SV04", "ANH", 8.0], ["SV05", "ANH", 5.0], ["SV05", "CSDL", 4.0],
     ["SV06", "CSDL", 7.0], ["SV06", "PTDL", 6.5], ["SV07", "TOAN", 4.5]],
    columns=["MaSV", "MaMH", "Diem"])

# %% A. TRUY VẤN ĐƠN
title("A. TRUY VẤN ĐƠN")
print(sinhvien)                                                     # SQL: SELECT * FROM SINHVIEN

print(sinhvien[["MaSV", "HoTen", "DiemTB"]])                       # SELECT MaSV, HoTen, DiemTB
print(sinhvien[["MaSV", "HoTen"]].rename(columns={"HoTen": "HoVaTen"}))   # AS (alias)

q = sinhvien[sinhvien["DiemTB"] >= 7].sort_values("DiemTB", ascending=False)
print("\nDiemTB >= 7, giảm dần:\n", q[["MaSV", "HoTen", "DiemTB"]])   # WHERE ... ORDER BY ... DESC

print(sinhvien[sinhvien["DiemTB"].between(5, 8)])                  # BETWEEN 5 AND 8
print(sinhvien[sinhvien["MaKhoa"].isin(["CNTT", "KT"])])           # IN ('CNTT','KT')
print(sinhvien[~sinhvien["MaKhoa"].isin(["CNTT", "KT"])])          # NOT IN
print(sinhvien[sinhvien["HoTen"].str.startswith("Nguyen")])        # LIKE 'Nguyen%'
print(sinhvien[sinhvien["HoTen"].str.contains("Thi", case=False)])  # LIKE '%Thi%'
print(sinhvien[sinhvien["MaKhoa"].isnull()])                       # IS NULL
print(sinhvien[(sinhvien["GioiTinh"] == "Nu") &                     # AND / OR (nhớ ngoặc)
               ((sinhvien["DiemTB"] > 8) | (sinhvien["MaKhoa"] == "CNTT"))])
print(sinhvien.query("DiemTB > 7 and GioiTinh == 'Nam'"))          # viết kiểu câu điều kiện

print("DISTINCT MaKhoa:", sinhvien["MaKhoa"].dropna().unique())    # SELECT DISTINCT
print("COUNT DISTINCT:", sinhvien["MaKhoa"].nunique())
print(sinhvien.drop_duplicates(subset=["MaKhoa", "GioiTinh"])[["MaKhoa", "GioiTinh"]])

print("\nTop 3 điểm cao nhất:\n", sinhvien.nlargest(3, "DiemTB")[["HoTen", "DiemTB"]])  # TOP 3 / LIMIT 3
print(sinhvien.sort_values("DiemTB", ascending=False).head(3))      # cách khác

# Cột tính toán + CASE WHEN
sv = sinhvien.copy()
sv["Tuoi"] = 2025 - sv["NgaySinh"].dt.year                           # YEAR(NgaySinh)
sv["XepLoai"] = np.select(
    [sv["DiemTB"] >= 8, sv["DiemTB"] >= 6.5, sv["DiemTB"] >= 5, sv["DiemTB"].isnull()],
    ["Gioi", "Kha", "Trung binh", "Chua co"], default="Yeu")
print(sv[["HoTen", "Tuoi", "DiemTB", "XepLoai"]])
print("Tổng số SV:", len(sinhvien), "| Điểm TB chung:", round(sinhvien["DiemTB"].mean(), 2))  # COUNT(*), AVG

# %% B. JOIN (pd.merge)
title("B. JOIN")
# INNER JOIN: chỉ giữ dòng khớp ở CẢ 2 bảng (SV08 không có khoa, khoa SP không có SV -> bị loại)
inner = pd.merge(sinhvien, khoa, on="MaKhoa", how="inner")
print("INNER JOIN SINHVIEN-KHOA:\n", inner[["MaSV", "HoTen", "TenKhoa"]])

# LEFT JOIN: giữ TẤT CẢ dòng bảng trái; không khớp thì cột bảng phải = NaN
left = sinhvien.merge(khoa, on="MaKhoa", how="left")
print("\nLEFT JOIN (SV08 có TenKhoa = NaN):\n", left[["MaSV", "HoTen", "TenKhoa"]])

# RIGHT JOIN: giữ tất cả dòng bảng phải (khoa SP vẫn hiện)
right = sinhvien.merge(khoa, on="MaKhoa", how="right")
print("\nRIGHT JOIN:\n", right[["MaKhoa", "TenKhoa", "HoTen"]])

# FULL OUTER JOIN + indicator để biết dòng đến từ đâu
outer = sinhvien.merge(khoa, on="MaKhoa", how="outer", indicator=True)
print("\nOUTER JOIN:\n", outer[["MaSV", "MaKhoa", "TenKhoa", "_merge"]])

# JOIN 3 bảng: bảng điểm chi tiết
bangdiem = (ketqua
            .merge(sinhvien[["MaSV", "HoTen", "MaKhoa"]], on="MaSV")
            .merge(monhoc, on="MaMH"))
print("\nJOIN 3 bảng KETQUA-SINHVIEN-MONHOC:\n",
      bangdiem[["HoTen", "TenMH", "SoTinChi", "Diem"]].sort_values(["HoTen", "TenMH"]))

# JOIN 4 bảng + WHERE: điểm CSDL của SV khoa CNTT
full = bangdiem.merge(khoa, on="MaKhoa")
print("\nĐiểm CSDL của SV khoa CNTT:\n",
      full[(full["MaKhoa"] == "CNTT") & (full["MaMH"] == "CSDL")][["HoTen", "TenKhoa", "TenMH", "Diem"]])

# ANTI JOIN: SV chưa có kết quả thi nào  (LEFT JOIN ... WHERE b.key IS NULL)
a = sinhvien.merge(ketqua[["MaSV"]].drop_duplicates(), on="MaSV", how="left", indicator=True)
print("\nSV chưa thi môn nào:\n", a[a["_merge"] == "left_only"][["MaSV", "HoTen"]])
# Cách ngắn: sinhvien[~sinhvien["MaSV"].isin(ketqua["MaSV"])]
print("Môn chưa ai thi:\n", monhoc[~monhoc["MaMH"].isin(ketqua["MaMH"])])

# Tên cột khóa KHÁC nhau giữa 2 bảng: left_on / right_on
k2 = khoa.rename(columns={"MaKhoa": "Ma"})
print("\nleft_on/right_on:\n", sinhvien.merge(k2, left_on="MaKhoa", right_on="Ma").head(3))

# Trùng tên cột ngoài khóa -> suffixes
# df1.merge(df2, on="id", suffixes=("_trai", "_phai"))
# JOIN theo index: df1.join(df2.set_index("MaKhoa"), on="MaKhoa")
# CROSS JOIN (mọi tổ hợp): khoa.merge(monhoc, how="cross")
# UNION ALL (nối dọc 2 bảng cùng cột): pd.concat([df1, df2], ignore_index=True)
# UNION (bỏ trùng): pd.concat([df1, df2]).drop_duplicates()

# %% C. GROUP BY
title("C. GROUP BY")
# Đếm số SV mỗi khoa (LEFT JOIN từ KHOA để khoa 0 SV vẫn hiện)
so_sv = (khoa.merge(sinhvien, on="MaKhoa", how="left")
             .groupby(["MaKhoa", "TenKhoa"])["MaSV"].count()            # count bỏ qua NaN
             .reset_index(name="SoSinhVien")
             .sort_values("SoSinhVien", ascending=False))
print("Số SV mỗi khoa:\n", so_sv)

print("\nvalue_counts (đếm nhanh):\n", sinhvien["MaKhoa"].value_counts(dropna=False))

# Nhiều hàm thống kê theo môn
tk_mon = (bangdiem.groupby(["MaMH", "TenMH"])["Diem"]
          .agg(["count", "mean", "max", "min"])
          .round(2).sort_values("mean", ascending=False))
print("\nThống kê điểm theo môn:\n", tk_mon)

# Named aggregation: tự đặt tên cột kết quả
tk_sv = bangdiem.groupby("HoTen").agg(
    SoMon=("MaMH", "count"),
    DiemTB=("Diem", "mean"),
    DiemMax=("Diem", "max"),
    TongTinChi=("SoTinChi", "sum"),
).round(2)
print("\nThống kê theo SV:\n", tk_sv)

# HAVING: lọc SAU khi group by (khoa có >= 2 SV)
g = sinhvien.groupby("MaKhoa").agg(SoSV=("MaSV", "count"), TB=("DiemTB", "mean")).round(2)
print("\nHAVING COUNT >= 2:\n", g[g["SoSV"] >= 2])
# Cách khác: sinhvien.groupby("MaKhoa").filter(lambda x: len(x) >= 2)   -> trả về các dòng gốc

# Điểm TB có trọng số tín chỉ của mỗi SV
bangdiem["Diem_x_TC"] = bangdiem["Diem"] * bangdiem["SoTinChi"]
w = bangdiem.groupby("HoTen")[["Diem_x_TC", "SoTinChi"]].sum()
w["DiemTB_TinChi"] = (w["Diem_x_TC"] / w["SoTinChi"]).round(2)
print("\nĐiểm TB theo tín chỉ:\n", w.sort_values("DiemTB_TinChi", ascending=False))

# Group by NHIỀU cột + unstack thành bảng 2 chiều
g2 = sinhvien.groupby(["MaKhoa", "GioiTinh"]).size()
print("\nGroup by MaKhoa, GioiTinh:\n", g2)
print(g2.unstack(fill_value=0))

# pivot_table & crosstab
print("\npivot_table (DiemTB TB theo khoa x giới tính):\n",
      pd.pivot_table(sinhvien, values="DiemTB", index="MaKhoa", columns="GioiTinh",
                     aggfunc="mean", margins=True).round(2))
print("\ncrosstab (đếm):\n", pd.crosstab(sinhvien["MaKhoa"], sinhvien["GioiTinh"], margins=True))

# Đếm có điều kiện: số đạt (>=5) / trượt mỗi môn
dat = bangdiem.assign(Dat=bangdiem["Diem"] >= 5).groupby("MaMH")["Dat"].agg(
    SoDat="sum", SoTruot=lambda s: (~s).sum())
print("\nĐạt / trượt mỗi môn:\n", dat)

# transform: thêm cột TB của nhóm vào từng dòng; rank trong nhóm
bangdiem["TB_Mon"] = bangdiem.groupby("MaMH")["Diem"].transform("mean").round(2)
bangdiem["Hang_trong_mon"] = bangdiem.groupby("MaMH")["Diem"].rank(ascending=False, method="min")
print(bangdiem[["HoTen", "MaMH", "Diem", "TB_Mon", "Hang_trong_mon"]].sort_values(["MaMH", "Hang_trong_mon"]))

# %% D. TRUY VẤN LỒNG (subquery)
title("D. TRUY VẤN LỒNG")
tb = sinhvien["DiemTB"].mean()
print(f"SV có DiemTB > TB chung ({tb:.2f}):\n", sinhvien[sinhvien["DiemTB"] > tb][["HoTen", "DiemTB"]])

csdl = bangdiem[bangdiem["MaMH"] == "CSDL"]
print("\nSV điểm CSDL cao nhất:\n", csdl[csdl["Diem"] == csdl["Diem"].max()][["HoTen", "Diem"]])

da_hoc_csdl = ketqua.loc[ketqua["MaMH"] == "CSDL", "MaSV"]
print("\nSV chưa học CSDL (NOT IN):\n", sinhvien[~sinhvien["MaSV"].isin(da_hoc_csdl)][["MaSV", "HoTen"]])

# Top 1 mỗi nhóm: SV điểm cao nhất mỗi môn
top1 = bangdiem.loc[bangdiem.groupby("MaMH")["Diem"].idxmax(), ["MaMH", "HoTen", "Diem"]]
print("\nĐiểm cao nhất mỗi môn:\n", top1)
# Top 2 mỗi nhóm: bangdiem.sort_values("Diem", ascending=False).groupby("MaMH").head(2)

tb_khoa = sinhvien.groupby("MaKhoa")["DiemTB"].mean()
print(f"\nKhoa có điểm TB cao nhất: {tb_khoa.idxmax()} ({tb_khoa.max():.2f})")

# %% E. ÁP DỤNG LÊN DỮ LIỆU CỦA ĐỀ
title("E. JOIN + GROUP BY TRÊN FILE DỮ LIỆU CỦA ĐỀ")
df = load_data()
cat = pick_category_col(df)
num = pick_numeric_col(df)
print(f"Cột phân loại: '{cat}', cột số: '{num}'")

# Tạo bảng "danh mục" từ cột phân loại (giống tách bảng cha) rồi JOIN ngược lại
dm = (df.groupby(cat)[num].agg(SoLuong="count", TB_Nhom="mean").round(2)
        .reset_index())
dm.insert(0, "Ma_" + cat, range(1, len(dm) + 1))                    # khóa chính tự tăng
print("Bảng danh mục:\n", dm)
df_join = df.merge(dm, on=cat, how="left")
df_join["Tren_TB_Nhom"] = df_join[num] > df_join["TB_Nhom"]
print("\nSau JOIN:\n", df_join[[cat, num, "Ma_" + cat, "TB_Nhom", "Tren_TB_Nhom"]].head())

# Group by + HAVING trên dữ liệu đề
g = df.groupby(cat)[num].agg(["count", "mean", "min", "max"]).round(2)
print(f"\nGROUP BY {cat}:\n", g)
print(f"\nHAVING mean > TB chung ({df[num].mean():.2f}):\n", g[g["mean"] > df[num].mean()])
