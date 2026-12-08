/* =====================================================================
   KHUÔN TẠO DATABASE, TẠO BẢNG VÀ NHẬP DỮ LIỆU NHANH (SQL SERVER)
   Phần 1: khuôn trống để điền
   Phần 2: ví dụ đầy đủ theo đề mẫu (5 bảng Northwind)
   Phần 3: tự sinh nhiều dòng dữ liệu (100 đơn, vài trăm dòng chi tiết)
   Phần 4: kiểm tra, xóa dữ liệu để làm lại
   Thứ tự luôn là: bảng CHA trước, bảng CON sau (tạo bảng và chèn dữ liệu đều vậy).
   ===================================================================== */


/* =====================================================================
   PHẦN 1. KHUÔN TRỐNG
   ===================================================================== */
/*
CREATE DATABASE TenDB;
GO
USE TenDB;
GO

-- Bảng cha
CREATE TABLE BangCha (
    ChaID     INT IDENTITY(1,1) PRIMARY KEY,
    TenCot    NVARCHAR(100) NOT NULL,
    CotSo     DECIMAL(10,2) CHECK (CotSo >= 0),
    CotNgay   DATE
);

-- Bảng con
CREATE TABLE BangCon (
    ConID     INT IDENTITY(1,1) PRIMARY KEY,
    ChaID     INT NOT NULL,
    SoLuong   INT NOT NULL CHECK (SoLuong > 0),
    TrangThai NVARCHAR(20) DEFAULT N'Pending',
    CONSTRAINT FK_BangCon_BangCha FOREIGN KEY (ChaID) REFERENCES BangCha(ChaID)
);
GO

-- Chèn nhiều dòng một lần, KHÔNG ghi cột IDENTITY
INSERT INTO BangCha (TenCot, CotSo, CotNgay) VALUES
(N'A', 10, '2023-01-01'),
(N'B', 20, '2023-02-01');

INSERT INTO BangCon (ChaID, SoLuong) VALUES
(1, 5),
(2, 3);
*/


/* =====================================================================
   PHẦN 2. VÍ DỤ ĐẦY ĐỦ THEO ĐỀ MẪU (chạy được ngay, F5)
   ===================================================================== */

IF DB_ID('ShopDB') IS NOT NULL
BEGIN
    ALTER DATABASE ShopDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE ShopDB;
END
GO
CREATE DATABASE ShopDB;
GO
USE ShopDB;
GO

-- 1. Ba bảng cha (không có khóa ngoại)
CREATE TABLE Employees (
    EmployeeID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName  NVARCHAR(50) NOT NULL,
    LastName   NVARCHAR(50) NOT NULL,
    Title      NVARCHAR(50),
    HireDate   DATE
);

CREATE TABLE Customers (
    CustomerID  INT IDENTITY(1,1) PRIMARY KEY,
    CompanyName NVARCHAR(100) NOT NULL,
    ContactName NVARCHAR(100),
    Country     NVARCHAR(50),
    City        NVARCHAR(50)
);

CREATE TABLE Products (
    ProductID   INT IDENTITY(1,1) PRIMARY KEY,
    ProductName NVARCHAR(100) NOT NULL,
    SupplierID  INT,
    CategoryID  INT,
    Unit        NVARCHAR(50),
    Price       DECIMAL(10,2) CHECK (Price >= 0)
);

-- 2. Orders trỏ tới Customers và Employees
CREATE TABLE Orders (
    OrderID    INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    EmployeeID INT NOT NULL,
    OrderDate  DATE NOT NULL,
    ShipDate   DATE,
    Status     NVARCHAR(20),
    CONSTRAINT FK_Orders_Customers FOREIGN KEY (CustomerID) REFERENCES Customers(CustomerID),
    CONSTRAINT FK_Orders_Employees FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID)
);

-- 3. OrderDetails trỏ tới Orders và Products
CREATE TABLE OrderDetails (
    OrderDetailID INT IDENTITY(1,1) PRIMARY KEY,
    OrderID   INT NOT NULL,
    ProductID INT NOT NULL,
    Quantity  INT NOT NULL CHECK (Quantity > 0),
    UnitPrice DECIMAL(10,2) NOT NULL,
    Discount  DECIMAL(4,2) DEFAULT 0 CHECK (Discount BETWEEN 0 AND 1),
    CONSTRAINT FK_OD_Orders   FOREIGN KEY (OrderID)   REFERENCES Orders(OrderID),
    CONSTRAINT FK_OD_Products FOREIGN KEY (ProductID) REFERENCES Products(ProductID)
);
GO

-- 4. Dữ liệu bảng cha: vài dòng gõ tay là đủ
-- Máy tự đánh số ID: dòng 1 là ID 1, dòng 2 là ID 2...
INSERT INTO Employees (FirstName, LastName, Title, HireDate) VALUES
(N'Nancy',  N'Davolio',   N'Sales Representative', '2020-05-01'),
(N'Andrew', N'Fuller',    N'Sales Manager',        '2019-08-14'),
(N'Janet',  N'Leverling', N'Sales Representative', '2021-04-01');

INSERT INTO Customers (CompanyName, ContactName, Country, City) VALUES
(N'Alfreds Futterkiste',      N'Maria Anders',   N'Germany', N'Berlin'),
(N'Ana Trujillo Emparedados', N'Ana Trujillo',   N'Mexico',  N'Mexico D.F.'),
(N'Great Lakes Food Market',  N'Howard Snyder',  N'USA',     N'Eugene'),
(N'Blauer See Delikatessen',  N'Hanna Moos',     N'Germany', N'Mannheim'),
(N'Bon app',                  N'Laurence Lebihan', N'France', N'Marseille'),
(N'Hanoi Trading Co',         N'Nguyen Van An',  N'Vietnam', N'Hanoi');

INSERT INTO Products (ProductName, SupplierID, CategoryID, Unit, Price) VALUES
(N'Chai',           1, 1, N'10 boxes x 20 bags',  18.00),
(N'Chang',          1, 1, N'24 - 12 oz bottles',  19.00),
(N'Aniseed Syrup',  1, 2, N'12 - 550 ml bottles', 10.00),
(N'Tofu',           6, 7, N'40 - 100 g pkgs.',    23.25),
(N'Queso Cabrales', 5, 4, N'1 kg pkg.',           21.00),
(N'Ikura',          4, 8, N'12 - 200 ml jars',    31.00);
GO

-- 5. Dữ liệu bảng con: gõ tay vài dòng (ID khách 1-6, nhân viên 1-3, sản phẩm 1-6)
INSERT INTO Orders (CustomerID, EmployeeID, OrderDate, ShipDate, Status) VALUES
(1, 1, '2023-01-15', '2023-01-20', N'Shipped'),
(2, 2, '2023-02-03', NULL,         N'Pending'),
(3, 1, '2023-05-07', NULL,         N'Cancelled');

INSERT INTO OrderDetails (OrderID, ProductID, Quantity, UnitPrice, Discount) VALUES
(1, 1, 12, 18.00, 0),
(1, 5, 10, 21.00, 0.15),
(2, 2, 40, 19.00, 0.05),
(3, 4,  6, 23.25, 0);
GO


/* =====================================================================
   PHẦN 3. TỰ SINH NHIỀU DÒNG DỮ LIỆU
   Dùng khi cần nhiều dữ liệu để thử truy vấn mà không gõ tay.
   Công thức số ngẫu nhiên:
     số nguyên từ a đến b:  a + ABS(CHECKSUM(NEWID())) % (b - a + 1)
     ngày ngẫu nhiên:       DATEADD(DAY, ABS(CHECKSUM(NEWID())) % 730, '2023-01-01')
     số thập phân 0 đến 100: CAST(RAND(CHECKSUM(NEWID())) * 100 AS DECIMAL(10,2))
   ===================================================================== */

-- 3.1 Sinh 100 đơn hàng bằng vòng lặp WHILE
DECLARE @i INT = 1, @r INT, @d DATE;
WHILE @i <= 100
BEGIN
    SET @r = ABS(CHECKSUM(NEWID())) % 10;                             -- số ngẫu nhiên 0-9 để chọn trạng thái
    SET @d = DATEADD(DAY, ABS(CHECKSUM(NEWID())) % 730, '2023-01-01'); -- ngày đặt trong 2023-2024

    INSERT INTO Orders (CustomerID, EmployeeID, OrderDate, ShipDate, Status)
    VALUES (
        1 + ABS(CHECKSUM(NEWID())) % 5,          -- khách 1-5 (khách 6 không có đơn, để thử LEFT JOIN)
        1 + ABS(CHECKSUM(NEWID())) % 2,          -- nhân viên 1-2 (nhân viên 3 không có đơn)
        @d,
        CASE WHEN @r < 7 THEN DATEADD(DAY, 3, @d) ELSE NULL END,
        CASE WHEN @r < 7 THEN N'Shipped' WHEN @r < 9 THEN N'Pending' ELSE N'Cancelled' END
    );
    SET @i = @i + 1;
END;
GO

-- 3.2 Sinh dòng chi tiết cho mọi đơn: ghép mỗi đơn với mỗi sản phẩm (CROSS JOIN)
-- rồi giữ ngẫu nhiên khoảng 1/3 số cặp. Sản phẩm 6 (Ikura) bị bỏ ra để có "sản phẩm chưa bán".
INSERT INTO OrderDetails (OrderID, ProductID, Quantity, UnitPrice, Discount)
SELECT o.OrderID,
       p.ProductID,
       1 + ABS(CHECKSUM(NEWID())) % 30,                               -- số lượng 1-30
       p.Price,
       CASE WHEN ABS(CHECKSUM(NEWID())) % 4 = 0 THEN 0.15 ELSE 0 END  -- 1/4 số dòng giảm 15%
FROM Orders o
CROSS JOIN Products p
WHERE p.ProductID <> 6
  AND o.OrderID > 3                                                   -- 3 đơn đầu đã có chi tiết gõ tay
  AND ABS(CHECKSUM(NEWID())) % 3 = 0;
GO

-- 3.3 Đơn nào chưa có dòng chi tiết thì thêm 1 dòng (để mọi đơn đều có hàng)
INSERT INTO OrderDetails (OrderID, ProductID, Quantity, UnitPrice, Discount)
SELECT o.OrderID, 1, 5, 18.00, 0
FROM Orders o
WHERE NOT EXISTS (SELECT 1 FROM OrderDetails od WHERE od.OrderID = o.OrderID);
GO

-- 3.4 Copy dữ liệu từ bảng khác: INSERT INTO ... SELECT
-- Ví dụ thêm 1 khách mới lấy từ nhân viên (chỉ để minh họa cú pháp)
INSERT INTO Customers (CompanyName, ContactName, Country, City)
SELECT N'Staff shop', FirstName + N' ' + LastName, N'USA', N'Seattle'
FROM Employees
WHERE EmployeeID = 1;
GO


/* =====================================================================
   PHẦN 4. KIỂM TRA VÀ LÀM LẠI
   ===================================================================== */

-- Đếm số dòng mỗi bảng
SELECT 'Employees' AS Bang, COUNT(*) AS SoDong FROM Employees
UNION ALL SELECT 'Customers',    COUNT(*) FROM Customers
UNION ALL SELECT 'Products',     COUNT(*) FROM Products
UNION ALL SELECT 'Orders',       COUNT(*) FROM Orders
UNION ALL SELECT 'OrderDetails', COUNT(*) FROM OrderDetails;

-- Xóa toàn bộ dữ liệu để nhập lại: bảng CON trước, bảng CHA sau,
-- rồi đặt lại bộ đếm IDENTITY để ID chạy lại từ 1.
-- (TRUNCATE không dùng được với bảng có khóa ngoại trỏ tới, nên dùng DELETE.)
/*
DELETE FROM OrderDetails;
DELETE FROM Orders;
DELETE FROM Products;
DELETE FROM Customers;
DELETE FROM Employees;
DBCC CHECKIDENT ('OrderDetails', RESEED, 0);
DBCC CHECKIDENT ('Orders',       RESEED, 0);
DBCC CHECKIDENT ('Products',     RESEED, 0);
DBCC CHECKIDENT ('Customers',    RESEED, 0);
DBCC CHECKIDENT ('Employees',    RESEED, 0);
*/

-- Muốn ghi ID tự chọn (ví dụ OrderID 10248) thì bật IDENTITY_INSERT:
/*
SET IDENTITY_INSERT Orders ON;
INSERT INTO Orders (OrderID, CustomerID, EmployeeID, OrderDate, Status)
VALUES (10248, 1, 1, '2022-07-04', N'Shipped');
SET IDENTITY_INSERT Orders OFF;
*/
