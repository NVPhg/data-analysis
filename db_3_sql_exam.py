"""
DB 3 - SQL THẬT (Part 1 của đề): chạy thử các file trong thư mục sql/ mà KHÔNG cần cài SQL Server.
  sql/1_create_database.sql   : CREATE DATABASE, CREATE TABLE, PK, FK, CHECK, DEFAULT, UNIQUE
  sql/2_insert_sample_data.sql: dữ liệu mẫu
  sql/3_queries.sql           : 10 câu truy vấn (Q1 -> Q10)
Các file .sql viết bằng T-SQL (SQL Server). File này chạy CHÍNH các file đó trên SQLite
(có sẵn trong Python) sau khi chuyển vài cú pháp riêng của SQL Server:
  bỏ GO / CREATE DATABASE / USE, đổi "SELECT TOP n" thành "LIMIT n", thêm hàm YEAR(), MONTH(), ISNULL().
Chạy:  python db_3_sql_exam.py
"""
# %% setup
import re
import sqlite3

import pandas as pd
from utils import title, _resolve

SQL_DIR = "sql"


def read_sql_file(name):
    with open(_resolve(f"{SQL_DIR}/{name}"), encoding="utf-8") as f:
        return f.read()


def tsql_to_sqlite(sql):
    """Chuyển các cú pháp riêng của SQL Server sang SQLite."""
    sql = re.sub(r"--\s*\[SQLSERVER-ONLY-BEGIN\].*?--\s*\[SQLSERVER-ONLY-END\]", "", sql, flags=re.S)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.S)                 # bỏ comment /* */
    sql = re.sub(r"--[^\n]*", "", sql)                               # bỏ comment --
    sql = re.sub(r"^\s*GO\s*$", "", sql, flags=re.M | re.I)          # bỏ GO
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    out = []
    for s in statements:
        m = re.match(r"SELECT\s+TOP\s+(\d+)\s+", s, flags=re.I)
        if m:                                                        # SELECT TOP n ... -> ... LIMIT n
            s = "SELECT " + s[m.end():] + f" LIMIT {m.group(1)}"
        out.append(s)
    return out


def connect():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")                         # SQLite mặc định TẮT kiểm tra FK
    conn.create_function("YEAR", 1, lambda d: int(str(d)[:4]) if d else None)
    conn.create_function("MONTH", 1, lambda d: int(str(d)[5:7]) if d else None)
    conn.create_function("ISNULL", 2, lambda x, y: y if x is None else x)
    return conn


conn = connect()

# %% Câu 1: tạo bảng + dữ liệu mẫu
title("PART 1 - CÂU 1: TẠO DATABASE, BẢNG, PK, FK")
for stmt in tsql_to_sqlite(read_sql_file("1_create_database.sql")):
    conn.execute(stmt)
for stmt in tsql_to_sqlite(read_sql_file("2_insert_sample_data.sql")):
    conn.execute(stmt)
conn.commit()

for t in ["Employees", "Customers", "Products", "Orders", "OrderDetails"]:
    n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    fks = conn.execute(f"PRAGMA foreign_key_list({t})").fetchall()
    fk_txt = ", ".join(f"{r[3]} -> {r[2]}.{r[4]}" for r in fks) or "(không có)"
    print(f"{t:<13} {n:>3} dòng | FK: {fk_txt}")

# %% Kiểm tra ràng buộc hoạt động (đều phải bị TỪ CHỐI)
title("KIỂM TRA RÀNG BUỘC (các lệnh sai phải bị từ chối)")
bad = [
    ("Trùng khóa chính", "INSERT INTO Customers (CustomerID, CompanyName) VALUES (1, 'Dup')"),
    ("FK sai: khách 999 không tồn tại",
     "INSERT INTO Orders (OrderID, CustomerID, EmployeeID, OrderDate, Status) "
     "VALUES (99999, 999, 1, '2024-01-01', 'Pending')"),
    ("CHECK: Quantity <= 0",
     "INSERT INTO OrderDetails VALUES (99, 10248, 3, 0, 10.00, 0)"),
    ("CHECK: Discount > 1",
     "INSERT INTO OrderDetails VALUES (99, 10248, 3, 1, 10.00, 1.5)"),
    ("NOT NULL: thiếu ProductName", "INSERT INTO Products (ProductID, Price) VALUES (99, 1)"),
    ("Xóa khách hàng đang có đơn (FK chặn)", "DELETE FROM Customers WHERE CustomerID = 1"),
]
for label, stmt in bad:
    try:
        conn.execute(stmt)
        conn.rollback()
        raise AssertionError(f"Ràng buộc KHÔNG chặn được: {label}")
    except sqlite3.IntegrityError as e:
        print(f"OK - bị từ chối: {label:<40} ({e})")

# %% Câu truy vấn Q1 -> Q10
QUERY_TITLES = [
    "Q1. Orders placed in 2023 (newest first)",
    "Q2. Customer order history (kể cả khách 0 đơn)",
    "Q3. Top 5 best-selling products",
    "Q4. Sales performance by employee",
    "Q5. Order details with Discount > 10%",
    "Q6. Monthly sales trend",
    "Q7. Customers in Germany, Mexico, USA",
    "Q8. Products never ordered (dead stock)",
    "Q9. Average order value by country",
    "Q10. Invoice for OrderID = 10248",
]
queries = tsql_to_sqlite(read_sql_file("3_queries.sql"))
assert len(queries) == len(QUERY_TITLES), f"Đếm được {len(queries)} câu, cần 10"

results = {}
for i, (name, q) in enumerate(zip(QUERY_TITLES, queries), start=1):
    title(name)
    df = pd.read_sql_query(q, conn)
    results[i] = df
    print(df.to_string(index=False))

# %% Tự kiểm tra kết quả theo đúng yêu cầu đề
title("TỰ KIỂM TRA KẾT QUẢ")
r = results
assert list(r[1].columns) == ["OrderID", "OrderDate", "CustomerID", "Status"]
assert r[1]["OrderDate"].str[:4].eq("2023").all() and r[1]["OrderDate"].is_monotonic_decreasing
assert r[2].loc[r[2]["CompanyName"] == "Hanoi Coffee Co", "Total_Orders"].item() == 0
assert r[2]["Total_Orders"].is_monotonic_decreasing and len(r[2]) == 8
assert len(r[3]) == 5 and r[3]["Total_Quantity_Sold"].is_monotonic_decreasing
assert "Buchanan" not in r[4]["LastName"].values and r[4]["Total_Revenue"].is_monotonic_decreasing
assert (r[5]["Discount"] > 0.1).all() and 0.1 not in r[5]["Discount"].round(2).values
assert r[6][["Year", "Month"]].apply(tuple, axis=1).is_monotonic_increasing
assert set(r[7]["Country"]) == {"Germany", "Mexico", "USA"}
assert set(r[8]["ProductName"]) == {"Pavlova", "Ikura"}
assert "Vietnam" not in r[9]["Country"].values
assert (r[10]["OrderID"] == 10248).all() and r[10]["ProductName"].is_monotonic_increasing

# Đối chiếu Q9 bằng pandas (tính lại từ đầu, độc lập với SQL)
od = pd.read_sql_query("SELECT * FROM OrderDetails", conn)
orders = pd.read_sql_query("SELECT * FROM Orders", conn)
cust = pd.read_sql_query("SELECT * FROM Customers", conn)
od["rev"] = od["Quantity"] * od["UnitPrice"]
per_order = orders.merge(od.groupby("OrderID")["rev"].sum(), on="OrderID", how="left").fillna({"rev": 0})
per_order = per_order.merge(cust[["CustomerID", "Country"]], on="CustomerID")
check = per_order.groupby("Country").agg(rev=("rev", "sum"), n=("OrderID", "nunique"))
check = (check["rev"] / check["n"]).round(2)
got = r[9].set_index("Country")["Average_Order_Value"]
assert (check.reindex(got.index) - got).abs().max() < 0.01
print("Tất cả 10 câu đúng yêu cầu đề (cột, lọc, sắp xếp, trường hợp 0 đơn, > 10%, ...).")
conn.close()
