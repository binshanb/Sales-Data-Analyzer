import streamlit as st
import pandas as pd
from db_connection import fetch_and_display_data, create_database_if_not_exists, create_table, insert_csv_data
from data_processing import normalize_month, filter_sales, aggregate, compare_two
from report_generator import plot_line, df_to_excel_bytes

st.set_page_config(page_title="Sales Data Analyzer", layout="wide")
st.title("📊 Sales Data Analyzer")

# Initialize DB and CSV
create_database_if_not_exists()
create_table()
insert_csv_data('sample_sales.csv')  # make sure CSV is in same folder

@st.cache_data
def load_data():
    df = fetch_and_display_data()
    df = normalize_month(df)
    return df

df = load_data()

# Sidebar filters
st.sidebar.header("Filters")
months = sorted(df['month'].dropna().unique())
regions = sorted(df['region'].dropna().unique())
products = sorted(df['product'].dropna().unique())

sel_month = st.sidebar.selectbox("Month", options=["All"] + months)
sel_region = st.sidebar.selectbox("Region", options=["All"] + regions)
sel_product = st.sidebar.selectbox("Product", options=["All"] + products)

filters = {
    "month": None if sel_month == "All" else sel_month,
    "region": None if sel_region == "All" else sel_region,
    "product": None if sel_product == "All" else sel_product,
}

filtered = filter_sales(df, **filters)

# KPIs
col1, col2, col3 = st.columns(3)
col1.metric("Rows", len(filtered))
col2.metric("Total Sales", f"{filtered['total_sales'].sum():,.2f}")
col3.metric("Avg Sale", f"{filtered['total_sales'].mean():,.2f}")

st.dataframe(filtered)

# Aggregation & Plot
agg_by = st.selectbox("Aggregate by", options=["month", "region", "product"], index=0)
agg_df = aggregate(filtered, by=agg_by)
st.subheader("Aggregated")
st.dataframe(agg_df)
st.subheader("Trend")
fig = plot_line(agg_df, x_col=agg_by, y_col='total_sales', title=f"Total Sales by {agg_by}")
st.pyplot(fig)

# Comparison
st.sidebar.header("Comparison (side-by-side)")
with st.sidebar.expander("Left filter"):
    l_month = st.selectbox("Left: Month", options=["All"] + months, key='l_month')
    l_region = st.selectbox("Left: Region", options=["All"] + regions, key='l_region')
    l_product = st.selectbox("Left: Product", options=["All"] + products, key='l_product')
with st.sidebar.expander("Right filter"):
    r_month = st.selectbox("Right: Month", options=["All"] + months, key='r_month')
    r_region = st.selectbox("Right: Region", options=["All"] + regions, key='r_region')
    r_product = st.selectbox("Right: Product", options=["All"] + products, key='r_product')

left_filter = {"month": None if l_month=="All" else l_month, 
               "region": None if l_region=="All" else l_region, 
               "product": None if l_product=="All" else l_product}
right_filter = {"month": None if r_month=="All" else r_month, 
                "region": None if r_region=="All" else r_region, 
                "product": None if r_product=="All" else r_product}

if st.sidebar.button("Compare"):
    left_agg, right_agg = compare_two(df, left_filter, right_filter, by=agg_by)
    c1, c2 = st.columns(2)
    c1.subheader("Left")
    c1.dataframe(left_agg)
    c2.subheader("Right")
    c2.dataframe(right_agg)
    if not left_agg.empty:
        c1.pyplot(plot_line(left_agg, x_col=agg_by, y_col='total_sales', title='Left'))
    if not right_agg.empty:
        c2.pyplot(plot_line(right_agg, x_col=agg_by, y_col='total_sales', title='Right'))

# Download filtered as Excel
if st.button("Download filtered as Excel"):
    bytes_xl = df_to_excel_bytes(filtered)
    st.download_button("Download Excel", bytes_xl, file_name="filtered_sales.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
