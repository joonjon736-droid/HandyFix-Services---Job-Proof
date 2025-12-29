import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="Handyman Business Dashboard",
    layout="wide"
)

# -----------------------------
# Load Data
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("Data - Sheet1 (2).csv")
    df['Date'] = pd.to_datetime(df['Date'])
    # Rename columns to match expected names
    df = df.rename(columns={
        'Revenue ($)': 'Revenue',
        'Ad Spend ($)': 'Cost',
        'Service': 'Service_Type',
        'Customer Type': 'Customer_Type'
    })
    df['Profit'] = df['Revenue'] - df['Cost']
    return df

df = load_data()

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("Filters")

service_filter = st.sidebar.multiselect(
    "Select Service Type",
    options=df['Service_Type'].unique(),
    default=df['Service_Type'].unique()
)

date_range = st.sidebar.date_input(
    "Select Date Range",
    [df['Date'].min(), df['Date'].max()]
)

filtered_df = df[
    (df['Service_Type'].isin(service_filter)) &
    (df['Date'] >= pd.to_datetime(date_range[0])) &
    (df['Date'] <= pd.to_datetime(date_range[1]))
]

# -----------------------------
# KPI Metrics
# -----------------------------
total_revenue = filtered_df['Revenue'].sum()
total_profit = filtered_df['Profit'].sum()
total_jobs = filtered_df.shape[0]
return_customers = filtered_df['Customer_Type'].value_counts()
return_customers = return_customers[return_customers > 1].count()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"${total_revenue:,.0f}")
col2.metric("Total Profit", f"${total_profit:,.0f}")
col3.metric("Total Jobs", total_jobs)
col4.metric("Return Customers", return_customers)

# -----------------------------
# Revenue by Service
# -----------------------------
st.subheader("Revenue & Profit by Service Type")

service_summary = (
    filtered_df
    .groupby("Service_Type")[["Revenue", "Profit"]]
    .sum()
    .reset_index()
)

fig_service = px.bar(
    service_summary,
    x="Service_Type",
    y=["Revenue", "Profit"],
    barmode="group"
)

st.plotly_chart(fig_service, use_container_width=True)

# -----------------------------
# Monthly Trend
# -----------------------------
st.subheader("Monthly Revenue Trend")

monthly = (
    filtered_df
    .groupby(filtered_df['Date'].dt.to_period("M"))['Revenue']
    .sum()
    .reset_index()
)

monthly['Date'] = monthly['Date'].astype(str)

fig_month = px.line(
    monthly,
    x="Date",
    y="Revenue",
    markers=True
)

st.plotly_chart(fig_month, use_container_width=True)

# -----------------------------
# Top Customers
# -----------------------------
st.subheader("Top 10 Customers by Revenue")

top_customers = (
    filtered_df
    .groupby("Customer_Type")['Revenue']
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig_customers = px.bar(
    top_customers,
    x="Customer_Type",
    y="Revenue"
)

st.plotly_chart(fig_customers, use_container_width=True)

# -----------------------------
# Raw Data
# -----------------------------
with st.expander("View Raw Data"):
    st.dataframe(filtered_df)
