/* =====================================================================
   PART 1 - CÂU 1: TẠO DATABASE + BẢNG, KHÓA CHÍNH (PK), KHÓA NGOẠI (FK)
   Cú pháp: SQL Server (T-SQL) - giống sơ đồ trong đề (SSMS).
   Khác biệt với MySQL: xem cuối file.

   Quan hệ trong sơ đồ (1 - nhiều):
     Employees  1 ---< Orders        (Orders.EmployeeID  -> Employees.EmployeeID)
     Customers  1 ---< Orders        (Orders.CustomerID  -> Customers.CustomerID)
     Orders     1 ---< OrderDetails  (OrderDetails.OrderID   -> Orders.OrderID)
     Products   1 ---< OrderDetails  (OrderDetails.ProductID -> Products.ProductID)
   Thứ tự tạo bảng: bảng CHA trước (Employees, Customers, Products), rồi Orders, cuối cùng OrderDetails.
   Thứ tự xóa bảng: ngược lại (con trước, cha sau).
   ===================================================================== */

-- [SQLSERVER-ONLY-BEGIN]
IF DB_ID(N'SalesDB') IS NULL
    CREATE DATABASE SalesDB;
GO
USE SalesDB;
GO
-- [SQLSERVER-ONLY-END]

DROP TABLE IF EXISTS OrderDetails;
DROP TABLE IF EXISTS Orders;
DROP TABLE IF EXISTS Products;
DROP TABLE IF EXISTS Customers;
DROP TABLE IF EXISTS Employees;
GO

CREATE TABLE Employees (
    EmployeeID  INT           NOT NULL,
    FirstName   NVARCHAR(50)  NOT NULL,
    LastName    NVARCHAR(50)  NOT NULL,
    Title       NVARCHAR(100) NULL,
    HireDate    DATE          NULL,
    CONSTRAINT PK_Employees PRIMARY KEY (EmployeeID)
);

CREATE TABLE Customers (
    CustomerID   INT           NOT NULL,
    CompanyName  NVARCHAR(100) NOT NULL,
    ContactName  NVARCHAR(100) NULL,
    Country      NVARCHAR(50)  NULL,
    City         NVARCHAR(50)  NULL,
    CONSTRAINT PK_Customers PRIMARY KEY (CustomerID)
);

CREATE TABLE Products (
    ProductID    INT           NOT NULL,
    ProductName  NVARCHAR(100) NOT NULL,
    SupplierID   INT           NULL,      -- đề không có bảng Suppliers nên không đặt FK
    CategoryID   INT           NULL,      -- đề không có bảng Categories nên không đặt FK
    Unit         NVARCHAR(50)  NULL,
    Price        DECIMAL(10, 2) NOT NULL DEFAULT 0,
    CONSTRAINT PK_Products PRIMARY KEY (ProductID),
    CONSTRAINT CK_Products_Price CHECK (Price >= 0)
);

CREATE TABLE Orders (
    OrderID     INT          NOT NULL,
    CustomerID  INT          NOT NULL,
    EmployeeID  INT          NULL,
    OrderDate   DATE         NOT NULL,
    ShipDate    DATE         NULL,        -- NULL = chưa giao
    Status      NVARCHAR(20) NOT NULL DEFAULT 'Pending',
    CONSTRAINT PK_Orders PRIMARY KEY (OrderID),
    CONSTRAINT FK_Orders_Customers FOREIGN KEY (CustomerID)
        REFERENCES Customers (CustomerID),
    CONSTRAINT FK_Orders_Employees FOREIGN KEY (EmployeeID)
        REFERENCES Employees (EmployeeID),
    CONSTRAINT CK_Orders_ShipDate CHECK (ShipDate IS NULL OR ShipDate >= OrderDate)
);

CREATE TABLE OrderDetails (
    OrderDetailID  INT            NOT NULL,
    OrderID        INT            NOT NULL,
    ProductID      INT            NOT NULL,
    Quantity       INT            NOT NULL,
    UnitPrice      DECIMAL(10, 2) NOT NULL,   -- giá lúc bán (có thể khác Products.Price)
    Discount       DECIMAL(4, 2)  NOT NULL DEFAULT 0,   -- 0.15 = giảm 15%
    CONSTRAINT PK_OrderDetails PRIMARY KEY (OrderDetailID),
    CONSTRAINT FK_OrderDetails_Orders FOREIGN KEY (OrderID)
        REFERENCES Orders (OrderID) ON DELETE CASCADE,   -- xóa đơn thì xóa luôn chi tiết
    CONSTRAINT FK_OrderDetails_Products FOREIGN KEY (ProductID)
        REFERENCES Products (ProductID),
    CONSTRAINT UQ_OrderDetails_Order_Product UNIQUE (OrderID, ProductID),
    CONSTRAINT CK_OrderDetails_Quantity CHECK (Quantity > 0),
    CONSTRAINT CK_OrderDetails_Discount CHECK (Discount >= 0 AND Discount <= 1)
);
GO

/* ---------------------------------------------------------------------
   CÁCH KHÁC: thêm khóa ngoại SAU khi đã tạo bảng
     ALTER TABLE Orders
         ADD CONSTRAINT FK_Orders_Customers
         FOREIGN KEY (CustomerID) REFERENCES Customers (CustomerID);

   KHÓA CHÍNH TỰ TĂNG
     SQL Server : OrderID INT IDENTITY(1,1) PRIMARY KEY
     MySQL      : OrderID INT AUTO_INCREMENT PRIMARY KEY

   KHÁC BIỆT KHI CHẠY TRÊN MySQL
     - Bỏ các dòng GO, bỏ khối IF DB_ID(...). Dùng:
         CREATE DATABASE IF NOT EXISTS SalesDB;
         USE SalesDB;
     - NVARCHAR viết thành VARCHAR (MySQL vẫn chấp nhận NVARCHAR).
   --------------------------------------------------------------------- */
