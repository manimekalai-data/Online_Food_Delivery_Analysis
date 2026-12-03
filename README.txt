# Online Food Delivery Analysis: Data-Driven Business Insights

## 1. Project Overview

This project analyzes 100,000 online food delivery transactions to understand customer behavior, revenue trends, delivery performance, restaurant performance, order cancellations, and business patterns.

The project uses Python, Pandas, NumPy, MySQL, SQL, and Power BI to clean, analyze, and visualize the dataset and generate actionable business insights.

## 2. Project Objectives

- Clean and preprocess the food delivery dataset.
- Handle missing values, duplicates, inconsistencies, and outliers.
- Perform Exploratory Data Analysis (EDA).
- Create analytical features for business analysis.
- Store the cleaned dataset in MySQL.
- Perform business-focused SQL analysis.
- Build an interactive Power BI dashboard.
- Identify business patterns and provide data-driven insights.

## 3. Dataset Description

- Dataset: Online Food Delivery Analysis
- Total Records: 100,000 orders
- Original Features: 25
- Cleaned Dataset: 30 columns

The dataset contains customer details, order information, restaurant attributes, delivery performance, payment information, and financial metrics.

## 4. Tools & Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- MySQL
- MySQL Workbench
- Power BI
- Jupyter Notebook
- Google Colab

## 5. Project Workflow

1. Data Collection
2. Data Understanding
3. Data Cleaning and Preprocessing
4. Exploratory Data Analysis (EDA)
5. Outlier Analysis and Treatment
6. Feature Engineering
7. MySQL Database Integration
8. SQL Business Analysis
9. Power BI Dashboard Development
10. Business Insights and Recommendations

## 6. Data Cleaning and Feature Engineering

The dataset was processed to handle missing values, duplicate records, invalid values, data inconsistencies, and selected outliers.

Additional analytical features include:

- Order Year
- Order Month
- Order Month Name
- Order Day
- Peak Hour
- Discount Amount
- Delivery Category

The final cleaned dataset contains 100,000 records and 30 columns.

## 7. Exploratory Data Analysis (EDA)

EDA was performed to identify patterns and relationships in the dataset, including:

- Order value and delivery time distributions
- City-wise and cuisine-wise order analysis
- Weekday and weekend order patterns
- Delivery distance analysis
- Cancellation reasons
- Numerical feature relationships

## 8. MySQL Database Integration

The cleaned dataset was stored in MySQL.

Database: `online_food_delivery_db`

Table: `food_delivery`

SQL queries were used to analyze customer behavior, revenue trends, delivery performance, order patterns, cancellation trends, and restaurant performance.

## 9. SQL Business Analysis

The project includes business-focused SQL analysis covering:

- Top-spending customers
- Age group and order value analysis
- Weekday versus weekend orders
- Monthly revenue trends
- Discount analysis
- City-wise and cuisine-wise revenue
- Delivery time and distance analysis
- Restaurant ratings
- Cancellation rates and reasons
- Peak-hour demand
- Payment mode preferences

Detailed findings and business recommendations are documented in `SQL_Insights.md`.

## 10. Power BI Dashboard

An interactive Power BI dashboard was developed to present key business metrics and trends.

The report contains six pages, including five analytical dashboard pages and one KPI dashboard.

Key Performance Indicators (KPIs):

- Total Orders
- Total Revenue
- Average Order Value
- Average Delivery Time (Minutes)
- Cancellation Rate
- Average Delivery Rating
- Average Profit Margin Percentage

Interactive slicers allow analysis by:

- City
- Cuisine Type
- Order Date
- Order Status

The dashboard supports interactive exploration of customer, order, revenue, delivery, restaurant, and business performance.

## 11. Business Insights

The analysis focuses on identifying patterns in:

- Customer ordering behavior
- Revenue and monthly order trends
- City-wise and cuisine-wise performance
- Delivery performance
- Order cancellation patterns
- Restaurant performance
- Payment preferences

These findings help identify business patterns and support data-driven decision-making.

## 12. Project Structure

```text
Online_Food_Delivery_Analysis/
│
├── EDA/
├── Outputs/
├── Raw_Data/
│
├── .gitignore
├── 01_prepare_data.py
├── load_mysql.py
├── SQL_Tasks.sql
├── dashboard.py
├── SQL_Insights.md
├── Final_Cleaned_Online_Food_Delivery_Fixed.csv
├── Online_Food_Delivery_Analysis.ipynb
├── Power BI.pbix.pbix
├── README.txt
└── requirements.txt
```

Note: The `.venv` folder, Python cache files, and environment variables are excluded from GitHub.

## 13. Project Deliverables

- Python source code for data preparation
- Cleaned dataset
- EDA notebook and reports
- MySQL database and SQL analytical queries
- SQL business insights
- Interactive Power BI dashboard
- Project documentation

## 14. Conclusion

This project demonstrates the application of Python data preprocessing, exploratory data analysis, SQL analytics, MySQL database integration, and Power BI visualization to a real-world online food delivery dataset.

The analysis provides business-focused insights into customer behavior, revenue, delivery operations, restaurant performance, and cancellations to support informed business decisions.