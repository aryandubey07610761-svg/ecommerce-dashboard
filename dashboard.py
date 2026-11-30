# ======================================================
# E-commerce Sales & Customer Dashboard
# Data Source: Preprocessed CSV (monthly_sales & RFM)
# Theme: Cream & Rich Brown
# ======================================================

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt


# ------------------------------------------------------
# Page config
# ------------------------------------------------------
st.set_page_config(
    page_title="E-commerce-Sales-Insights",
    page_icon="📊",
    layout="wide"
)

# ------------------------------------------------------
# Custom CSS: Cream & Brown Aesthetic Theme
# ------------------------------------------------------
st.markdown(
    """
    <style>
    /* Main App Background - Warm Cream */
    .stApp {
        background-color: #FAF6F0;
        color: #3E2723;
    }

    /* Sidebar Background - Soft Beige Cream */
    [data-testid="stSidebar"] {
        background-color: #EFE6D8;
        border-right: 2px solid #D7C4B0;
    }

    /* Headings - Deep Coffee Brown */
    h1, h2, h3, h4 {
        color: #4A2C2A !important;
        font-family: 'Segoe UI', sans-serif;
    }

    /* Metric Cards Styling */
    [data-testid="stMetric"] {
        background-color: #FFFDF9;
        border: 1.5px solid #D7C4B0;
        border-left: 6px solid #6F4E37;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 2px 4px 10px rgba(74, 44, 42, 0.08);
    }

    [data-testid="stMetricLabel"] {
        color: #6F4E37 !important;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #3E2723 !important;
        font-weight: 700;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: #EFE6D8;
        padding: 8px;
        border-radius: 10px;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        color: #5D4037;
        font-weight: 600;
        border-radius: 8px;
        padding: 8px 16px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #6F4E37 !important;
        color: #FAF6F0 !important;
    }

    /* Custom Info Banner */
    .cream-card {
        background-color: #FFFDF9;
        border: 1px solid #D7C4B0;
        border-radius: 10px;
        padding: 18px;
        margin-bottom: 15px;
        box-shadow: 1px 3px 8px rgba(74, 44, 42, 0.06);
    }

    /* Chatbot readability improvements */
    [data-testid="stSidebar"] [data-testid="stExpander"] {
        background-color: #FFFDF9 !important;
        border: 1.5px solid #B99A7D !important;
        border-radius: 12px !important;
        overflow: hidden;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] summary {
        background-color: #6F4E37 !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] summary p,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary span {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
        background-color: #FFFDF9 !important;
        color: #3E2723 !important;
        padding: 14px !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stExpander"] label,
    [data-testid="stSidebar"] [data-testid="stExpander"] label p,
    [data-testid="stSidebar"] [data-testid="stExpander"] small {
        color: #4A2C2A !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] input {
        background-color: #FFFFFF !important;
        color: #3E2723 !important;
        border: 1.5px solid #B99A7D !important;
        border-radius: 8px !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] input::placeholder {
        color: #8A7565 !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] button {
        background-color: #6F4E37 !important;
        color: #FFFFFF !important;
        border: 1px solid #6F4E37 !important;
        border-radius: 8px !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] button p,
    [data-testid="stSidebar"] [data-testid="stExpander"] button span {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] hr {
        border-color: #D7C4B0 !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# ------------------------------------------------------
# Load data (LIGHT & DEPLOYABLE)
# ------------------------------------------------------
@st.cache_data
def load_monthly_sales():
    df = pd.read_csv(
        "data/monthly_sales.csv",
        parse_dates=["order_purchase_timestamp"]
    )
    year_diff = 2026 - df["order_purchase_timestamp"].dt.year.max()
    df["order_purchase_timestamp"] = df["order_purchase_timestamp"] + pd.DateOffset(years=year_diff)
    return df

@st.cache_data
def load_rfm():
    return pd.read_csv("data/rfm.csv")


@st.cache_data
def load_inventory_data():
    """Load stock, product and order-item data and aggregate it by category."""
    stock = pd.read_csv("data/initial_stock_template.csv")
    items = pd.read_csv("data/olist_order_items_dataset.csv")
    products = pd.read_csv("data/olist_products_dataset.csv")
    translations = pd.read_csv("data/product_category_name_translation.csv")

    required_stock = {
        "product_category_name", "initial_stock_quantity", "reorder_level"
    }
    required_items = {"product_id"}
    required_products = {"product_id", "product_category_name"}
    required_translations = {
        "product_category_name", "product_category_name_english"
    }

    if not required_stock.issubset(stock.columns):
        raise ValueError(
            "initial_stock_template.csv must contain: "
            + ", ".join(sorted(required_stock))
        )
    if not required_items.issubset(items.columns):
        raise ValueError("olist_order_items_dataset.csv must contain product_id.")
    if not required_products.issubset(products.columns):
        raise ValueError(
            "olist_products_dataset.csv must contain product_id and product_category_name."
        )
    if not required_translations.issubset(translations.columns):
        raise ValueError(
            "product_category_name_translation.csv must contain "
            "product_category_name and product_category_name_english."
        )

    # Convert stock inputs to numbers and detect missing values.
    stock["initial_stock_quantity"] = pd.to_numeric(
        stock["initial_stock_quantity"], errors="coerce"
    )
    stock["reorder_level"] = pd.to_numeric(
        stock["reorder_level"], errors="coerce"
    )
    missing_stock = stock[
        stock["initial_stock_quantity"].isna() | stock["reorder_level"].isna()
    ]
    if not missing_stock.empty:
        missing_categories = missing_stock["product_category_name"].astype(str).tolist()
        raise ValueError(
            "Please fill Initial Stock Quantity and Reorder Level for every category. "
            f"Missing values found in: {', '.join(missing_categories[:8])}"
        )

    # Each row in Olist order_items represents one purchased product unit.
    sold_by_product = (
        items.groupby("product_id")
        .size()
        .rename("quantity_sold")
        .reset_index()
    )

    product_sales = products[["product_id", "product_category_name"]].merge(
        sold_by_product, on="product_id", how="left"
    )
    product_sales["quantity_sold"] = (
        product_sales["quantity_sold"].fillna(0).astype(int)
    )

    sold_by_category = (
        product_sales.groupby("product_category_name", dropna=False)["quantity_sold"]
        .sum()
        .reset_index()
    )
    sold_by_category["product_category_name"] = (
        sold_by_category["product_category_name"].fillna("uncategorized")
    )

    inventory = stock.merge(
        sold_by_category, on="product_category_name", how="left"
    )
    inventory["quantity_sold"] = inventory["quantity_sold"].fillna(0).astype(int)
    inventory["remaining_stock"] = (
        inventory["initial_stock_quantity"] - inventory["quantity_sold"]
    )

    inventory = inventory.merge(
        translations, on="product_category_name", how="left"
    )
    inventory["category"] = inventory["product_category_name_english"].fillna(
        inventory["product_category_name"]
    )
    inventory["stock_status"] = "In Stock"
    inventory.loc[
        inventory["remaining_stock"] <= inventory["reorder_level"],
        "stock_status"
    ] = "Low Stock"
    inventory.loc[
        inventory["remaining_stock"] <= 0, "stock_status"
    ] = "Out of Stock"

    return inventory.sort_values("quantity_sold", ascending=False).reset_index(drop=True)

monthly_sales = load_monthly_sales()
rfm = load_rfm()

try:
    inventory_data = load_inventory_data()
    inventory_error = None
except Exception as error:
    inventory_data = pd.DataFrame()
    inventory_error = str(error)


# ------------------------------------------------------
# Title & Description
# ------------------------------------------------------
st.title("📊 E-commerce-Sales-Insights")
st.markdown(
    """
    <div class="cream-card">
        <b>This dashboard addresses two key business questions:</b>
        <ol style="margin-top: 8px; margin-bottom: 0;">
            <li><b>How does sales performance evolve over time (order volume & total revenue)?</b></li>
            <li><b>What are the characteristics of customers based on RFM analysis (Recency, Frequency, Monetary)?</b></li>
        </ol>
    </div>
    """,
    unsafe_allow_html=True
)

# ------------------------------------------------------
# Sidebar – Global Filter (Month-to-Month Safe Filter)
# ------------------------------------------------------
st.sidebar.header("📅 Filter by Month(ARYAN)")

# Available months ko sorted list mein nikalein
monthly_sales = monthly_sales.sort_values("order_purchase_timestamp").reset_index(drop=True)
monthly_sales["Year_Month"] = monthly_sales["order_purchase_timestamp"].dt.strftime("%Y-%m")
available_months = monthly_sales["Year_Month"].tolist()

start_month = st.sidebar.selectbox(
    "Start Month",
    options=available_months,
    index=0
)

# End Month mein sirf Start Month ya uske baad ke months dikhayein
valid_end_months = [m for m in available_months if m >= start_month]
end_month = st.sidebar.selectbox(
    "End Month",
    options=valid_end_months,
    index=len(valid_end_months) - 1
)

monthly_filtered = monthly_sales[
    (monthly_sales["Year_Month"] >= start_month) &
    (monthly_sales["Year_Month"] <= end_month)
]

st.sidebar.markdown("---")
st.sidebar.info(f"📌 Records selected: **{len(monthly_filtered):,} months**")

# ------------------------------------------------------
# Tabs
# ------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📈 Sales Performance",
        "🧩 Customer Segmentation (RFM)",
        "🥧 Customer Pie Chart",
        "📦 Product & Inventory",
    ]
)

# ======================================================
# TAB 1 — SALES PERFORMANCE
# ======================================================
with tab1:
    st.subheader("📈 Monthly Sales Performance")

    total_orders = int(monthly_filtered["total_orders"].sum())
    total_revenue = float(monthly_filtered["total_revenue"].sum())
    avg_order_value = (total_revenue / total_orders) if total_orders > 0 else 0.0

    col1, col2, col3 = st.columns(3)
    col1.metric("🛒 Total Orders", f"{total_orders:,}")
    col2.metric("💰 Total Revenue", f"${total_revenue:,.2f}")
    col3.metric("🧾 Avg Revenue / Order", f"${avg_order_value:,.2f}")

    st.markdown("<br>", unsafe_allow_html=True)

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("### 📊 Order Volume Trend")
        st.line_chart(
            monthly_filtered.set_index("order_purchase_timestamp")[["total_orders"]],
            color="#6F4E37"  # Coffee Brown
        )

    with chart_col2:
        st.markdown("### 💰 Revenue Trend")
        st.line_chart(
            monthly_filtered.set_index("order_purchase_timestamp")[["total_revenue"]],
            color="#A0522D"  # Sienna Brown
        )

    if not monthly_filtered.empty:
        best_month = monthly_filtered.loc[
            monthly_filtered["total_revenue"].idxmax()
        ]
        worst_month = monthly_filtered.loc[
            monthly_filtered["total_revenue"].idxmin()
        ]

        st.markdown("### 🏆 Best & Worst Month (Revenue-Based)")
        col3, col4 = st.columns(2)

        with col3:
            st.markdown(
                f"""
                <div class="cream-card" style="border-left: 6px solid #5C4033;">
                    <h4 style="margin-top:0;">🌟 Best Performing Month</h4>
                    <p style="margin:4px 0;"><b>Period:</b> <code>{best_month['order_purchase_timestamp'].strftime('%Y-%m')}</code></p>
                    <p style="margin:4px 0;"><b>Orders:</b> {int(best_month['total_orders']):,}</p>
                    <p style="margin:4px 0;"><b>Revenue:</b> ${best_month['total_revenue']:,.2f}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col4:
            st.markdown(
                f"""
                <div class="cream-card" style="border-left: 6px solid #B8860B;">
                    <h4 style="margin-top:0;">📉 Lowest Performing Month</h4>
                    <p style="margin:4px 0;"><b>Period:</b> <code>{worst_month['order_purchase_timestamp'].strftime('%Y-%m')}</code></p>
                    <p style="margin:4px 0;"><b>Orders:</b> {int(worst_month['total_orders']):,}</p>
                    <p style="margin:4px 0;"><b>Revenue:</b> ${worst_month['total_revenue']:,.2f}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    with st.expander("📋 View Monthly Aggregated Data Table", expanded=False):
        st.dataframe(monthly_filtered, width="stretch")

# ======================================================
# TAB 2 — RFM SEGMENTATION
# ======================================================
with tab2:
    st.subheader("🧩 Customer Segmentation using RFM")

    segment_summary = (
        rfm.groupby("Segment")
        .agg(
            customers=("customer_unique_id", "nunique"),
            avg_recency=("recency", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
        )
        .reset_index()
        .sort_values("customers", ascending=False)
    )

    all_segments = segment_summary["Segment"].tolist()
    selected_segments = st.multiselect(
        "Filter customer segments:",
        options=all_segments,
        default=all_segments,
    )

    seg_filtered = segment_summary[
        segment_summary["Segment"].isin(selected_segments)
    ]

    total_customers = int(rfm["customer_unique_id"].nunique())
    st.metric("👥 Total Unique Customers", f"{total_customers:,}")

    st.markdown("<br>", unsafe_allow_html=True)

    # Three charts displayed side-by-side
    rfm_col1, rfm_col2, rfm_col3 = st.columns(3)

    with rfm_col1:
        st.markdown("### 👥 Customers per Segment")
        st.bar_chart(
            seg_filtered.set_index("Segment")["customers"],
            color="#6F4E37"  # Rich Brown
        )

    with rfm_col2:
        st.markdown("### 💵 Avg Monetary Value per Segment")
        st.bar_chart(
            seg_filtered.set_index("Segment")["avg_monetary"],
            color="#8B5A2B"  # Warm Saddle Brown
        )


    st.markdown("### 📊 RFM Statistics Summary")
    st.dataframe(seg_filtered, width="stretch")
    

    with st.expander("🔍 View Sample RFM Raw Data", expanded=False):
        st.dataframe(rfm.head(20), width="stretch")

        

    st.markdown(
        """
        <div class="cream-card" style="border-left: 6px solid #6F4E37; margin-top: 15px;">
            <h4 style="margin-top:0;">📖 Segment Interpretation Guide</h4>
            <ul style="margin-bottom: 0;">
                <li><b>Loyal Customer:</b> High purchase frequency, high spending, and recent activity.</li>
                <li><b>New Customer:</b> Recently acquired customers with limited transaction history.</li>
                <li><b>Potential Loyalist:</b> Growing frequency, strong potential to become loyal customers.</li>
                <li><b>At Risk:</b> Long inactivity period with low engagement.</li>
                <li><b>Others:</b> Customers with moderate or mixed purchasing behavior.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )


# ======================================================
# TAB 3 — CUSTOMER PIE CHART
# ======================================================
with tab3:
    st.subheader("🥧 Customer Distribution by Segment")
    st.caption("Customer share across the RFM segments selected in the RFM tab.")

    pie_data = seg_filtered[
        seg_filtered["customers"] > 0
    ].set_index("Segment")["customers"]

    if not pie_data.empty:
        pie_colors = [
            "#6F4E37", "#A0522D", "#C19A6B",
            "#D7C4B0", "#8B5A2B", "#B8860B"
        ]
        pie_colors = (
            pie_colors * ((len(pie_data) // len(pie_colors)) + 1)
        )[:len(pie_data)]

        pie_fig, pie_ax = plt.subplots(figsize=(8, 6))
        pie_ax.pie(
            pie_data,
            labels=pie_data.index,
            autopct="%1.1f%%",
            startangle=90,
            colors=pie_colors,
            textprops={"color": "#4A2C2A", "fontsize": 11},
            wedgeprops={
                "edgecolor": "#FAF6F0",
                "linewidth": 2
            }
        )
        pie_ax.axis("equal")
        pie_fig.patch.set_facecolor("#FAF6F0")
        pie_ax.set_facecolor("#FAF6F0")
        st.pyplot(pie_fig, width="stretch")
        plt.close(pie_fig)
    else:
        st.info("No customer data available for the selected segments.")


# ======================================================
# TAB 4 — PRODUCT & INVENTORY MANAGEMENT
# ======================================================
with tab4:
    st.subheader("📦 Product & Inventory Management")
    st.caption(
        "Category-wise stock position, units sold and replenishment alerts."
    )

    if inventory_error:
        st.error(f"Inventory data could not be loaded: {inventory_error}")
        st.info(
            "Check that all four inventory CSV files are inside the data folder "
            "and that the stock template has numeric values in both stock columns."
        )
    elif inventory_data.empty:
        st.warning("No inventory records are available.")
    else:
        total_initial_stock = int(inventory_data["initial_stock_quantity"].sum())
        total_sold = int(inventory_data["quantity_sold"].sum())
        total_remaining = int(inventory_data["remaining_stock"].sum())
        low_stock_count = int(
            (inventory_data["stock_status"] == "Low Stock").sum()
        )
        out_of_stock_count = int(
            (inventory_data["stock_status"] == "Out of Stock").sum()
        )

        inv_col1, inv_col2, inv_col3, inv_col4 = st.columns(4)
        inv_col1.metric("📦 Initial Stock", f"{total_initial_stock:,}")
        inv_col2.metric("🛒 Quantity Sold", f"{total_sold:,}")
        inv_col3.metric("📊 Remaining Stock", f"{total_remaining:,}")
        inv_col4.metric(
            "⚠️ Low / Out of Stock",
            f"{low_stock_count + out_of_stock_count:,}"
        )

        st.markdown("<br>", unsafe_allow_html=True)

        status_filter = st.selectbox(
            "Filter inventory status",
            ["All", "In Stock", "Low Stock", "Out of Stock"],
            key="inventory_status_filter"
        )
        category_options = ["All Categories"] + sorted(
            inventory_data["category"].astype(str).unique().tolist()
        )
        selected_category = st.selectbox(
            "Select product category",
            category_options,
            key="inventory_category_filter"
        )

        inventory_filtered = inventory_data.copy()
        if status_filter != "All":
            inventory_filtered = inventory_filtered[
                inventory_filtered["stock_status"] == status_filter
            ]
        if selected_category != "All Categories":
            inventory_filtered = inventory_filtered[
                inventory_filtered["category"] == selected_category
            ]

        chart_left, chart_right = st.columns(2)

        with chart_left:
            st.markdown("### 🛒 Quantity Sold by Category")
            sold_chart_data = inventory_filtered.nlargest(
                12, "quantity_sold"
            ).set_index("category")[["quantity_sold"]]
            if not sold_chart_data.empty:
                st.bar_chart(sold_chart_data, color="#8B5A2B")
            else:
                st.info("No categories match the selected filters.")

        with chart_right:
            st.markdown("### 📦 Remaining Stock by Category")
            remaining_chart_data = inventory_filtered.nlargest(
                12, "remaining_stock"
            ).set_index("category")[["remaining_stock"]]
            if not remaining_chart_data.empty:
                st.bar_chart(remaining_chart_data, color="#6F4E37")
            else:
                st.info("No categories match the selected filters.")

        st.markdown("### 🚨 Stock Replenishment Alerts")
        alerts = inventory_data[
            inventory_data["stock_status"].isin(["Low Stock", "Out of Stock"])
        ].sort_values(["remaining_stock", "category"])

        if alerts.empty:
            st.success("All categories are above their reorder levels.")
        else:
            st.dataframe(
                alerts[
                    [
                        "category",
                        "initial_stock_quantity",
                        "quantity_sold",
                        "remaining_stock",
                        "reorder_level",
                        "stock_status",
                    ]
                ].rename(
                    columns={
                        "category": "Product Category",
                        "initial_stock_quantity": "Initial Stock",
                        "quantity_sold": "Quantity Sold",
                        "remaining_stock": "Remaining Stock",
                        "reorder_level": "Reorder Level",
                        "stock_status": "Status",
                    }
                ),
                width="stretch",
                hide_index=True
            )

        with st.expander("📋 View Complete Category Inventory", expanded=False):
            st.dataframe(
                inventory_filtered[
                    [
                        "category",
                        "initial_stock_quantity",
                        "quantity_sold",
                        "remaining_stock",
                        "reorder_level",
                        "stock_status",
                    ]
                ].rename(
                    columns={
                        "category": "Product Category",
                        "initial_stock_quantity": "Initial Stock",
                        "quantity_sold": "Quantity Sold",
                        "remaining_stock": "Remaining Stock",
                        "reorder_level": "Reorder Level",
                        "stock_status": "Status",
                    }
                ),
                width="stretch",
                hide_index=True
            )

        st.caption(
            "Calculation: Remaining Stock = Initial Stock − Quantity Sold. "
            "Olist order-item rows are counted as one unit each. "
            "Use an initial-stock snapshot from the beginning of the same sales "
            "period for meaningful remaining-stock figures."
        )

# ======================================================
# SMALL DASHBOARD CHATBOT
# ======================================================
def get_dashboard_chatbot_answer(question):
    """Answer common questions using the dashboard's currently loaded data."""
    q = question.lower().strip()

    if any(word in q for word in ["revenue", "sales", "earning", "income"]):
        revenue = float(monthly_filtered["total_revenue"].sum())
        orders = int(monthly_filtered["total_orders"].sum())
        return (
            f"Selected period ({start_month} to {end_month}) ka total revenue "
            f"${revenue:,.2f} hai, aur total orders {orders:,} hain."
        )

    if any(word in q for word in ["order", "orders", "purchase"]):
        orders = int(monthly_filtered["total_orders"].sum())
        return f"Selected month range mein total {orders:,} orders hain."

    if any(word in q for word in ["customer", "customers", "segment", "rfm"]):
        customer_count = int(rfm["customer_unique_id"].nunique())
        top_segment = (
            rfm.groupby("Segment")["customer_unique_id"]
            .nunique()
            .sort_values(ascending=False)
        )
        if not top_segment.empty:
            return (
                f"Dashboard mein {customer_count:,} unique customers hain. "
                f"Sabse bada segment '{top_segment.index[0]}' hai "
                f"({int(top_segment.iloc[0]):,} customers)."
            )
        return f"Dashboard mein {customer_count:,} unique customers hain."

    if any(word in q for word in ["low stock", "out of stock", "stock alert", "reorder"]):
        if inventory_error or inventory_data.empty:
            return "Inventory data abhi available nahi hai. CSV files aur stock values check karo."
        alerts = inventory_data[
            inventory_data["stock_status"].isin(["Low Stock", "Out of Stock"])
        ]
        out_count = int((alerts["stock_status"] == "Out of Stock").sum())
        low_count = int((alerts["stock_status"] == "Low Stock").sum())
        if alerts.empty:
            return "Good news! Kisi category ka stock reorder level se neeche nahi hai."
        names = ", ".join(alerts["category"].astype(str).head(5).tolist())
        return (
            f"{low_count} categories Low Stock aur {out_count} categories Out of Stock hain. "
            f"Check these categories: {names}."
        )

    if any(word in q for word in ["inventory", "remaining stock", "available stock", "stock left"]):
        if inventory_error or inventory_data.empty:
            return "Inventory data abhi available nahi hai. CSV files aur stock values check karo."
        remaining = int(inventory_data["remaining_stock"].sum())
        initial = int(inventory_data["initial_stock_quantity"].sum())
        sold = int(inventory_data["quantity_sold"].sum())
        return (
            f"Total initial stock {initial:,}, quantity sold {sold:,}, "
            f"aur calculated remaining stock {remaining:,} units hai."
        )

    if any(word in q for word in ["top product", "best selling", "most sold", "top category"]):
        if inventory_error or inventory_data.empty:
            return "Product sales data abhi available nahi hai. Inventory CSV files check karo."
        top = inventory_data.sort_values("quantity_sold", ascending=False).head(1)
        if top.empty:
            return "Abhi category-wise sales data available nahi hai."
        row = top.iloc[0]
        return (
            f"Most-sold category '{row['category']}' hai, "
            f"jisme {int(row['quantity_sold']):,} units sold record hue hain."
        )

    return (
        "Main dashboard ke data par basic questions answer kar sakta hoon. "
        "Try: 'total revenue', 'total orders', 'total customers', "
        "'low stock alerts', 'remaining stock' ya 'top selling category'."
    )


with st.sidebar.expander("💬 Dashboard Chatbot", expanded=False):
    st.caption("Ask quick questions about sales, customers and inventory.")
    if "dashboard_chat_history" not in st.session_state:
        st.session_state.dashboard_chat_history = []

    chatbot_question = st.text_input(
        "Your question",
        placeholder="e.g. Show low stock alerts",
        key="dashboard_chat_question"
    )

    if st.button("Ask", key="dashboard_chat_ask", width="stretch"):
        if chatbot_question.strip():
            chatbot_reply = get_dashboard_chatbot_answer(chatbot_question)
            st.session_state.dashboard_chat_history.append(
                (chatbot_question, chatbot_reply)
            )

    if st.session_state.dashboard_chat_history:
        for user_question, bot_reply in st.session_state.dashboard_chat_history[-5:]:
            st.markdown(f"**You:** {user_question}")
            st.markdown(f"**Assistant:** {bot_reply}")
            st.markdown("---")

        if st.button("Clear chat", key="clear_dashboard_chat"):
            st.session_state.dashboard_chat_history = []
            st.rerun()
