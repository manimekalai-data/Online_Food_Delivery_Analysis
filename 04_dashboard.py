from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Online Food Delivery Analysis", layout="wide")
st.title("Online Food Delivery Analysis")
st.caption("Customer • Revenue • Restaurant • Delivery • Operations")

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "outputs" / "Final_Cleaned_Online_Food_Delivery.csv"
if not CSV_PATH.exists():
    st.error("Run 01_prepare_data.py first. The cleaned CSV should be in outputs/.")
    st.stop()

df = pd.read_csv(CSV_PATH)
for col in ["Order_Date"]:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

# Filters
with st.sidebar:
    st.header("Filters")
    if "City" in df.columns:
        cities = sorted(df["City"].dropna().astype(str).unique())
        chosen_cities = st.multiselect("City", cities, default=cities)
        if chosen_cities:
            df = df[df["City"].astype(str).isin(chosen_cities)]
    if "Cuisine_Type" in df.columns:
        cuisines = sorted(df["Cuisine_Type"].dropna().astype(str).unique())
        chosen_cuisines = st.multiselect("Cuisine", cuisines, default=cuisines)
        if chosen_cuisines:
            df = df[df["Cuisine_Type"].astype(str).isin(chosen_cuisines)]
    if "Order_Status" in df.columns:
        statuses = sorted(df["Order_Status"].dropna().astype(str).unique())
        chosen_status = st.multiselect("Order status", statuses, default=statuses)
        if chosen_status:
            df = df[df["Order_Status"].astype(str).isin(chosen_status)]
    if "Order_Date" in df.columns and df["Order_Date"].notna().any():
        valid_dates = df["Order_Date"].dropna()
        date_range = st.date_input("Order date range", value=(valid_dates.min().date(), valid_dates.max().date()))
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]) + pd.Timedelta(days=1)
            df = df[(df["Order_Date"] >= start) & (df["Order_Date"] < end)]

def numeric_mean(col):
    return pd.to_numeric(df[col], errors="coerce").mean() if col in df.columns else float("nan")

def numeric_sum(col):
    return pd.to_numeric(df[col], errors="coerce").sum() if col in df.columns else 0

total_orders = len(df)
revenue = numeric_sum("Final_Amount")
avg_order = numeric_mean("Final_Amount")
delivered = df[df["Order_Status"].astype(str).str.lower().eq("delivered")] if "Order_Status" in df.columns else df.iloc[0:0]
cancelled = df[df["Order_Status"].astype(str).str.lower().eq("cancelled")] if "Order_Status" in df.columns else df.iloc[0:0]
cancel_rate = 100 * len(cancelled) / total_orders if total_orders else 0
avg_delivery = pd.to_numeric(delivered.get("Delivery_Time_Min", pd.Series(dtype=float)), errors="coerce").mean()
avg_rating = pd.to_numeric(delivered.get("Delivery_Rating", pd.Series(dtype=float)), errors="coerce").mean()
avg_margin = numeric_mean("Profit_Margin")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Orders", f"{total_orders:,}")
k2.metric("Total Final Amount", f"{revenue:,.2f}")
k3.metric("Average Order Amount", f"{avg_order:,.2f}" if pd.notna(avg_order) else "N/A")
k4.metric("Cancellation Rate", f"{cancel_rate:.2f}%")
k5, k6, k7 = st.columns(3)
k5.metric("Avg Delivery Time (delivered)", f"{avg_delivery:.1f} min" if pd.notna(avg_delivery) else "N/A")
k6.metric("Avg Delivery Rating", f"{avg_rating:.2f}" if pd.notna(avg_rating) else "N/A")
k7.metric("Avg Profit Margin", f"{avg_margin:.2f}" if pd.notna(avg_margin) else "N/A")

left, right = st.columns(2)
if "City" in df.columns:
    city_data = df.groupby("City", dropna=False).size().reset_index(name="Orders").sort_values("Orders", ascending=False).head(10)
    left.plotly_chart(px.bar(city_data, x="City", y="Orders", title="Top 10 Cities by Orders"), use_container_width=True)
if {"Order_Month_Name", "Final_Amount"}.issubset(df.columns):
    monthly = df.groupby(["Order_Year", "Order_Month", "Order_Month_Name"], dropna=False)["Final_Amount"].sum().reset_index()
    monthly = monthly.sort_values(["Order_Year", "Order_Month"])
    right.plotly_chart(px.line(monthly, x="Order_Month_Name", y="Final_Amount", color="Order_Year", markers=True, title="Monthly Revenue Trend"), use_container_width=True)

left, right = st.columns(2)
if "Cuisine_Type" in df.columns:
    cuisine_data = df.groupby("Cuisine_Type", dropna=False).size().reset_index(name="Orders").sort_values("Orders", ascending=False)
    left.plotly_chart(px.bar(cuisine_data, x="Cuisine_Type", y="Orders", title="Orders by Cuisine"), use_container_width=True)
if "Order_Status" in df.columns:
    status_data = df["Order_Status"].value_counts(dropna=False).rename_axis("Order_Status").reset_index(name="Orders")
    right.plotly_chart(px.pie(status_data, names="Order_Status", values="Orders", title="Order Status Share"), use_container_width=True)

left, right = st.columns(2)
if {"City", "Delivery_Time_Min", "Order_Status"}.issubset(df.columns):
    delivery = df[df["Order_Status"].astype(str).str.lower().eq("delivered")].groupby("City")["Delivery_Time_Min"].mean().reset_index()
    delivery = delivery.sort_values("Delivery_Time_Min", ascending=False).head(10)
    left.plotly_chart(px.bar(delivery, x="City", y="Delivery_Time_Min", title="Average Delivery Time by City"), use_container_width=True)
if "Cancellation_Reason" in df.columns:
    reasons = df[df.get("Order_Status", pd.Series("", index=df.index)).astype(str).str.lower().eq("cancelled")]
    reasons = reasons["Cancellation_Reason"].value_counts().rename_axis("Cancellation_Reason").reset_index(name="Orders")
    right.plotly_chart(px.bar(reasons, x="Cancellation_Reason", y="Orders", title="Cancellation Reasons"), use_container_width=True)

st.subheader("Filtered data preview")
st.dataframe(df.head(1000), use_container_width=True)
st.download_button("Download filtered CSV", data=df.to_csv(index=False).encode("utf-8"), file_name="filtered_food_delivery.csv", mime="text/csv")
