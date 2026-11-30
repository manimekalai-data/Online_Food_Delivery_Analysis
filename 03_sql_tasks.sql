USE online_food_delivery_db;

-- 1. Top spending customers
SELECT Customer_ID, SUM(Final_Amount) AS total_spend, COUNT(*) AS orders_count
FROM food_orders
GROUP BY Customer_ID
ORDER BY total_spend DESC
LIMIT 10;

-- 2. Age group vs average order value (requires Customer_Age_Group)
SELECT Customer_Age_Group, AVG(Order_Value) AS avg_order_value, COUNT(*) AS orders_count
FROM food_orders
GROUP BY Customer_Age_Group
ORDER BY avg_order_value DESC;

-- 3. Weekday vs weekend order pattern
SELECT Order_Day, COUNT(*) AS orders_count
FROM food_orders
GROUP BY Order_Day;

-- 4. Monthly revenue trend (Final_Amount used as revenue proxy)
SELECT Order_Year, Order_Month, Order_Month_Name,
       SUM(Final_Amount) AS revenue
FROM food_orders
GROUP BY Order_Year, Order_Month, Order_Month_Name
ORDER BY Order_Year, Order_Month;

-- 5. Discount impact on profit margin
SELECT
  CASE WHEN Discount_Applied = 0 THEN 'No discount'
       WHEN Discount_Applied <= 50 THEN 'Low discount'
       ELSE 'High discount' END AS discount_group,
  AVG(Profit_Margin) AS avg_profit_margin,
  AVG(Final_Amount) AS avg_final_amount,
  COUNT(*) AS orders_count
FROM food_orders
GROUP BY discount_group;

-- 6. Highest-revenue cities and cuisines
SELECT City, Cuisine_Type, SUM(Final_Amount) AS revenue, COUNT(*) AS orders_count
FROM food_orders
GROUP BY City, Cuisine_Type
ORDER BY revenue DESC
LIMIT 10;

-- 7. Average delivery time by city (delivered orders only)
SELECT City, AVG(Delivery_Time_Min) AS avg_delivery_minutes, COUNT(*) AS delivered_orders
FROM food_orders
WHERE Order_Status = 'Delivered'
GROUP BY City
ORDER BY avg_delivery_minutes DESC;

-- 8. Distance vs delivery time
SELECT ROUND(Distance_km, 0) AS distance_band,
       AVG(Delivery_Time_Min) AS avg_delivery_minutes,
       COUNT(*) AS orders_count
FROM food_orders
WHERE Order_Status = 'Delivered'
GROUP BY ROUND(Distance_km, 0)
ORDER BY distance_band;

-- 9. Delivery rating vs delivery time
SELECT Delivery_Rating, AVG(Delivery_Time_Min) AS avg_delivery_minutes, COUNT(*) AS orders_count
FROM food_orders
WHERE Order_Status = 'Delivered'
GROUP BY Delivery_Rating
ORDER BY Delivery_Rating;

-- 10. Top-rated restaurants (minimum 20 rated orders)
SELECT Restaurant_ID, Restaurant_Name,
       AVG(Restaurant_Rating) AS avg_rating, COUNT(*) AS rated_orders
FROM food_orders
WHERE Restaurant_Rating BETWEEN 1 AND 5
GROUP BY Restaurant_ID, Restaurant_Name
HAVING COUNT(*) >= 20
ORDER BY avg_rating DESC
LIMIT 10;

-- 11. Cancellation rate by restaurant
SELECT Restaurant_ID, Restaurant_Name,
       SUM(CASE WHEN Order_Status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
       COUNT(*) AS total_orders,
       100.0 * SUM(CASE WHEN Order_Status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*) AS cancellation_pct
FROM food_orders
GROUP BY Restaurant_ID, Restaurant_Name
ORDER BY cancellation_pct DESC
LIMIT 10;

-- 12. Cuisine-wise performance
SELECT Cuisine_Type, COUNT(*) AS orders_count,
       AVG(Restaurant_Rating) AS avg_restaurant_rating,
       AVG(Final_Amount) AS avg_final_amount
FROM food_orders
GROUP BY Cuisine_Type
ORDER BY orders_count DESC;

-- 13. Peak-hour demand
SELECT Peak_Hour, COUNT(*) AS orders_count,
       AVG(Delivery_Time_Min) AS avg_delivery_minutes
FROM food_orders
GROUP BY Peak_Hour;

-- 14. Payment mode preferences
SELECT Payment_Mode, COUNT(*) AS orders_count,
       100.0 * COUNT(*) / (SELECT COUNT(*) FROM food_orders) AS order_pct
FROM food_orders
GROUP BY Payment_Mode
ORDER BY orders_count DESC;

-- 15. Cancellation reasons
SELECT Cancellation_Reason, COUNT(*) AS cancelled_orders
FROM food_orders
WHERE Order_Status = 'Cancelled'
GROUP BY Cancellation_Reason
ORDER BY cancelled_orders DESC;
