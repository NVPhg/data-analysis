"""
DB 1 - "CƠ SỞ DỮ LIỆU" BẰNG PANDAS: TẠO BẢNG, RÀNG BUỘC, QUAN HỆ
 1. Tạo bảng = tạo DataFrame (từ dict / list / đọc CSV), đặt kiểu dữ liệu từng cột
 2. Ràng buộc (viết hàm kiểm tra):
      PRIMARY KEY (duy nhất + không rỗng), khóa chính ghép,
      UNIQUE, NOT NULL, CHECK (miền giá trị), DEFAULT, FOREIGN KEY (tham chiếu bảng cha)
 3. Thêm dòng có kiểm tra ràng buộc (insert), cập nhật (update), xóa (delete, cascade)
 4. Quan hệ: 1-nhiều (KHOA - SINHVIEN), nhiều-nhiều (SINHVIEN - MONHOC qua KETQUA)
 5. Lưu bảng ra CSV / đọc lại
Chạy:  python db_1_tables_constraints.py

Mô hình QUẢN LÝ SINH VIÊN:
   KHOA(MaKhoa PK, TenKhoa UNIQUE NOT NULL, NamThanhLap)
   SINHVIEN(MaSV PK, HoTen NOT NULL, NgaySinh, GioiTinh CHECK in (Nam, Nu) DEFAULT Nam,
            Email UNIQUE, DiemTB CHECK 0..10, MaKhoa FK -> KHOA)
   MONHOC(MaMH PK, TenMH NOT NULL, SoTinChi CHECK 1..6)
   KETQUA(MaSV FK, MaMH FK, LanThi DEFAULT 1, Diem CHECK 0..10, PK = (MaSV, MaMH, LanThi))
"""
# %% setup
import os
import numpy as np
import pandas as pd
from utils import title

# %% 1. TẠO BẢNG (DataFrame)
title("1. TẠO BẢNG")
# Cách 1: từ dict (mỗi key = 1 cột)
khoa = pd.DataFrame({
    "MaKhoa": ["CNTT", "KT", "NN", "CK"],
    "TenKhoa": ["Cong nghe thong tin", "Kinh te", "Ngoai ngu", "Co khi"],
    "NamThanhLap": [1995, 1990, 2000, 1985],
})

# Cách 2: từ list các dòng + danh sách tên cột
monhoc = pd.DataFrame([
    ["CSDL", "Co so du lieu", 3],
    ["PTDL", "Phan tich du lieu", 3],
    ["TOAN", "Toan cao cap", 4],
    ["ANH", "Tieng Anh", 2],
    ["KTVM", "Kinh te vi mo", 3],
], columns=["MaMH", "TenMH", "SoTinChi"])

sinhvien = pd.DataFrame([
    ["SV01", "Nguyen Van An", "2003-05-12", "Nam", "an@uni.edu", 7.8, "CNTT"],
    ["SV02", "Tran Thi Binh", "2004-01-20", "Nu", "binh@uni.edu", 8.5, "CNTT"],
    ["SV03", "Le Van Cuong", "2003-11-02", "Nam", "cuong@uni.edu", 6.2, "KT"],
    ["SV04", "Pham Thi Dung", "2004-07-15", "Nu", "dung@uni.edu", 9.1, "KT"],
    ["SV05", "Hoang Van Em", "2002-03-30", "Nam", "em@uni.edu", 5.4, "NN"],
    ["SV06", "Vu Thi Giang", "2003-09-09", "Nu", "giang@uni.edu", 7.0, "CNTT"],
    ["SV07", "Dang Van Hung", "2004-12-25", "Nam", "hung@uni.edu", 4.8, "CK"],
    ["SV08", "Bui Thi Lan", "2003-06-18", "Nu", None, None, None],      # chưa có khoa
], columns=["MaSV", "HoTen", "NgaySinh", "GioiTinh", "Email", "DiemTB", "MaKhoa"])

ketqua = pd.DataFrame([
    ["SV01", "CSDL", 1, 8.0], ["SV01", "PTDL", 1, 7.5], ["SV01", "TOAN", 1, 6.0],
    ["SV02", "CSDL", 1, 9.0], ["SV02", "PTDL", 1, 8.5], ["SV02", "ANH", 1, 7.0],
    ["SV03", "KTVM", 1, 6.5], ["SV03", "TOAN", 1, 3.5], ["SV03", "TOAN", 2, 5.5],
    ["SV04", "KTVM", 1, 9.5], ["SV04", "ANH", 1, 8.0],
    ["SV05", "ANH", 1, 5.0], ["SV05", "CSDL", 1, 4.0],
    ["SV06", "CSDL", 1, 7.0], ["SV06", "PTDL", 1, 6.5],
    ["SV07", "TOAN", 1, 4.5],
], columns=["MaSV", "MaMH", "LanThi", "Diem"])

# Đặt kiểu dữ liệu cho cột (giống khai báo kiểu khi CREATE TABLE)
sinhvien["NgaySinh"] = pd.to_datetime(sinhvien["NgaySinh"])
sinhvien["GioiTinh"] = sinhvien["GioiTinh"].astype("category")
sinhvien["DiemTB"] = sinhvien["DiemTB"].astype(float)
ketqua["LanThi"] = ketqua["LanThi"].astype(int)

for name, t in [("KHOA", khoa), ("MONHOC", monhoc), ("SINHVIEN", sinhvien), ("KETQUA", ketqua)]:
    print(f"\n{name}: {t.shape[0]} dòng x {t.shape[1]} cột")
    print(t.dtypes.to_string())
print("\n", sinhvien)

# Bảng rỗng có sẵn cột (giống CREATE TABLE chưa có dữ liệu)
lop = pd.DataFrame(columns=["MaLop", "TenLop", "MaKhoa"])


# %% 2. HÀM KIỂM TRA RÀNG BUỘC
def check_primary_key(df, cols):
    """PRIMARY KEY: không rỗng + không trùng (cols có thể là 1 cột hoặc list nhiều cột)."""
    cols = [cols] if isinstance(cols, str) else list(cols)
    null_rows = df[df[cols].isnull().any(axis=1)]
    dup_rows = df[df.duplicated(subset=cols, keep=False)]
    return null_rows.empty and dup_rows.empty, pd.concat([null_rows, dup_rows])


def check_unique(df, col):
    """UNIQUE: không trùng (cho phép nhiều NULL như SQL)."""
    s = df[col].dropna()
    dup = s[s.duplicated(keep=False)]
    return dup.empty, df.loc[dup.index]


def check_not_null(df, col):
    bad = df[df[col].isnull()]
    return bad.empty, bad


def check_values(df, col, condition):
    """CHECK: condition là hàm nhận Series trả về Series True/False. NULL được bỏ qua."""
    s = df[col]
    bad = df[s.notna() & ~condition(s)]
    return bad.empty, bad


def check_foreign_key(child, col, parent, parent_col):
    """FOREIGN KEY: giá trị (khác NULL) ở bảng con phải tồn tại ở bảng cha."""
    s = child[col]
    bad = child[s.notna() & ~s.isin(parent[parent_col])]
    return bad.empty, bad


def validate_all():
    """Chạy toàn bộ ràng buộc của CSDL, in OK / VI PHẠM."""
    rules = [
        ("PK KHOA(MaKhoa)", check_primary_key(khoa, "MaKhoa")),
        ("UNIQUE KHOA(TenKhoa)", check_unique(khoa, "TenKhoa")),
        ("NOT NULL KHOA(TenKhoa)", check_not_null(khoa, "TenKhoa")),
        ("PK MONHOC(MaMH)", check_primary_key(monhoc, "MaMH")),
        ("CHECK SoTinChi 1..6", check_values(monhoc, "SoTinChi", lambda s: s.between(1, 6))),
        ("PK SINHVIEN(MaSV)", check_primary_key(sinhvien, "MaSV")),
        ("NOT NULL SINHVIEN(HoTen)", check_not_null(sinhvien, "HoTen")),
        ("UNIQUE SINHVIEN(Email)", check_unique(sinhvien, "Email")),
        ("CHECK GioiTinh in (Nam, Nu)",
         check_values(sinhvien, "GioiTinh", lambda s: s.isin(["Nam", "Nu"]))),
        ("CHECK DiemTB 0..10", check_values(sinhvien, "DiemTB", lambda s: s.between(0, 10))),
        ("FK SINHVIEN.MaKhoa -> KHOA", check_foreign_key(sinhvien, "MaKhoa", khoa, "MaKhoa")),
        ("PK KETQUA(MaSV, MaMH, LanThi)", check_primary_key(ketqua, ["MaSV", "MaMH", "LanThi"])),
        ("CHECK Diem 0..10", check_values(ketqua, "Diem", lambda s: s.between(0, 10))),
        ("FK KETQUA.MaSV -> SINHVIEN", check_foreign_key(ketqua, "MaSV", sinhvien, "MaSV")),
        ("FK KETQUA.MaMH -> MONHOC", check_foreign_key(ketqua, "MaMH", monhoc, "MaMH")),
    ]
    all_ok = True
    for name, (ok, bad) in rules:
        print(f"  [{'OK' if ok else 'VI PHẠM'}] {name}")
        if not ok:
            all_ok = False
            print(bad.to_string())
    return all_ok


title("2. KIỂM TRA RÀNG BUỘC")
print("=> Toàn bộ CSDL hợp lệ:", validate_all())


# %% 3. INSERT / UPDATE / DELETE có kiểm tra ràng buộc
class ConstraintError(Exception):
    pass


def insert_sinhvien(row):
    """Thêm 1 sinh viên, kiểm tra ràng buộc TRƯỚC khi thêm (giống DBMS từ chối INSERT sai)."""
    global sinhvien
    row = dict(row)
    row.setdefault("GioiTinh", "Nam")                         # DEFAULT
    if not row.get("MaSV") or row["MaSV"] in set(sinhvien["MaSV"]):
        raise ConstraintError(f"PRIMARY KEY: MaSV '{row.get('MaSV')}' rỗng hoặc đã tồn tại")
    if not row.get("HoTen"):
        raise ConstraintError("NOT NULL: HoTen không được rỗng")
    if row["GioiTinh"] not in ("Nam", "Nu"):
        raise ConstraintError(f"CHECK: GioiTinh '{row['GioiTinh']}' không hợp lệ")
    if row.get("DiemTB") is not None and not 0 <= row["DiemTB"] <= 10:
        raise ConstraintError(f"CHECK: DiemTB {row['DiemTB']} ngoài [0, 10]")
    if row.get("Email") and row["Email"] in set(sinhvien["Email"].dropna()):
        raise ConstraintError(f"UNIQUE: Email '{row['Email']}' đã tồn tại")
    if row.get("MaKhoa") and row["MaKhoa"] not in set(khoa["MaKhoa"]):
        raise ConstraintError(f"FOREIGN KEY: MaKhoa '{row['MaKhoa']}' không có trong KHOA")
    new = pd.DataFrame([row]).reindex(columns=sinhvien.columns)
    new["NgaySinh"] = pd.to_datetime(new["NgaySinh"])
    sinhvien = pd.concat([sinhvien.astype({"GioiTinh": object}), new], ignore_index=True)
    sinhvien["GioiTinh"] = sinhvien["GioiTinh"].astype("category")
    print(f"  [OK] Đã thêm {row['MaSV']}")


title("3. INSERT / UPDATE / DELETE")
insert_sinhvien({"MaSV": "SV09", "HoTen": "Ngo Van Khoa", "NgaySinh": "2004-02-02",
                 "Email": "khoa@uni.edu", "DiemTB": 6.8, "MaKhoa": "KT"})   # GioiTinh = DEFAULT
tests = [
    {"MaSV": "SV01", "HoTen": "Trung khoa chinh"},
    {"MaSV": "SV90", "HoTen": "Sai gioi tinh", "GioiTinh": "Khac"},
    {"MaSV": "SV91", "HoTen": "Sai khoa", "MaKhoa": "XXX"},
    {"MaSV": "SV92", "HoTen": "Trung email", "Email": "an@uni.edu"},
    {"MaSV": "SV93", "HoTen": None},
    {"MaSV": "SV94", "HoTen": "Diem sai", "DiemTB": 11},
]
for t in tests:
    try:
        insert_sinhvien(t)
    except ConstraintError as e:
        print("  [BỊ CHẶN]", e)

# Thêm nhiều dòng 1 lúc (không kiểm tra): pd.concat([df, df_moi], ignore_index=True)
# Thêm 1 dòng nhanh: df.loc[len(df)] = [giá trị theo đúng thứ tự cột]

# UPDATE ... SET ... WHERE ...
sinhvien.loc[sinhvien["MaSV"] == "SV01", "DiemTB"] = 8.0
ketqua.loc[(ketqua["MaMH"] == "TOAN") & (ketqua["Diem"] < 10), "Diem"] += 0.5
print("  UPDATE: SV01 DiemTB =", sinhvien.loc[sinhvien["MaSV"] == "SV01", "DiemTB"].iloc[0])

# DELETE ... WHERE ...   (ON DELETE CASCADE: xóa SV thì xóa luôn kết quả của SV đó)
xoa = "SV07"
sinhvien = sinhvien[sinhvien["MaSV"] != xoa].reset_index(drop=True)
ketqua = ketqua[ketqua["MaSV"].isin(sinhvien["MaSV"])].reset_index(drop=True)
print(f"  DELETE {xoa} (cascade) -> SINHVIEN còn {len(sinhvien)} dòng, KETQUA còn {len(ketqua)} dòng")
# ON DELETE SET NULL: xóa khoa thì MaKhoa của SV thành NULL
# sinhvien.loc[~sinhvien["MaKhoa"].isin(khoa["MaKhoa"]), "MaKhoa"] = None

print("\nKiểm tra lại sau khi sửa:", validate_all())

# %% 4. QUAN HỆ
title("4. QUAN HỆ")
# 1 - nhiều: mỗi KHOA có nhiều SINHVIEN (đếm số SV mỗi khoa)
print("KHOA (1) - (n) SINHVIEN:")
print(sinhvien.groupby("MaKhoa")["MaSV"].apply(list))
# Kiểm tra quan hệ khi merge: validate="one_to_many" báo lỗi nếu bên trái bị trùng khóa
kh_sv = khoa.merge(sinhvien, on="MaKhoa", how="inner", validate="one_to_many")
print("merge validate='one_to_many': OK,", len(kh_sv), "dòng")

# nhiều - nhiều: SINHVIEN - MONHOC thông qua bảng trung gian KETQUA
print("\nSINHVIEN (n) - (n) MONHOC qua KETQUA:")
print("  Mỗi SV học các môn:", ketqua.groupby("MaSV")["MaMH"].unique().to_dict())
print("  Mỗi môn có các SV :", ketqua.groupby("MaMH")["MaSV"].unique().to_dict())

# Đặt khóa chính làm index (tra cứu nhanh theo khóa)
sv_idx = sinhvien.set_index("MaSV")
print("\nTra cứu theo khóa chính sv_idx.loc['SV02']:\n", sv_idx.loc["SV02"])
print("Index là duy nhất (PK hợp lệ):", sv_idx.index.is_unique)

# %% 5. LƯU / ĐỌC BẢNG
title("5. LƯU BẢNG RA CSV")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals()
                   else os.getcwd(), "outputs", "db")
os.makedirs(out, exist_ok=True)
for name, t in [("khoa", khoa), ("monhoc", monhoc), ("sinhvien", sinhvien), ("ketqua", ketqua)]:
    t.to_csv(os.path.join(out, name + ".csv"), index=False)
print("Đã lưu vào", out)
# Đọc lại: sinhvien = pd.read_csv("outputs/db/sinhvien.csv", parse_dates=["NgaySinh"])
