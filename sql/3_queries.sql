/* =====================================================================
   PART 1 - 10 CÂU TRUY VẤN (SQL Server / T-SQL)
   Chạy SAU 1_create_database.sql và 2_insert_sample_data.sql.
   Chạy thử không cần SQL Server:  python db_3_sql_exam.py  (chạy đúng file này trên SQLite)

   QUY ƯỚC DOANH THU
     Câu 3 đề định nghĩa: Revenue = Quantity * UnitPrice  -> dùng định nghĩa này cho câu 3, 4, 6, 9.
     Nếu muốn doanh thu SAU giảm giá: Quantity * UnitPrice * (1 - Discount).
     Câu 5 và câu 10 đề yêu cầu tính có Discount.

   KHÁC BIỆT SQL Server  <->  MySQL
     SELECT TOP 5 ...             <->  SELECT ... LIMIT 5   (LIMIT đặt cuối câu)
     YEAR(d), MONTH(d)            :    giống nhau
     AS [Year]                    <->  AS `Year`  (hoặc AS Year)
     ISNULL(x, 0)                 <->  IFNULL(x, 0)   (COALESCE dùng được cả hai)
     CAST(x AS DECIMAL(12, 2))    :    giống nhau
   ===================================================================== */


-- =====================================================================
-- Q1. List All Active Orders: các đơn đặt trong năm 2023, mới nhất trước
-- =====================================================================
SELECT OrderID, OrderDate, CustomerID, Status
FROM Orders
WHERE YEAR(OrderDate) = 2023
ORDER BY OrderDate DESC;
-- Cách khác (dùng được index):  WHERE OrderDate >= '2023-01-01' AND OrderDate < '2024-01-01'
-- Nếu thầy hiểu "Active" là chưa hủy: thêm  AND Status <> 'Cancelled'


-- =====================================================================
-- Q2. Customer Order History: số đơn của mỗi khách, KỂ CẢ khách chưa có đơn (= 0)
-- =====================================================================
SELECT c.CompanyName,
       c.Country,
       COUNT(o.OrderID) AS Total_Orders
FROM Customers AS c
LEFT JOIN Orders AS o ON o.CustomerID = c.CustomerID
GROUP BY c.CustomerID, c.CompanyName, c.Country
ORDER BY Total_Orders DESC, c.CompanyName;
-- LEFT JOIN để giữ khách chưa có đơn.
-- COUNT(o.OrderID) chỉ đếm giá trị khác NULL nên khách chưa có đơn ra 0.
-- Không dùng COUNT(*) vì sẽ ra 1 cho khách chưa có đơn.


-- =====================================================================
-- Q3. Top Selling Products: 5 sản phẩm bán được nhiều nhất (theo tổng số lượng)
-- =====================================================================
SELECT TOP 5
       p.ProductName,
       SUM(od.Quantity)                AS Total_Quantity_Sold,
       SUM(od.Quantity * od.UnitPrice) AS Total_Revenue
FROM OrderDetails AS od
JOIN Products AS p ON p.ProductID = od.ProductID
GROUP BY p.ProductID, p.ProductName
ORDER BY Total_Quantity_Sold DESC;
-- Có hòa ở vị trí thứ 5 thì dùng  SELECT TOP 5 WITH TIES  để lấy hết.
-- MySQL: bỏ TOP 5, thêm  LIMIT 5  sau ORDER BY.


-- =====================================================================
-- Q4. Sales Performance by Employee: doanh thu + số đơn của mỗi nhân viên
-- =====================================================================
SELECT e.FirstName,
       e.LastName,
       COALESCE(SUM(od.Quantity * od.UnitPrice), 0) AS Total_Revenue,
       COUNT(DISTINCT o.OrderID)                    AS Total_Orders_Count
FROM Employees AS e
JOIN Orders AS o             ON o.EmployeeID = e.EmployeeID
LEFT JOIN OrderDetails AS od ON od.OrderID   = o.OrderID
GROUP BY e.EmployeeID, e.FirstName, e.LastName
ORDER BY Total_Revenue DESC;
-- JOIN (inner) Employees - Orders: nhân viên chưa có đơn tự bị loại ("at least one order").
-- COUNT(DISTINCT o.OrderID) vì sau khi join OrderDetails, 1 đơn lặp lại nhiều dòng.
-- Cách viết khác cho điều kiện: LEFT JOIN Orders ... HAVING COUNT(o.OrderID) >= 1


-- =====================================================================
-- Q5. Orders with High Discounts: chi tiết đơn có Discount > 10%
-- =====================================================================
SELECT od.OrderID,
       p.ProductName,
       od.Quantity,
       od.UnitPrice,
       od.Discount,
       od.UnitPrice * od.Quantity * (1 - od.Discount) AS Final_Price
FROM OrderDetails AS od
JOIN Products AS p ON p.ProductID = od.ProductID
WHERE od.Discount > 0.10
ORDER BY od.OrderID, p.ProductName;
-- Discount lưu dạng tỉ lệ (0.15 = 15%). Nếu lưu dạng phần trăm (15) thì: WHERE Discount > 10
-- và Final_Price = UnitPrice * Quantity * (1 - Discount / 100.0)


-- =====================================================================
-- Q6. Monthly Sales Trend: doanh thu theo từng tháng của từng năm
-- =====================================================================
SELECT YEAR(o.OrderDate)                AS [Year],
       MONTH(o.OrderDate)               AS [Month],
       SUM(od.Quantity * od.UnitPrice)  AS Total_Monthly_Revenue
FROM Orders AS o
JOIN OrderDetails AS od ON od.OrderID = o.OrderID
GROUP BY YEAR(o.OrderDate), MONTH(o.OrderDate)
ORDER BY [Year], [Month];
-- GROUP BY phải lặp lại biểu thức YEAR(...), MONTH(...) (SQL Server không cho GROUP BY theo alias).


-- =====================================================================
-- Q7. Customers from Specific Countries: khách ở Germany, Mexico, USA
-- =====================================================================
SELECT CompanyName, ContactName, City, Country
FROM Customers
WHERE Country IN ('Germany', 'Mexico', 'USA')
ORDER BY Country ASC, CompanyName ASC;


-- =====================================================================
-- Q8. Products never ordered ("dead stock"): sản phẩm không có trong OrderDetails
-- =====================================================================
SELECT p.ProductID, p.ProductName, p.Price
FROM Products AS p
WHERE NOT EXISTS (SELECT 1
                  FROM OrderDetails AS od
                  WHERE od.ProductID = p.ProductID)
ORDER BY p.ProductID;
-- Cách 2 (LEFT JOIN ... IS NULL):
--   SELECT p.ProductID, p.ProductName, p.Price
--   FROM Products p LEFT JOIN OrderDetails od ON od.ProductID = p.ProductID
--   WHERE od.OrderDetailID IS NULL
-- Cách 3: WHERE p.ProductID NOT IN (SELECT ProductID FROM OrderDetails)
--   Cẩn thận: nếu cột trong subquery có NULL thì NOT IN trả về rỗng. NOT EXISTS an toàn hơn.


-- =====================================================================
-- Q9. Average Order Value by Country = Tổng doanh thu / Số đơn, làm tròn 2 chữ số
-- =====================================================================
SELECT c.Country,
       CAST(ROUND(SUM(od.Quantity * od.UnitPrice) * 1.0
                  / COUNT(DISTINCT o.OrderID), 2) AS DECIMAL(12, 2)) AS Average_Order_Value,
       COUNT(DISTINCT c.CustomerID) AS Total_Customers
FROM Customers AS c
JOIN Orders AS o             ON o.CustomerID = c.CustomerID
LEFT JOIN OrderDetails AS od ON od.OrderID   = o.OrderID
GROUP BY c.Country
HAVING COUNT(DISTINCT o.OrderID) >= 1
ORDER BY Average_Order_Value DESC;
-- JOIN Customers - Orders (inner) nên nước không có đơn tự bị loại. HAVING ghi rõ điều kiện đề bài.
-- Không dùng AVG(Quantity * UnitPrice): đó là trung bình mỗi DÒNG chi tiết, không phải mỗi ĐƠN.
-- * 1.0 để tránh chia nguyên (int / int) ở một số hệ quản trị.
-- Total_Customers ở đây = số khách CÓ ĐẶT HÀNG ở nước đó.


-- =====================================================================
-- Q10. Detailed Order Invoice cho 1 đơn (OrderID = 10248), sắp theo tên sản phẩm
-- =====================================================================
SELECT o.OrderID,
       o.OrderDate,
       c.CompanyName,
       p.ProductName,
       od.Quantity,
       od.UnitPrice,
       od.Discount,
       od.Quantity * od.UnitPrice * (1 - od.Discount) AS Line_Total
FROM Orders AS o
JOIN Customers AS c     ON c.CustomerID = o.CustomerID
JOIN OrderDetails AS od ON od.OrderID   = o.OrderID
JOIN Products AS p      ON p.ProductID  = od.ProductID
WHERE o.OrderID = 10248
ORDER BY p.ProductName;
-- Dùng biến (chỉ SQL Server):
--   DECLARE @OrderID INT = 10248
--   ... WHERE o.OrderID = @OrderID
-- Tổng tiền hóa đơn: SELECT SUM(Quantity * UnitPrice * (1 - Discount)) FROM OrderDetails WHERE OrderID = 10248
