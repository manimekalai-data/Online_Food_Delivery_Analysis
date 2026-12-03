
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Online Food Delivery Analysis",
    page_icon="🍔",
    layout="wide"
)

st.title("Online Food Delivery Analysis")
st.caption("Customer • Revenue • Restaurant • Delivery • Operations")

# --------------------------------------------------
# LOAD CLEANED DATA
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent

CSV_PATH = (
    ROOT
    / "01_Prepared_Data"
    / "Final_Cleaned_Online_Food_Delivery_Fixed.csv"
)

if not CSV_PATH.exists():
    st.error(
        "Cleaned CSV file not found. "
        "Please check 01_Prepared_Data folder."
    )
    st.stop()

@st.cache_data
def load_data(file_path):
    data = pd.read_csv(file_path)

    if "Order_Date" in data.columns:
        data["Order_Date"] = pd.to_datetime(
            data["Order_Date"], errors="coerce"
        )

    return data

df = load_data(str(CSV_PATH))

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

filtered_df = df.copy()

with st.sidebar:
    st.header("Dashboard Filters")

    if "City" in filtered_df.columns:
        cities = sorted(
            filtered_df["City"].dropna().astype(str).unique()
        )

        selected_cities = st.multiselect(
            "Select City",
            cities,
            default=cities
        )

        filtered_df = filtered_df[
            filtered_df["City"].astype(str).isin(selected_cities)
        ]

    if "Cuisine_Type" in filtered_df.columns:
        cuisines = sorted(
            filtered_df["Cuisine_Type"].dropna().astype(str).unique()
        )

        selected_cuisines = st.multiselect(
            "Select Cuisine",
            cuisines,
            default=cuisines
        )

        filtered_df = filtered_df[
            filtered_df["Cuisine_Type"].astype(str).isin(selected_cuisines)
        ]

    if "Order_Status" in filtered_df.columns:
        statuses = sorted(
            filtered_df["Order_Status"].dropna().astype(str).unique()
        )

        selected_status = st.multiselect(
            "Select Order Status",
            statuses,
            default=statuses
        )

        filtered_df = filtered_df[
            filtered_df["Order_Status"].astype(str).isin(selected_status)
        ]

    if (
        "Order_Date" in filtered_df.columns
        and filtered_df["Order_Date"].notna().any()
    ):
        valid_dates = filtered_df["Order_Date"].dropna()

        date_range = st.date_input(
            "Select Order Date Range",
            value=(
                valid_dates.min().date(),
                valid_dates.max().date()
            )
        )

        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            start_date = pd.Timestamp(date_range[0])
            end_date = (
                pd.Timestamp(date_range[1])
                + pd.Timedelta(days=1)
            )

            filtered_df = filtered_df[
                (filtered_df["Order_Date"] >= start_date)
                & (filtered_df["Order_Date"] < end_date)
            ]

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def numeric_mean(data, column):
    if column not in data.columns:
        return float("nan")

    return pd.to_numeric(
        data[column], errors="coerce"
    ).mean()


def numeric_sum(data, column):
    if column not in data.columns:
        return 0

    return pd.to_numeric(
        data[column], errors="coerce"
    ).sum()


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

total_orders = len(filtered_df)

total_amount = numeric_sum(filtered_df, "Final_Amount")

average_order = numeric_mean(
    filtered_df, "Final_Amount"
)

if "Order_Status" in filtered_df.columns:
    delivered = filtered_df[
        filtered_df["Order_Status"].astype(str).str.lower() == "delivered"
    ]

    cancelled = filtered_df[
        filtered_df["Order_Status"].astype(str).str.lower() == "cancelled"
    ]
else:
    delivered = filtered_df.iloc[0:0]
    cancelled = filtered_df.iloc[0:0]

cancellation_rate = (
    len(cancelled) / total_orders * 100
    if total_orders > 0 else 0
)

average_delivery = numeric_mean(
    delivered, "Delivery_Time_Min"
)

average_rating = numeric_mean(
    delivered, "Delivery_Rating"
)

average_margin = numeric_mean(
    filtered_df, "Profit_Margin"
)

st.subheader("Key Performance Indicators")

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Orders", f"{total_orders:,}")

k2.metric("Total Final Amount", f"{total_amount:,.2f}")

k3.metric(
    "Average Order Amount",
    f"{average_order:,.2f}"
    if pd.notna(average_order) else "N/A"
)

k4.metric(
    "Cancellation Rate",
    f"{cancellation_rate:.2f}%"
)

k5, k6, k7 = st.columns(3)

k5.metric(
    "Average Delivery Time",
    f"{average_delivery:.1f} min"
    if pd.notna(average_delivery) else "N/A"
)

k6.metric(
    "Average Delivery Rating",
    f"{average_rating:.2f}"
    if pd.notna(average_rating) else "N/A"
)

k7.metric(
    "Average Profit Margin",
    f"{average_margin * 100:.2f}%"
    if pd.notna(average_margin) else "N/A"
)

st.divider()

# --------------------------------------------------
# CHART 1: TOP CITIES BY ORDERS
# --------------------------------------------------

st.subheader("Customer and Order Analysis")

left, right = st.columns(2)

if "City" in filtered_df.columns:
    city_data = (
        filtered_df.groupby("City")
        .size()
        .reset_index(name="Total_Orders")
        .sort_values("Total_Orders", ascending=False)
        .head(10)
    )

    left.plotly_chart(
        px.bar(
            city_data,
            x="City",
            y="Total_Orders",
            title="Top 10 Cities by Orders"
        ),
        use_container_width=True
    )

# --------------------------------------------------
# CHART 2: MONTHLY REVENUE
# --------------------------------------------------

if (
    {"Order_Year", "Order_Month", "Order_Month_Name", "Final_Amount"}
    .issubset(filtered_df.columns)
):
    monthly_data = (
        filtered_df.groupby(
            ["Order_Year", "Order_Month", "Order_Month_Name"]
        )["Final_Amount"]
        .sum()
        .reset_index()
        .sort_values(["Order_Year", "Order_Month"])
    )

    right.plotly_chart(
        px.line(
            monthly_data,
            x="Order_Month_Name",
            y="Final_Amount",
            color="Order_Year",
            markers=True,
            title="Monthly Revenue Trend"
        ),
        use_container_width=True
    )

# --------------------------------------------------
# CHART 3: CUISINE ANALYSIS
# --------------------------------------------------

st.subheader("Revenue and Cuisine Analysis")

left, right = st.columns(2)

if "Cuisine_Type" in filtered_df.columns:
    cuisine_data = (
        filtered_df.groupby("Cuisine_Type")
        .size()
        .reset_index(name="Total_Orders")
        .sort_values("Total_Orders", ascending=False)
    )

    left.plotly_chart(
        px.bar(
            cuisine_data,
            x="Cuisine_Type",
            y="Total_Orders",
            title="Orders by Cuisine"
        ),
        use_container_width=True
    )

# --------------------------------------------------
# CHART 4: ORDER STATUS
# --------------------------------------------------

if "Order_Status" in filtered_df.columns:
    status_data = (
        filtered_df["Order_Status"]
        .value_counts()
        .rename_axis("Order_Status")
        .reset_index(name="Total_Orders")
    )

    right.plotly_chart(
        px.pie(
            status_data,
            names="Order_Status",
            values="Total_Orders",
            title="Order Status Distribution"
        ),
        use_container_width=True
    )

# --------------------------------------------------
# CHART 5: DELIVERY PERFORMANCE
# --------------------------------------------------

st.subheader("Delivery Performance Analysis")

left, right = st.columns(2)

if (
    {"City", "Delivery_Time_Min", "Order_Status"}
    .issubset(filtered_df.columns)
):
    delivery_data = filtered_df[
        filtered_df["Order_Status"].astype(str).str.lower() == "delivered"
    ]

    delivery_data = (
        delivery_data.groupby("City")["Delivery_Time_Min"]
        .mean()
        .reset_index()
        .sort_values("Delivery_Time_Min", ascending=False)
    )

    left.plotly_chart(
        px.bar(
            delivery_data,
            x="City",
            y="Delivery_Time_Min",
            title="Average Delivery Time by City"
        ),
        use_container_width=True
    )

# --------------------------------------------------
# CHART 6: CANCELLATION REASONS
# --------------------------------------------------

if (
    {"Order_Status", "Cancellation_Reason"}
    .issubset(filtered_df.columns)
):
    cancellation_data = filtered_df[
        filtered_df["Order_Status"].astype(str).str.lower() == "cancelled"
    ]

    reason_data = (
        cancellation_data["Cancellation_Reason"]
        .value_counts()
        .rename_axis("Cancellation_Reason")
        .reset_index(name="Total_Cancellations")
    )

    right.plotly_chart(
        px.bar(
            reason_data,
            x="Cancellation_Reason",
            y="Total_Cancellations",
            title="Cancellation Reasons"
        ),
        use_container_width=True
    )

# --------------------------------------------------
# DATA PREVIEW AND DOWNLOAD
# --------------------------------------------------

st.divider()

st.subheader("Filtered Data Preview")

st.dataframe(
    filtered_df.head(1000),
    use_container_width=True
)

st.download_button(
    label="Download Filtered CSV",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="filtered_food_delivery.csv",
    mime="text/csv"
)

st.caption("Online Food Delivery Analysis | Streamlit Dashboard")
