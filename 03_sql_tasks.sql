
-- =====================================================
-- ONLINE FOOD DELIVERY ANALYSIS
-- SQL ANALYSIS AND DATA VERIFICATION
-- =====================================================

CREATE DATABASE IF NOT EXISTS online_food_delivery_db;

USE online_food_delivery_db;


-- =====================================================
-- TABLE CREATION REFERENCE
-- Already created in MySQL with 100,000 records.
-- Kept here for project documentation only.
-- Do not execute this block again.
-- =====================================================

/*
CREATE TABLE food_delivery (
    Order_ID VARCHAR(50),
    Customer_ID VARCHAR(50),
    Customer_Age INT,
    Customer_Gender VARCHAR(30),
    City VARCHAR(100),
    Area VARCHAR(100),
    Restaurant_ID VARCHAR(50),
    Restaurant_Name VARCHAR(150),
    Cuisine_Type VARCHAR(100),
    Order_Date DATE,
    Order_Time VARCHAR(30),
    Delivery_Time_Min DOUBLE,
    Distance_km DOUBLE,
    Order_Value DOUBLE,
    Discount_Applied DOUBLE,
    Final_Amount DOUBLE,
    Payment_Mode VARCHAR(50),
    Order_Status VARCHAR(50),
    Cancellation_Reason VARCHAR(150),
    Delivery_Partner_ID VARCHAR(50),
    Delivery_Rating DOUBLE,
    Restaurant_Rating DOUBLE,
    Order_Day VARCHAR(30),
    Peak_Hour VARCHAR(20),
    Profit_Margin DOUBLE,
    Order_Year INT,
    Order_Month INT,
    Order_Month_Name VARCHAR(30),
    Discount_Amount DOUBLE,
    Delivery_Category VARCHAR(30)
);
*/


-- =====================================================
-- PART 1: BASIC DATA VERIFICATION
-- =====================================================

-- 1. Total number of records

SELECT COUNT(*) AS total_records
FROM food_delivery;


-- 2. View sample records

SELECT * FROM food_delivery LIMIT 5;


-- 3. Duplicate Order IDs

SELECT COUNT(*) - COUNT(DISTINCT Order_ID) AS duplicate_order_ids
FROM food_delivery;


-- 4. Order status distribution

SELECT Order_Status, COUNT(*) AS total_orders
FROM food_delivery
GROUP BY Order_Status;


-- 5. Missing values in important columns

SELECT
    SUM(Order_ID IS NULL OR Order_ID = '') AS missing_order_id,
    SUM(Customer_ID IS NULL OR Customer_ID = '') AS missing_customer_id,
    SUM(Order_Status IS NULL OR Order_Status = '') AS missing_order_status
FROM food_delivery;


-- =====================================================
-- PART 2: CUSTOMER & ORDER ANALYSIS
-- =====================================================

-- 1. Identify Top-Spending Customers

SELECT
    Customer_ID,
    COUNT(Order_ID) AS Total_Orders,
    ROUND(SUM(Final_Amount), 2) AS Total_Spending,
    ROUND(AVG(Final_Amount), 2) AS Average_Order_Value
FROM food_delivery
WHERE Customer_ID IS NOT NULL
GROUP BY Customer_ID
ORDER BY Total_Spending DESC
LIMIT 10;


-- 2. Analyze Age Group vs Order Value

SELECT
    CASE
        WHEN Customer_Age BETWEEN 18 AND 25 THEN '18-25'
        WHEN Customer_Age BETWEEN 26 AND 35 THEN '26-35'
        WHEN Customer_Age BETWEEN 36 AND 45 THEN '36-45'
        WHEN Customer_Age BETWEEN 46 AND 55 THEN '46-55'
        WHEN Customer_Age BETWEEN 56 AND 65 THEN '56-65'
        ELSE 'Above 65'
    END AS Age_Group,
    COUNT(Order_ID) AS Total_Orders,
    ROUND(AVG(Order_Value), 2) AS Avg_Order_Value,
    ROUND(SUM(Final_Amount), 2) AS Total_Revenue
FROM food_delivery
WHERE Customer_Age BETWEEN 18 AND 100
GROUP BY Age_Group
ORDER BY MIN(Customer_Age);


-- 3. Weekend vs Weekday Order Patterns

SELECT
    CASE
        WHEN DAYOFWEEK(Order_Date) IN (1, 7)
        THEN 'Weekend'
        ELSE 'Weekday'
    END AS Day_Type,
    COUNT(Order_ID) AS Total_Orders,
    SUM(Order_Status = 'Delivered') AS Delivered_Orders,
    SUM(Order_Status = 'Cancelled') AS Cancelled_Orders,
    ROUND(AVG(Final_Amount), 2) AS Avg_Order_Value,
    ROUND(
        100.0 * SUM(Order_Status = 'Cancelled') /
        NULLIF(COUNT(Order_ID), 0),
        2
    ) AS Cancellation_Rate
FROM food_delivery
WHERE Order_Date IS NOT NULL
GROUP BY Day_Type
ORDER BY
    CASE
        WHEN Day_Type = 'Weekday' THEN 1
        WHEN Day_Type = 'Weekend' THEN 2
    END;


-- =====================================================
-- PART 3: REVENUE & PROFIT ANALYSIS
-- =====================================================

-- 4. Monthly Revenue Trends

SELECT
    YEAR(Order_Date) AS Order_Year,
    MONTH(Order_Date) AS Order_Month,
    MONTHNAME(Order_Date) AS Month_Name,
    COUNT(Order_ID) AS Total_Orders,
    ROUND(SUM(Final_Amount), 2) AS Monthly_Revenue,
    ROUND(AVG(Final_Amount), 2) AS Average_Order_Value
FROM food_delivery
WHERE Order_Date IS NOT NULL
GROUP BY
    YEAR(Order_Date),
    MONTH(Order_Date),
    MONTHNAME(Order_Date)
ORDER BY Order_Year, Order_Month;


-- 5. Impact of Discounts on Profit

SELECT
    CASE
        WHEN Discount_Applied = 0 THEN 'No Discount'
        WHEN Discount_Applied <= 50 THEN '1-50'
        WHEN Discount_Applied <= 100 THEN '51-100'
        WHEN Discount_Applied <= 200 THEN '101-200'
        ELSE 'Above 200'
    END AS Discount_Range,
    COUNT(Order_ID) AS Total_Orders,
    ROUND(AVG(Discount_Applied), 2) AS Avg_Discount,
    ROUND(AVG(Final_Amount), 2) AS Avg_Final_Amount,
    ROUND(AVG(Profit_Margin), 2) AS Avg_Profit_Margin,
    ROUND(SUM(Profit_Margin), 2) AS Total_Profit_Margin
FROM food_delivery
GROUP BY Discount_Range
ORDER BY MIN(Discount_Applied);


-- 6A. High-Revenue Cities

SELECT
    City,
    COUNT(Order_ID) AS Total_Orders,
    ROUND(SUM(Final_Amount), 2) AS Total_Revenue,
    ROUND(AVG(Final_Amount), 2) AS Average_Order_Value,
    ROUND(AVG(Profit_Margin), 2) AS Avg_Profit_Margin
FROM food_delivery
GROUP BY City
ORDER BY Total_Revenue DESC;


-- 6B. High-Revenue Cuisines

SELECT
    Cuisine_Type,
    COUNT(Order_ID) AS Total_Orders,
    ROUND(SUM(Final_Amount), 2) AS Total_Revenue,
    ROUND(AVG(Final_Amount), 2) AS Average_Order_Value,
    ROUND(AVG(Profit_Margin), 2) AS Avg_Profit_Margin
FROM food_delivery
GROUP BY Cuisine_Type
ORDER BY Total_Revenue DESC;


-- =====================================================
-- PART 4: DELIVERY PERFORMANCE
-- =====================================================

-- 7. Average Delivery Time by City

SELECT
    City,
    COUNT(Order_ID) AS Delivered_Orders,
    ROUND(AVG(Delivery_Time_Min), 2) AS Avg_Delivery_Time,
    ROUND(MIN(Delivery_Time_Min), 2) AS Min_Delivery_Time,
    ROUND(MAX(Delivery_Time_Min), 2) AS Max_Delivery_Time
FROM food_delivery
WHERE
    Order_Status = 'Delivered'
    AND Delivery_Time_Min IS NOT NULL
GROUP BY City
ORDER BY Avg_Delivery_Time DESC;


-- 8. Distance vs Delivery Delay Analysis
-- Delivery time is used as a proxy for delay.

SELECT
    CASE
        WHEN Distance_km <= 2 THEN '0-2 km'
        WHEN Distance_km <= 5 THEN '2-5 km'
        WHEN Distance_km <= 10 THEN '5-10 km'
        WHEN Distance_km <= 15 THEN '10-15 km'
        ELSE 'Above 15 km'
    END AS Distance_Range,
    COUNT(Order_ID) AS Delivered_Orders,
    ROUND(AVG(Distance_km), 2) AS Avg_Distance,
    ROUND(AVG(Delivery_Time_Min), 2) AS Avg_Delivery_Time
FROM food_delivery
WHERE
    Order_Status = 'Delivered'
    AND Distance_km IS NOT NULL
    AND Delivery_Time_Min IS NOT NULL
GROUP BY Distance_Range
ORDER BY MIN(Distance_km);


-- 9. Delivery Rating vs Delivery Time

SELECT
    Delivery_Rating,
    COUNT(Order_ID) AS Rated_Orders,
    ROUND(AVG(Delivery_Time_Min), 2) AS Avg_Delivery_Time,
    ROUND(AVG(Distance_km), 2) AS Avg_Distance
FROM food_delivery
WHERE
    Order_Status = 'Delivered'
    AND Delivery_Rating BETWEEN 1 AND 5
    AND Delivery_Time_Min IS NOT NULL
GROUP BY Delivery_Rating
ORDER BY Delivery_Rating;


-- =====================================================
-- PART 5: RESTAURANT PERFORMANCE
-- =====================================================

-- 10. Top-Rated Restaurants
-- Minimum 30 ratings used to avoid small sample sizes.

SELECT
    Restaurant_ID,
    MAX(Restaurant_Name) AS Restaurant_Name,
    COUNT(Restaurant_Rating) AS Total_Ratings,
    ROUND(AVG(Restaurant_Rating), 2) AS Avg_Restaurant_Rating,
    COUNT(Order_ID) AS Total_Orders
FROM food_delivery
WHERE Restaurant_Rating BETWEEN 1 AND 5
GROUP BY Restaurant_ID
HAVING COUNT(Restaurant_Rating) >= 30
ORDER BY
    Avg_Restaurant_Rating DESC,
    Total_Ratings DESC
LIMIT 10;


-- 11. Cancellation Rate by Restaurant

SELECT
    Restaurant_ID,
    MAX(Restaurant_Name) AS Restaurant_Name,
    COUNT(Order_ID) AS Total_Orders,
    SUM(Order_Status = 'Cancelled') AS Cancelled_Orders,
    SUM(Order_Status = 'Delivered') AS Delivered_Orders,
    ROUND(
        100.0 * SUM(Order_Status = 'Cancelled') /
        NULLIF(COUNT(Order_ID), 0),
        2
    ) AS Cancellation_Rate
FROM food_delivery
GROUP BY Restaurant_ID
HAVING COUNT(Order_ID) >= 30
ORDER BY Cancellation_Rate DESC
LIMIT 10;


-- 12. Cuisine-Wise Performance

SELECT
    Cuisine_Type,
    COUNT(Order_ID) AS Total_Orders,
    SUM(Order_Status = 'Delivered') AS Delivered_Orders,
    SUM(Order_Status = 'Cancelled') AS Cancelled_Orders,
    ROUND(
        100.0 * SUM(Order_Status = 'Cancelled') /
        NULLIF(COUNT(Order_ID), 0),
        2
    ) AS Cancellation_Rate,
    ROUND(SUM(Final_Amount), 2) AS Total_Revenue,
    ROUND(AVG(Restaurant_Rating), 2) AS Avg_Restaurant_Rating,
    ROUND(AVG(Delivery_Rating), 2) AS Avg_Delivery_Rating
FROM food_delivery
GROUP BY Cuisine_Type
ORDER BY Total_Revenue DESC;


-- =====================================================
-- PART 6: OPERATIONAL INSIGHTS
-- =====================================================

-- 13. Peak-Hour Demand Analysis

SELECT
    Peak_Hour,
    COUNT(Order_ID) AS Total_Orders,
    SUM(Order_Status = 'Delivered') AS Delivered_Orders,
    SUM(Order_Status = 'Cancelled') AS Cancelled_Orders,
    ROUND(AVG(Final_Amount), 2) AS Avg_Order_Value,
    ROUND(SUM(Final_Amount), 2) AS Total_Revenue
FROM food_delivery
GROUP BY Peak_Hour
ORDER BY Total_Orders DESC;


-- 14. Payment Mode Preferences

SELECT
    Payment_Mode,
    COUNT(Order_ID) AS Total_Orders,
    ROUND(
        100.0 * COUNT(Order_ID) /
        NULLIF((SELECT COUNT(*) FROM food_delivery), 0),
        2
    ) AS Usage_Percentage,
    ROUND(SUM(Final_Amount), 2) AS Total_Revenue
FROM food_delivery
GROUP BY Payment_Mode
ORDER BY Total_Orders DESC;


-- 15. Cancellation Reason Analysis

SELECT
    Cancellation_Reason,
    COUNT(Order_ID) AS Cancelled_Orders,
    ROUND(
        100.0 * COUNT(Order_ID) /
        NULLIF(
            (SELECT COUNT(*)
             FROM food_delivery
             WHERE Order_Status = 'Cancelled'),
            0
        ),
        2
    ) AS Cancellation_Percentage
FROM food_delivery
WHERE Order_Status = 'Cancelled'
GROUP BY Cancellation_Reason
ORDER BY Cancelled_Orders DESC;


-- =====================================================
-- PART 7: FINAL DATA QUALITY VERIFICATION
-- =====================================================

-- 1. Missing Values Verification

SELECT
    COUNT(*) AS Total_Rows,
    SUM(Customer_Age IS NULL) AS Missing_Customer_Age,
    SUM(Delivery_Time_Min IS NULL) AS Missing_Delivery_Time,
    SUM(Distance_km IS NULL) AS Missing_Distance,
    SUM(Order_Value IS NULL) AS Missing_Order_Value
FROM food_delivery;


-- 2. Duplicate Orders Verification

SELECT
    COUNT(*) AS Total_Rows,
    COUNT(DISTINCT Order_ID) AS Unique_Orders
FROM food_delivery;


-- 3. SQL Data Quality Verification

SELECT
    MIN(Order_Value) AS Minimum_Order_Value,
    MAX(Order_Value) AS Maximum_Order_Value,
    ROUND(AVG(Order_Value), 2) AS Average_Order_Value,
    MIN(Delivery_Time_Min) AS Minimum_Delivery_Time,
    MAX(Delivery_Time_Min) AS Maximum_Delivery_Time
FROM food_delivery;


-- 4. Table Structure Verification

DESCRIBE food_delivery;


-- =====================================================
-- END OF SQL ANALYSIS
-- =====================================================
