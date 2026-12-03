# Online Food Delivery Analysis
## SQL Insights and Business Findings

### 1. Project Overview
This project analyses 100,000 online food delivery records using MySQL to understand customer behaviour, revenue patterns, restaurant performance, delivery operations and order cancellations.

### 2. Dataset Verification
- Total records: 100,000
- Unique Order IDs: 100,000
- Duplicate Order IDs: 0
- Missing values in Customer_Age, Delivery_Time_Min, Distance_km and Order_Value: 0
- Order status: 84,964 Delivered and 15,036 Cancelled
- Overall cancellation rate: 15.04%

### 3. Customer Insights
- The 36–45 age group contributes the highest number of orders (61,715).
- The 26–35 age group has the highest average order value (1,806.89).
- Customer CUST5267 is the highest-spending customer in the analysed results, with total spending of 51,987 across 20 orders.

### 4. Order Pattern Insights
- Weekdays account for 71,632 orders, compared with 28,368 on weekends.
- The cancellation rates are very similar: 15.04% on weekdays and 15.01% on weekends.
- This indicates that the cancellation rate does not differ significantly between weekdays and weekends in this dataset.

### 5. Revenue Insights
- July 2024 recorded the highest monthly revenue (16,488,583).
- February 2024 recorded the lowest monthly revenue (13,505,082).
- Hyderabad generated the highest city-wise revenue (57,469,304).
- Indian cuisine generated the highest cuisine-wise revenue (57,858,602).

### 6. Discount Insights
- The 1–50 discount range contains the highest number of orders (49,974).
- The average final amount decreases across several higher discount ranges.
- The 101–200 discount range shows an average final amount of zero. This result should be checked before making a business conclusion.
- Profit_Margin is approximately 0.15 across the analysed groups, so this column does not show meaningful variation in the current results.

### 7. Delivery Performance Insights
- Average delivery time across cities is approximately 124–126 minutes.
- The above-15-km distance category contains 28,206 delivered orders and has an average delivery time of 125.59 minutes.
- The 10–15-km category contains only 7 orders, so its average should not be treated as a strong general pattern.
- Average delivery time is broadly similar across delivery-rating groups. This analysis alone does not establish that delivery time causes a particular rating.

### 8. Restaurant and Cuisine Insights
- The highest average restaurant rating in the top-rated results is 4.18, based on at least 30 ratings.
- Indian cuisine has the highest revenue and the highest order volume.
- Cuisine-wise cancellation rates range from 14.76% to 15.18%.

### 9. Cancellation Insights
- The overall cancellation rate is 15.04%.
- Unknown is the most frequently recorded cancellation reason (6,005 cancellations; 39.94% of cancellations).
- Late Delivery accounts for 3,059 cancellations (20.34%).
- Customer Cancelled accounts for 2,993 cancellations (19.91%).
- Restaurant Issue accounts for 2,979 cancellations (19.81%).

### 10. Payment Mode Insights
- Card is the most frequently used payment mode, accounting for 40,005 orders (40.01%).
- Wallet accounts for 20.09%, COD for 19.98%, and UPI for 19.93%.

### 11. Business Recommendations
1. Investigate the high number of cancellations recorded with an Unknown reason.
2. Review delivery operations and identify opportunities to reduce the average delivery time.
3. Study the reasons behind the strong revenue contribution from Hyderabad and Indian cuisine.
4. Review discount rules and validate the zero average final amount in the 101–200 discount range.
5. Continue monitoring cancellation rates across weekdays, weekends, cities and cuisines.
6. Encourage customers to provide clear cancellation reasons to improve operational analysis.

### 12. Conclusion
The SQL analysis identifies customer segments, high-revenue locations and cuisines, payment preferences, delivery patterns and cancellation trends. These findings can support business decisions and guide the design of the Streamlit and Power BI dashboards.

**Note:** Revenue values are based on the `Final_Amount` column. Delivery time is analysed as recorded delivery duration, not as a measured delay against a promised delivery time. Profitability conclusions require validation of the `Profit_Margin` calculation.
