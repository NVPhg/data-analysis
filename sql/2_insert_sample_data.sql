/* =====================================================================
   DỮ LIỆU MẪU để chạy thử 10 câu truy vấn (chạy SAU file 1_create_database.sql).
   Cú pháp INSERT chuẩn: chạy được trên SQL Server, MySQL và SQLite.
   Dữ liệu cố ý có các trường hợp "bẫy" mà đề hay hỏi:
     - Khách hàng 8 (Hanoi Coffee Co) chưa có đơn nào         -> câu 2 phải hiện 0
     - Nhân viên 5 (Steven Buchanan) chưa xử lý đơn nào        -> câu 4 không được hiện
     - Sản phẩm 8, 9 chưa từng được bán                        -> câu 8
     - Discount = 0.10 đúng bằng 10%                           -> câu 5 KHÔNG lấy (đề là "> 10%")
     - Đơn 10261 chưa có dòng chi tiết nào
     - Đơn thuộc 3 năm 2022, 2023, 2024                        -> câu 1, câu 6
   ===================================================================== */

INSERT INTO Employees (EmployeeID, FirstName, LastName, Title, HireDate) VALUES
(1, 'Nancy',    'Davolio',   'Sales Representative',  '2018-05-01'),
(2, 'Andrew',   'Fuller',    'Vice President, Sales', '2017-08-14'),
(3, 'Janet',    'Leverling', 'Sales Representative',  '2019-04-01'),
(4, 'Margaret', 'Peacock',   'Sales Representative',  '2020-05-03'),
(5, 'Steven',   'Buchanan',  'Sales Manager',         '2021-10-17');

INSERT INTO Customers (CustomerID, CompanyName, ContactName, Country, City) VALUES
(1, 'Berlin Feinkost GmbH',      'Maria Anders',   'Germany', 'Berlin'),
(2, 'Casa Trujillo',             'Ana Trujillo',   'Mexico',  'Mexico City'),
(3, 'Taqueria Moreno',           'Antonio Moreno', 'Mexico',  'Guadalajara'),
(4, 'Thames Trading Ltd',        'Thomas Hardy',   'UK',      'London'),
(5, 'Blauer See Markt',          'Hanna Moos',     'Germany', 'Mannheim'),
(6, 'Great Lakes Food Market',   'Howard Snyder',  'USA',     'Eugene'),
(7, 'Vins de Reims',             'Paul Henriot',   'France',  'Reims'),
(8, 'Hanoi Coffee Co',           'Nguyen An',      'Vietnam', 'Hanoi');

INSERT INTO Products (ProductID, ProductName, SupplierID, CategoryID, Unit, Price) VALUES
(1, 'Chai',                         1, 1, '10 boxes x 20 bags', 18.00),
(2, 'Chang',                        1, 1, '24 - 12 oz bottles', 19.00),
(3, 'Aniseed Syrup',                1, 2, '12 - 550 ml bottles', 10.00),
(4, 'Chef Anton''s Cajun Seasoning', 2, 2, '48 - 6 oz jars',     22.00),
(5, 'Tofu',                         6, 7, '40 - 100 g pkgs.',   23.25),
(6, 'Queso Cabrales',               5, 4, '1 kg pkg.',          21.00),
(7, 'Mozzarella di Giovanni',       14, 4, '24 - 200 g pkgs.',  34.80),
(8, 'Pavlova',                      7, 3, '32 - 500 g boxes',   17.45),
(9, 'Ikura',                        4, 8, '12 - 200 ml jars',   31.00);

INSERT INTO Orders (OrderID, CustomerID, EmployeeID, OrderDate, ShipDate, Status) VALUES
(10248, 7, 4, '2022-11-04', '2022-11-16', 'Shipped'),
(10249, 1, 1, '2022-12-05', '2022-12-10', 'Shipped'),
(10250, 4, 3, '2023-01-08', '2023-01-12', 'Shipped'),
(10251, 2, 3, '2023-02-08', '2023-02-15', 'Shipped'),
(10252, 6, 1, '2023-02-20', '2023-02-25', 'Shipped'),
(10253, 1, 2, '2023-03-10', '2023-03-16', 'Shipped'),
(10254, 5, 1, '2023-05-11', '2023-05-23', 'Shipped'),
(10255, 3, 4, '2023-07-12', '2023-07-15', 'Shipped'),
(10256, 6, 3, '2023-07-15', NULL,         'Cancelled'),
(10257, 1, 1, '2023-11-16', '2023-11-22', 'Shipped'),
(10258, 2, 2, '2023-12-17', '2023-12-23', 'Shipped'),
(10259, 6, 4, '2024-01-18', '2024-01-25', 'Shipped'),
(10260, 4, 1, '2024-02-19', NULL,         'Pending'),
(10261, 5, 2, '2024-02-19', NULL,         'Pending');

INSERT INTO OrderDetails (OrderDetailID, OrderID, ProductID, Quantity, UnitPrice, Discount) VALUES
( 1, 10248, 6, 12, 14.00, 0.00),
( 2, 10248, 7,  5, 34.80, 0.00),
( 3, 10249, 5,  9, 18.60, 0.00),
( 4, 10249, 2, 40, 15.20, 0.00),
( 5, 10250, 1, 10, 14.40, 0.00),
( 6, 10250, 3, 35,  8.00, 0.15),
( 7, 10250, 4, 15, 16.80, 0.15),
( 8, 10251, 1,  6, 14.40, 0.05),
( 9, 10251, 6, 15, 16.80, 0.05),
(10, 10251, 5, 20, 18.60, 0.00),
(11, 10252, 2, 40, 15.20, 0.05),
(12, 10252, 7, 25, 34.80, 0.20),
(13, 10252, 3, 40,  8.00, 0.00),
(14, 10253, 1, 20, 14.40, 0.00),
(15, 10253, 4, 42, 16.80, 0.00),
(16, 10253, 6, 40, 21.00, 0.10),
(17, 10254, 2, 15, 19.00, 0.15),
(18, 10254, 5, 21, 23.25, 0.15),
(19, 10255, 2, 20, 19.00, 0.00),
(20, 10255, 3, 35, 10.00, 0.00),
(21, 10255, 7, 25, 34.80, 0.00),
(22, 10256, 4, 15, 22.00, 0.00),
(23, 10257, 1, 25, 18.00, 0.25),
(24, 10257, 6,  6, 21.00, 0.00),
(25, 10258, 2, 50, 19.00, 0.20),
(26, 10258, 4, 65, 22.00, 0.20),
(27, 10259, 5, 10, 23.25, 0.00),
(28, 10259, 1,  1, 18.00, 0.00),
(29, 10260, 7, 16, 34.80, 0.25),
(30, 10260, 3, 50, 10.00, 0.00);
