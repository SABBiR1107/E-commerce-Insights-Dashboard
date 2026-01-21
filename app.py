import streamlit as st
import pandas as pd
import plotly.express as px


# Page Config
st.set_page_config(
    page_title="E-commerce Insights Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Load Data
@st.cache_data
def load_data():
    df = pd.read_csv("data/Ecommerce_Sales_Data_2024_2025.csv")
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    return df

df = load_data()


# Sidebar Filters - Responsive Design
st.sidebar.header("🔍 Filters")

# Create responsive tabs
filter_tab1, filter_tab2 = st.sidebar.tabs(["⚡ Quick", "⚙️ Advanced"])

with filter_tab1:
    # Quick filter section with responsive layout
    st.subheader("Quick Selection")
    
    # Single row buttons for better flexibility
    button_col1, button_col2, button_col3 = st.columns(3)
    with button_col1:
        if st.button("✅ All", width='stretch'):
            st.session_state.select_all = True
    with button_col2:
        if st.button("❌ Clear", width='stretch'):
            st.session_state.select_all = False
    with button_col3:
        if st.button("🔄 Reset", width='stretch'):
            st.rerun()
    
    st.divider()
    
    
    # Responsive Region & Category - Full width on small screens
    region = st.multiselect(
        "🌍 Region",
        options=sorted(df['Region'].unique()),
        default=sorted(df['Region'].unique()),
        help="Select regions",
        key="region_filter"
    )
    
    category = st.multiselect(
        "🗂️ Category",
        options=sorted(df['Category'].unique()),
        default=sorted(df['Category'].unique()),
        help="Select categories",
        key="category_filter"
    )
    
    # Payment Mode
    payment = st.multiselect(
        "💳 Payment Mode",
        options=sorted(df['Payment Mode'].unique()),
        default=sorted(df['Payment Mode'].unique()),
        help="Select payment methods",
        key="payment_filter"
    )
    
    # Display filter summary with responsive styling
    st.divider()
    st.info(f"📊 {len(region)} regions • {len(category)} categories • {len(payment)} methods", icon="📊")

with filter_tab2:
    # Advanced filters with better spacing
    st.subheader("📅 Date Range")
    date_range = st.date_input(
        "Select dates",
        [df['Order Date'].min(), df['Order Date'].max()],
        help="Choose analysis period",
        key="date_filter"
    )
    
    st.divider()
    st.subheader("⚙️ Settings")
    show_data = st.checkbox("📋 Show Data Table", value=False, key="show_table")
    
    # Info box with stats
    st.info(f"Total records: {len(df)} | Date range: {df['Order Date'].min().date()} to {df['Order Date'].max().date()}")

# Apply filters to dataframe
filtered_df = df[
    (df['Region'].isin(region)) &
    (df['Category'].isin(category)) &
    (df['Payment Mode'].isin(payment)) &
    (df['Order Date'].between(
        pd.to_datetime(date_range[0]),
        pd.to_datetime(date_range[1])
    ))
]

# Title
st.title("🛒 E-commerce Insights Dashboard")


# KPIs
total_sales = filtered_df['Sales'].sum()
total_profit = filtered_df['Profit'].mean()
total_orders = filtered_df['Order ID'].nunique()
avg_order_value = total_sales / total_orders

col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Total Sales", f"${total_sales:,.0f}")
col2.metric("📈 Total Profit", f"${total_profit:,.0f}")
col3.metric("📦 Total Orders", total_orders)
col4.metric("🧾 Avg Order Value", f"${avg_order_value:,.2f}")


# Monthly Sales Trend
monthly_sales = filtered_df.groupby(
    filtered_df['Order Date'].dt.to_period("M")
)['Sales'].sum().reset_index()

monthly_sales['Order Date'] = monthly_sales['Order Date'].astype(str)

fig_trend = px.line(
    monthly_sales,
    x="Order Date",
    y="Sales",
    title="📈 Monthly Sales Trend"
)

st.plotly_chart(fig_trend, width='stretch')


# Sales by Category
category_sales = filtered_df.groupby('Category')['Sales'].sum().reset_index()

fig_category = px.bar(
    category_sales,
    x='Category',
    y='Sales',
    title="🗂 Sales by Category"
)


# Profit by Region
region_profit = filtered_df.groupby('Region')['Profit'].sum().reset_index()

fig_region = px.bar(
    region_profit,
    x='Region',
    y='Profit',
    title="🌍 Profit by Region"
)

col5, col6 = st.columns(2)
col5.plotly_chart(fig_category, width='stretch')
col6.plotly_chart(fig_region, width='stretch')


# Top 10 Products by Sales
top_products = (
    filtered_df.groupby('Product Name')['Sales']
    .sum()
    .nlargest(10)
    .reset_index()
)

fig_products = px.bar(
    top_products,
    x='Sales',
    y='Product Name',
    orientation='h',
    title="🏆 Top 10 Products by Sales"
)

# Sales by Payment Mode
payment_sales = filtered_df.groupby('Payment Mode')['Sales'].sum().reset_index()

fig_payment = px.pie(
    payment_sales,
    names='Payment Mode',
    values='Sales',
    title="💳 Sales by Payment Mode"
)

col7, col8 = st.columns(2)
col7.plotly_chart(fig_products, width='stretch')
col8.plotly_chart(fig_payment, width='stretch')

# Data Table (Optional)
if 'show_data' in st.session_state or show_data:
    st.markdown("---")
    st.subheader("📋 Filtered Data")
    
    col_data1, col_data2 = st.columns([3, 1])
    with col_data1:
        st.dataframe(
            filtered_df.sort_values('Order Date', ascending=False),
            width='stretch',
            height=300
        )
    with col_data2:
        st.metric("Rows", len(filtered_df))
        st.metric("Columns", len(filtered_df.columns))

# Footer
st.markdown("---")
st.markdown("Developed with  by Ahsanur Rahman")