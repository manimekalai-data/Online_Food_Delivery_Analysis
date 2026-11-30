from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
DATA_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)

# Put the downloaded CSV inside data/ and change this name if needed.
CSV_PATH = DATA_DIR / "ONINE_FOOD_DELIVERY_ANALYSIS (1).csv"
if not CSV_PATH.exists():
    csv_files = list(DATA_DIR.glob("*.csv"))
    if len(csv_files) == 1:
        CSV_PATH = csv_files[0]
    else:
        raise FileNotFoundError(
            f"Put your dataset CSV inside: {DATA_DIR}\n"
            "Keep only one input CSV there, or update CSV_PATH in this file."
        )

df_original = pd.read_csv(CSV_PATH)
df = df_original.copy()

# Make common dataset naming variations consistent.
rename_map = {
    "Gender": "Customer_Gender",
    "Cuisine": "Cuisine_Type",
    "Delivery_Time": "Delivery_Time_Min",
    "Distance": "Distance_km",
    "Discount": "Discount_Applied",
    "Restaurant_Rating": "Restaurant_Rating",
    "Delivery_Rating": "Delivery_Rating",
}
df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns and v not in df.columns}, inplace=True)

# STEP 1: Data understanding
print("\nSTEP 1 — DATA UNDERSTANDING")
print("Input file:", CSV_PATH.name)
print("Shape:", df.shape)
print("\nColumns:\n", df.columns.tolist())
print("\nData types:\n", df.dtypes)
print("\nMissing values:\n", df.isna().sum().sort_values(ascending=False))
print("\nDuplicate rows:", df.duplicated().sum())
print("\nSample:\n", df.head())

df_original.to_csv(OUT_DIR / "Original_Backup.csv", index=False)

# STEP 2: EDA before cleaning
eda = df.describe(include="all").transpose()
eda.to_csv(OUT_DIR / "eda_summary_before_cleaning.csv")

numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
if numeric_cols:
    df[numeric_cols].hist(figsize=(14, 10), bins=30)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "numeric_distributions_before.png", dpi=150)
    plt.close()

# Outlier report using IQR. This detects; it does NOT automatically delete.
outlier_rows = []
for col in numeric_cols:
    series = pd.to_numeric(df[col], errors="coerce").dropna()
    if len(series) < 4:
        continue
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    count = int(((series < low) | (series > high)).sum())
    outlier_rows.append([col, q1, q3, low, high, count])
pd.DataFrame(outlier_rows, columns=[
    "column", "Q1", "Q3", "lower_bound", "upper_bound", "outlier_count"
]).to_csv(OUT_DIR / "outlier_report_before.csv", index=False)

# STEP 3: Standardize text values and types
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].astype("string").str.strip()
    df[col] = df[col].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA, "NULL": pd.NA})

if "Order_ID" in df.columns:
    df["Order_ID"] = df["Order_ID"].astype("string")
if "Order_Date" in df.columns:
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce", dayfirst=False)
if "Order_Time" in df.columns:
    # Treat midnight placeholders as missing only if this dataset uses them as missing markers.
    time_text = df["Order_Time"].astype("string").str.strip()
    df.loc[time_text.isin(["0:00", "00:00", "00:00:00"]), "Order_Time"] = pd.NA

numeric_expected = [
    "Customer_Age", "Delivery_Time_Min", "Distance_km", "Order_Value",
    "Discount_Applied", "Final_Amount", "Delivery_Rating",
    "Restaurant_Rating", "Profit_Margin"
]
for col in numeric_expected:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Normalize categorical values
for col in ["Order_Status", "Customer_Gender", "Gender", "Payment_Mode",
            "Cuisine_Type", "Order_Day", "City", "Area"]:
    if col in df.columns:
        df[col] = df[col].astype("string").str.strip()

if "Order_Status" in df.columns:
    df["Order_Status"] = df["Order_Status"].str.title()
if "Order_Day" in df.columns:
    df["Order_Day"] = df["Order_Day"].str.title()
if "Customer_Gender" in df.columns:
    df["Customer_Gender"] = df["Customer_Gender"].str.title()

# Remove exact duplicate rows. Keep Order_ID duplicates as a report for review.
duplicates_before = int(df.duplicated().sum())
df = df.drop_duplicates().copy()
if "Order_ID" in df.columns:
    duplicate_ids = int(df["Order_ID"].duplicated().sum())
    print("\nDuplicate Order_ID values (review separately):", duplicate_ids)
print("Exact duplicate rows removed:", duplicates_before)

# Correct impossible values to missing rather than inventing a value.
valid_ranges = {
    "Customer_Age": (1, 100),
    "Delivery_Time_Min": (1, 600),
    "Distance_km": (0, 300),
    "Order_Value": (0, None),
    "Discount_Applied": (0, None),
    "Final_Amount": (0, None),
    "Delivery_Rating": (1, 5),
    "Restaurant_Rating": (1, 5),
}
for col, (low, high) in valid_ranges.items():
    if col in df.columns:
        bad = df[col] < low
        if high is not None:
            bad = bad | (df[col] > high)
        df.loc[bad, col] = np.nan

# Keep missing delivery values for cancelled orders: they are often not applicable.
status = df["Order_Status"] if "Order_Status" in df.columns else pd.Series("", index=df.index)
cancelled = status.astype("string").str.lower().eq("cancelled")

# Rebuild Final_Amount only when both required inputs are present.
if {"Order_Value", "Discount_Applied", "Final_Amount"}.issubset(df.columns):
    can_calculate = df["Order_Value"].notna() & df["Discount_Applied"].notna()
    calculated = (df["Order_Value"] - df["Discount_Applied"]).clip(lower=0)
    # Replace final amount only when missing; do not silently overwrite existing business values.
    df.loc[df["Final_Amount"].isna() & can_calculate, "Final_Amount"] = calculated

# Missing-value handling: categorical mode; numeric median only for fields where it makes sense.
# Do NOT median-impute delivery time/rating for cancelled orders.
categorical_cols = [
    "Customer_Gender", "Gender", "City", "Area", "Restaurant_Name",
    "Cuisine_Type", "Payment_Mode", "Order_Day", "Peak_Hour"
]
for col in categorical_cols:
    if col in df.columns and df[col].isna().any():
        mode = df[col].mode(dropna=True)
        if not mode.empty:
            df[col] = df[col].fillna(mode.iloc[0])

for col in ["Customer_Age", "Distance_km", "Order_Value", "Discount_Applied"]:
    if col in df.columns and df[col].isna().any():
        med = df[col].median()
        if pd.notna(med):
            df[col] = df[col].fillna(med)

if "Cancellation_Reason" in df.columns:
    df.loc[~cancelled & df["Cancellation_Reason"].isna(), "Cancellation_Reason"] = "Not Cancelled"
    df.loc[cancelled & df["Cancellation_Reason"].isna(), "Cancellation_Reason"] = "Unknown"

# Ratings and delivery time are only meaningful when the order was delivered.
if "Order_Status" in df.columns:
    if "Delivery_Time_Min" in df.columns:
        df.loc[cancelled, "Delivery_Time_Min"] = np.nan
    if "Delivery_Rating" in df.columns:
        df.loc[cancelled, "Delivery_Rating"] = np.nan

# Outlier treatment: cap only clearly continuous measures, preserve row count.
# Do not cap IDs, ratings, or categorical/boolean columns.
for col in ["Delivery_Time_Min", "Distance_km", "Order_Value", "Discount_Applied"]:
    if col in df.columns:
        s = df[col].dropna()
        if len(s) >= 4:
            q1, q3 = s.quantile([0.25, 0.75])
            iqr = q3 - q1
            low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            df[col] = df[col].clip(lower=max(0, low), upper=high)

# STEP 4: Feature engineering
if "Order_Date" in df.columns:
    df["Order_Year"] = df["Order_Date"].dt.year
    df["Order_Month"] = df["Order_Date"].dt.month
    df["Order_Month_Name"] = df["Order_Date"].dt.month_name()
    if "Order_Day" not in df.columns:
        df["Order_Day"] = np.where(df["Order_Date"].dt.dayofweek >= 5, "Weekend", "Weekday")
    if "Customer_Age" in df.columns:
        df["Customer_Age_Group"] = pd.cut(
            df["Customer_Age"], bins=[0, 18, 25, 35, 50, 100],
            labels=["Under 18", "18-25", "26-35", "36-50", "Above 50"],
            include_lowest=True
        )

if "Order_Time" in df.columns:
    parsed_time = pd.to_datetime(df["Order_Time"], format="mixed", errors="coerce")
    if "Peak_Hour" not in df.columns:
        hour = parsed_time.dt.hour
        df["Peak_Hour"] = hour.isin([7, 8, 9, 12, 13, 19, 20, 21]).astype("boolean")
    df["Order_Hour"] = parsed_time.dt.hour

if "Order_Status" in df.columns and "Delivery_Time_Min" in df.columns:
    df["Delivery_Category"] = pd.cut(
        df["Delivery_Time_Min"], bins=[0, 30, 45, 60, np.inf],
        labels=["Fast (<=30 min)", "Normal (31-45 min)", "Delayed (46-60 min)", "Very Delayed (>60 min)"]
    )

if {"Order_Value", "Discount_Applied"}.issubset(df.columns):
    df["Discount_Amount"] = df["Discount_Applied"]
    df["Discount_Percentage"] = np.where(
        df["Order_Value"] > 0,
        (df["Discount_Applied"] / df["Order_Value"]) * 100,
        np.nan
    )

# If Profit_Margin is a percentage already, keep it. If the dataset defines it differently,
# verify the business formula before recalculating it.
# STEP 5: Final validation and exports
print("\nSTEP 5 — FINAL VALIDATION")
print("Final shape:", df.shape)
print("Exact duplicates:", df.duplicated().sum())
print("\nRemaining missing values:\n", df.isna().sum().sort_values(ascending=False).head(20))
df.to_csv(OUT_DIR / "Final_Cleaned_Online_Food_Delivery.csv", index=False)
df.isna().sum().rename("missing_count").to_csv(OUT_DIR / "final_missing_report.csv")
df.describe(include="all").transpose().to_csv(OUT_DIR / "eda_summary_after_cleaning.csv")

# Simple EDA charts after cleaning
if "Order_Status" in df.columns:
    df["Order_Status"].value_counts(dropna=False).plot(kind="bar", title="Orders by Status")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "orders_by_status.png", dpi=150)
    plt.close()

if {"City", "Order_ID"}.issubset(df.columns):
    df.groupby("City")["Order_ID"].count().sort_values(ascending=False).head(10).plot(
        kind="bar", title="Top 10 Cities by Order Count"
    )
    plt.tight_layout()
    plt.savefig(OUT_DIR / "top_cities_orders.png", dpi=150)
    plt.close()

print("\nDONE. Cleaned file and reports saved in:", OUT_DIR)
print("Important: check final_missing_report.csv. Some missing delivery fields are intentionally retained when not applicable.")
