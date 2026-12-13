import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium

# ---------------------------------------------------------
# 1. Page Configuration & Executive UI Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="Nassau Candy | Product Line Profitability & Margin Analytics",
    page_icon="🍬",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .block-container { padding-top: 1.4rem; padding-bottom: 2rem; }
    
    /* KPI Card Container */
    div[data-testid="stMetric"] {
        background-color: #f8fafc !important;
        border: 1px solid #cbd5e1 !important;
        padding: 14px 12px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.08);
    }
    
    /* KPI Label Text - allow wrapping instead of ellipsis */
    div[data-testid="stMetric"] label,
    div[data-testid="stMetricLabel"] p {
        font-size: 0.78rem !important;
        color: #475569 !important;
        font-weight: 600 !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
        line-height: 1.2 !important;
    }
    
    /* KPI Main Value Text - responsive sizing to prevent truncation */
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] > div {
        color: #0f172a !important;
        font-weight: 700 !important;
        font-size: clamp(1.25rem, 1.55vw, 1.75rem) !important;
        white-space: nowrap !important;
        overflow: visible !important;
        text-overflow: unset !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. Data Loading & Validation
# ---------------------------------------------------------
@st.cache_data
def load_dashboard_data():
    df = pd.read_csv("nassau_candy_cleaned.csv")
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")
    factories = pd.read_csv("factory_locations.csv")
    return df, factories

try:
    df_raw, factories_df = load_dashboard_data()
except FileNotFoundError as e:
    st.error(
        f"⚠️ Missing required CSV file: `{e.filename}`. "
        "Please place `nassau_candy_cleaned.csv` and `factory_locations.csv` in the same folder as `app.py`."
    )
    st.stop()

# ---------------------------------------------------------
# 3. Sidebar: User Capabilities (All 4 Required Filters)
# ---------------------------------------------------------
st.sidebar.title("🎛️ Analytics Controls")
st.sidebar.caption("Filter orders dynamically across all KPIs, charts, and maps.")

# Control 1: Date Range Selector
min_date = df_raw["Order Date"].min().date()
max_date = df_raw["Order Date"].max().date()
date_selection = st.sidebar.date_input(
    "📅 Date Range Selector",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)
if len(date_selection) == 2:
    start_date, end_date = pd.to_datetime(date_selection[0]), pd.to_datetime(date_selection[1])
else:
    start_date, end_date = pd.to_datetime(min_date), pd.to_datetime(max_date)

# Control 2: Division Filter (Select All by Default + Compact Dropdown Box)
st.sidebar.markdown("**🏢 Division Filter**")
divisions = sorted(df_raw["Division"].dropna().unique().tolist())

# Initialize session state for division checkboxes
if "select_all_divs" not in st.session_state:
    st.session_state.select_all_divs = True
for div in divisions:
    if f"div_chk_{div}" not in st.session_state:
        st.session_state[f"div_chk_{div}"] = True

def toggle_all_divisions():
    for d in divisions:
        st.session_state[f"div_chk_{d}"] = st.session_state.select_all_divs

def sync_select_all_state():
    st.session_state.select_all_divs = all(st.session_state[f"div_chk_{d}"] for d in divisions)

# Determine currently selected divisions for the dropdown label
current_selected = [d for d in divisions if st.session_state[f"div_chk_{d}"]]
if len(current_selected) == len(divisions):
    dropdown_label = f"All Divisions Selected ({len(divisions)})"
elif len(current_selected) == 0:
    dropdown_label = "No Division Selected"
else:
    dropdown_label = ", ".join(current_selected)

with st.sidebar.popover(dropdown_label, use_container_width=True):
    st.checkbox(
        "Select All",
        key="select_all_divs",
        on_change=toggle_all_divisions
    )
    st.divider()
    for div in divisions:
        st.checkbox(
            div,
            key=f"div_chk_{div}",
            on_change=sync_select_all_state
        )

selected_divisions = [d for d in divisions if st.session_state[f"div_chk_{d}"]]

# Control 3: Margin Threshold Slider
margin_threshold = st.sidebar.slider(
    "🎯 Margin Threshold Slider (%)",
    min_value=0.0,
    max_value=85.0,
    value=50.0,
    step=1.0,
    help="Products with Gross Margin (%) below this value are flagged for margin risk intervention."
)

# Control 4: Product Search
product_query = st.sidebar.text_input(
    "🔍 Product Search",
    placeholder="Search SKU (e.g., Wonka, Kazookles)..."
).strip().lower()

st.sidebar.divider()
st.sidebar.info(
    "**Data Governance Note:** Time-series metrics use `Order Date` (Jan 2024 – Dec 2025). "
    "Source `Ship Date` anomalies (904–1,642 days post-order) are flagged and excluded from transit claims."
)

# Apply Interactive Filters
filtered_df = df_raw[
    (df_raw["Order Date"] >= start_date)
    & (df_raw["Order Date"] <= end_date)
    & (df_raw["Division"].isin(selected_divisions))
].copy()

if product_query:
    filtered_df = filtered_df[filtered_df["Product Name"].str.lower().str.contains(product_query)]

if filtered_df.empty:
    st.warning("No order records match your current filter selection. Please adjust the sidebar controls.")
    st.stop()

# ---------------------------------------------------------
# 4. Header & Top-Level KPI Bar (All 5 Core KPIs)
# ---------------------------------------------------------
st.title("🍬 Nassau Candy Distributor — Profitability & Margin Performance")
st.markdown(
    "Live executive analytics covering **SKU gross margin leaderboards**, **divisional efficiency**, "
    "**cost-structure diagnostics**, **80/20 Pareto profit concentration**, and **manufacturing footprint**."
)

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Gross Profit"].sum()
total_cost = filtered_df["Cost"].sum()
total_units = filtered_df["Units"].sum()

# KPI 1: Gross Margin (%)
weighted_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0.0
# KPI 2: Profit per Unit ($)
avg_profit_per_unit = (total_profit / total_units) if total_units > 0 else 0.0
# KPI 5: Margin Volatility (Monthly Std Dev of Portfolio Margin)
monthly_portfolio = (
    filtered_df.groupby("Order Month", as_index=False)
    .agg(Sales=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum"))
)
monthly_portfolio["Monthly Margin (%)"] = (monthly_portfolio["Gross_Profit"] / monthly_portfolio["Sales"]) * 100
margin_volatility = monthly_portfolio["Monthly Margin (%)"].std()
margin_volatility = 0.0 if pd.isna(margin_volatility) else margin_volatility

k1, k2, k3, k4, k5 = st.columns([1.35, 1.3, 0.95, 0.95, 1.05])
k1.metric("Total Revenue (100% Share)", f"${total_sales:,.2f}")
k2.metric("Total Gross Profit (100% Share)", f"${total_profit:,.2f}")
k3.metric("Gross Margin (%)", f"{weighted_margin:.2f}%")
k4.metric("Avg. Profit per Unit", f"${avg_profit_per_unit:.2f}")
k5.metric("Margin Volatility (Monthly σ)", f"{margin_volatility:.2f}%")

st.divider()

# ---------------------------------------------------------
# 5. Core Product-Level Aggregations (KPIs 1–4 & Quadrants)
# ---------------------------------------------------------
prod_df = (
    filtered_df.groupby(["Product ID", "Product Name", "Division", "Factory"], as_index=False)
    .agg(
        Orders=("Order ID", "nunique"),
        Units=("Units", "sum"),
        Sales=("Sales", "sum"),
        Cost=("Cost", "sum"),
        Gross_Profit=("Gross Profit", "sum")
    )
)
prod_df["Gross Margin (%)"] = (prod_df["Gross_Profit"] / prod_df["Sales"]) * 100
prod_df["Profit per Unit ($)"] = prod_df["Gross_Profit"] / prod_df["Units"]
prod_df["Revenue Contribution (%)"] = (prod_df["Sales"] / total_sales) * 100
prod_df["Profit Contribution (%)"] = (prod_df["Gross_Profit"] / total_profit) * 100

med_sales = prod_df["Sales"].median()

def classify_risk(row):
    if row["Gross Margin (%)"] < 20:
        return "🔴 Critical Risk (<20% Margin — Reprice/Overhaul)"
    elif row["Sales"] >= med_sales and row["Gross Margin (%)"] < margin_threshold:
        return f"🟠 High-Vol Margin Risk (<{margin_threshold:.0f}% Threshold)"
    elif row["Sales"] < med_sales and row["Gross Margin (%)"] < margin_threshold:
        return f"🟡 Low-Vol / Low-Margin (<{margin_threshold:.0f}% — Rationalize)"
    else:
        return "🟢 Healthy (Meets Margin Threshold)"

prod_df["Margin Risk Flag"] = prod_df.apply(classify_risk, axis=1)

# ---------------------------------------------------------
# 6. Dashboard Modules (4 Required Modules + Factory Map)
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1️⃣ Product Profitability Overview",
    "2️⃣ Division Performance Dashboard",
    "3️⃣ Cost vs. Margin Diagnostics",
    "4️⃣ Profit Concentration (Pareto)",
    "5️⃣ Factory Map & Correlation"
])

# =========================================================
# MODULE 1: PRODUCT PROFITABILITY OVERVIEW
# =========================================================
with tab1:
    st.subheader("Product-Level Margin Leaderboard & Profit Contribution")

    col1, col2 = st.columns(2)
    with col1:
        sorted_margin = prod_df.sort_values("Gross Margin (%)", ascending=True)
        fig_margin = px.bar(
            sorted_margin,
            x="Gross Margin (%)",
            y="Product Name",
            color="Division",
            orientation="h",
            text=sorted_margin["Gross Margin (%)"].map(lambda x: f"{x:.1f}%"),
            title=f"Product Margin Leaderboard vs. {margin_threshold:.0f}% Target",
            labels={"Product Name": ""}
        )
        fig_margin.add_vline(
            x=margin_threshold,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Target: {margin_threshold:.0f}%"
        )
        fig_margin.update_traces(textposition="outside")
        st.plotly_chart(fig_margin, use_container_width=True)

    with col2:
        sorted_contrib = prod_df.sort_values("Profit Contribution (%)", ascending=True)
        fig_contrib = px.bar(
            sorted_contrib,
            x="Profit Contribution (%)",
            y="Product Name",
            color="Gross_Profit",
            color_continuous_scale="Tealgrn",
            orientation="h",
            text=sorted_contrib["Profit Contribution (%)"].map(lambda x: f"{x:.2f}%"),
            title="Profit Contribution (%) & Dollar Profit by SKU",
            labels={"Product Name": "", "Gross_Profit": "Profit ($)"}
        )
        fig_contrib.update_traces(textposition="outside")
        st.plotly_chart(fig_contrib, use_container_width=True)

    prod_melted = prod_df.sort_values("Gross_Profit", ascending=False).melt(
        id_vars="Product Name",
        value_vars=["Revenue Contribution (%)", "Profit Contribution (%)"],
        var_name="Metric",
        value_name="Share (%)"
    )
    fig_rev_prof = px.bar(
        prod_melted,
        x="Product Name",
        y="Share (%)",
        color="Metric",
        barmode="group",
        title="Revenue Contribution (%) vs. Profit Contribution (%) by Product"
    )
    fig_rev_prof.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(fig_rev_prof, use_container_width=True)

    st.markdown("### Complete SKU Profitability Scorecard")
    leaderboard = prod_df.sort_values("Gross_Profit", ascending=False)[[
        "Product ID", "Product Name", "Division", "Factory", "Orders", "Units",
        "Sales", "Cost", "Gross_Profit", "Gross Margin (%)", "Profit per Unit ($)",
        "Revenue Contribution (%)", "Profit Contribution (%)", "Margin Risk Flag"
    ]]
    st.dataframe(
        leaderboard.style.format({
            "Sales": "${:,.2f}",
            "Cost": "${:,.2f}",
            "Gross_Profit": "${:,.2f}",
            "Gross Margin (%)": "{:.2f}%",
            "Profit per Unit ($)": "${:.2f}",
            "Revenue Contribution (%)": "{:.2f}%",
            "Profit Contribution (%)": "{:.2f}%"
        }),
        use_container_width=True
    )
    st.download_button(
        "⬇️ Download Filtered SKU Scorecard (CSV)",
        data=leaderboard.to_csv(index=False).encode("utf-8"),
        file_name="nassau_filtered_product_scorecard.csv",
        mime="text/csv"
    )

# =========================================================
# MODULE 2: DIVISION PERFORMANCE DASHBOARD
# =========================================================
with tab2:
    st.subheader("Division Financial Efficiency, Revenue vs. Profit & Margin Distribution")

    div_df = (
        filtered_df.groupby("Division", as_index=False)
        .agg(
            Orders=("Order ID", "nunique"),
            SKUs=("Product ID", "nunique"),
            Units=("Units", "sum"),
            Sales=("Sales", "sum"),
            Cost=("Cost", "sum"),
            Gross_Profit=("Gross Profit", "sum")
        )
    )
    div_df["Weighted Margin (%)"] = (div_df["Gross_Profit"] / div_df["Sales"]) * 100
    div_df["Profit per Unit ($)"] = div_df["Gross_Profit"] / div_df["Units"]
    div_df["Revenue Share (%)"] = (div_df["Sales"] / total_sales) * 100
    div_df["Profit Share (%)"] = (div_df["Gross_Profit"] / total_profit) * 100
    div_df["Share Gap (Profit - Rev %)"] = div_df["Profit Share (%)"] - div_df["Revenue Share (%)"]

    monthly_div = (
        filtered_df.groupby(["Order Month", "Division"], as_index=False)
        .agg(Sales=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum"))
    )
    monthly_div["Monthly Margin (%)"] = (monthly_div["Gross_Profit"] / monthly_div["Sales"]) * 100
    vol_div = monthly_div.groupby("Division")["Monthly Margin (%)"].std().reset_index(name="Margin Volatility (Std %)")
    div_df = div_df.merge(vol_div, on="Division", how="left")

    d1, d2 = st.columns(2)
    with d1:
        div_share_melt = div_df.melt(
            id_vars="Division",
            value_vars=["Revenue Share (%)", "Profit Share (%)"],
            var_name="Metric",
            value_name="Percentage (%)"
        )
        fig_div_comp = px.bar(
            div_share_melt,
            x="Division",
            y="Percentage (%)",
            color="Metric",
            barmode="group",
            text_auto=".2f",
            title="Revenue Share vs. Profit Share Imbalance by Division (%)"
        )
        st.plotly_chart(fig_div_comp, use_container_width=True)

    with d2:
        fig_div_dist = px.box(
            monthly_div,
            x="Division",
            y="Monthly Margin (%)",
            color="Division",
            points="all",
            title="Monthly Gross Margin Distribution & Volatility by Division (%)"
        )
        st.plotly_chart(fig_div_dist, use_container_width=True)

    fig_div_trend = px.line(
        monthly_div,
        x="Order Month",
        y="Monthly Margin (%)",
        color="Division",
        markers=True,
        title="Monthly Gross Margin Trend Over Time by Division (%)"
    )
    fig_div_trend.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_div_trend, use_container_width=True)

    st.dataframe(
        div_df.sort_values("Gross_Profit", ascending=False).style.format({
            "Sales": "${:,.2f}",
            "Cost": "${:,.2f}",
            "Gross_Profit": "${:,.2f}",
            "Weighted Margin (%)": "{:.2f}%",
            "Profit per Unit ($)": "${:.2f}",
            "Revenue Share (%)": "{:.2f}%",
            "Profit Share (%)": "{:.2f}%",
            "Share Gap (Profit - Rev %)": "{:+.2f}%",
            "Margin Volatility (Std %)": "{:.2f}%"
        }),
        use_container_width=True
    )

# =========================================================
# MODULE 3: COST VS. MARGIN DIAGNOSTICS
# =========================================================
with tab3:
    st.subheader("Cost-Sales Scatter Analysis & Automated Margin Risk Flags")

    corr_val = filtered_df["Cost"].corr(filtered_df["Sales"])
    st.caption(f"Transaction-level Cost-to-Sales Pearson Correlation ($r$): **{corr_val:.3f}**")

    fig_scatter = px.scatter(
        prod_df,
        x="Sales",
        y="Cost",
        size="Gross_Profit",
        color="Margin Risk Flag",
        hover_name="Product Name",
        hover_data={
            "Division": True,
            "Gross_Profit": ":$,.2f",
            "Gross Margin (%)": ":.2f",
            "Profit per Unit ($)": ":$.2f"
        },
        size_max=45,
        title="Manufacturing Cost vs. Sales Scatter (Closer to Red Break-Even Line = Higher Risk)",
        labels={"Sales": "Total Sales ($)", "Cost": "Total Manufacturing Cost ($)"}
    )
    max_xy = max(prod_df["Sales"].max(), prod_df["Cost"].max()) * 1.05
    fig_scatter.add_trace(
        go.Scatter(
            x=[0, max_xy],
            y=[0, max_xy],
            mode="lines",
            name="Break-Even Line (Cost = Sales, 0% Margin)",
            line=dict(color="red", dash="dash")
        )
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

    flagged_df = prod_df[prod_df["Gross Margin (%)"] < margin_threshold].sort_values("Gross Margin (%)")
    st.markdown(f"### ⚠️ Flagged Products Below {margin_threshold:.0f}% Margin Threshold ({len(flagged_df)} SKUs)")
    if flagged_df.empty:
        st.success(f"All visible products meet or exceed the {margin_threshold:.0f}% gross margin threshold.")
    else:
        st.dataframe(
            flagged_df[[
                "Product Name", "Division", "Factory", "Units", "Sales", "Cost",
                "Gross_Profit", "Gross Margin (%)", "Profit per Unit ($)", "Margin Risk Flag"
            ]].style.format({
                "Sales": "${:,.2f}",
                "Cost": "${:,.2f}",
                "Gross_Profit": "${:,.2f}",
                "Gross Margin (%)": "{:.2f}%",
                "Profit per Unit ($)": "${:.2f}"
            }),
            use_container_width=True
        )

# =========================================================
# MODULE 4: PROFIT CONCENTRATION ANALYSIS (PARETO)
# =========================================================
with tab4:
    st.subheader("80/20 Pareto Profit Concentration & Dependency Indicators")

    prof_pareto = prod_df.sort_values("Gross_Profit", ascending=False).copy()
    prof_pareto["Cumulative Profit ($)"] = prof_pareto["Gross_Profit"].cumsum()
    prof_pareto["Cumulative Profit (%)"] = (prof_pareto["Cumulative Profit ($)"] / total_profit) * 100

    rev_pareto = prod_df.sort_values("Sales", ascending=False).copy()
    rev_pareto["Cumulative Revenue (%)"] = (rev_pareto["Sales"].cumsum() / total_sales) * 100

    skus_80_prof = int((prof_pareto["Cumulative Profit (%)"] < 80).sum() + 1)
    skus_80_rev = int((rev_pareto["Cumulative Revenue (%)"] < 80).sum() + 1)
    top5_prof_share = prof_pareto.head(5)["Profit Contribution (%)"].sum()

    state_dep = (
        filtered_df.groupby(["State/Province", "Region"], as_index=False)
        .agg(Order_Lines=("Row ID", "count"), Sales=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum"))
        .sort_values("Sales", ascending=False)
    )
    state_dep["Sales Share (%)"] = (state_dep["Sales"] / total_sales) * 100
    top3_states_share = state_dep.head(3)["Sales Share (%)"].sum()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("SKUs Driving ≥80% Profit", f"{skus_80_prof} of {len(prod_df)} ({skus_80_prof/len(prod_df)*100:.1f}%)")
    m2.metric("SKUs Driving ≥80% Revenue", f"{skus_80_rev} of {len(prod_df)} ({skus_80_rev/len(prod_df)*100:.1f}%)")
    m3.metric("Top 5 SKUs Profit Dependency", f"{top5_prof_share:.2f}%")
    m4.metric("Top 3 States Revenue Dependency", f"{top3_states_share:.2f}%")

    fig_pareto = go.Figure()
    fig_pareto.add_trace(
        go.Bar(
            x=prof_pareto["Product Name"],
            y=prof_pareto["Gross_Profit"],
            name="Gross Profit ($)",
            marker_color="#2B5B84"
        )
    )
    fig_pareto.add_trace(
        go.Scatter(
            x=prof_pareto["Product Name"],
            y=prof_pareto["Cumulative Profit (%)"],
            name="Cumulative Profit (%)",
            yaxis="y2",
            mode="lines+markers",
            marker_color="#E63946",
            line=dict(width=3)
        )
    )
    fig_pareto.add_hline(y=80, line_dash="dot", line_color="green", yref="y2", annotation_text="80% Pareto Threshold")
    fig_pareto.update_layout(
        title="SKU Gross Profit Pareto Concentration Curve",
        yaxis=dict(title="Gross Profit ($)"),
        yaxis2=dict(title="Cumulative Profit (%)", overlaying="y", side="right", range=[0, 105]),
        xaxis_tickangle=-40,
        legend=dict(x=0.72, y=0.22)
    )
    st.plotly_chart(fig_pareto, use_container_width=True)

    st.markdown("### Top 10 High-Demand States (Geographic Dependency Indicators)")
    fig_states = px.bar(
        state_dep.head(10),
        x="State/Province",
        y="Sales",
        color="Region",
        text=state_dep.head(10)["Sales Share (%)"].map(lambda x: f"{x:.1f}%"),
        hover_data={"Order_Lines": True, "Gross_Profit": ":$,.2f"},
        title="Top 10 States by Sales & Revenue Share (%)"
    )
    fig_states.update_traces(textposition="outside")
    st.plotly_chart(fig_states, use_container_width=True)

# =========================================================
# MODULE 5: FACTORY LOCATION MAP & CORRELATION HEATMAP
# =========================================================
with tab5:
    st.subheader("U.S. Manufacturing Footprint (Labeled World Map) & Product-Factory Correlation")

    fac_df = (
        prod_df.groupby("Factory", as_index=False)
        .agg(
            Assigned_SKUs=("Product Name", "nunique"),
            Units=("Units", "sum"),
            Sales=("Sales", "sum"),
            Cost=("Cost", "sum"),
            Gross_Profit=("Gross_Profit", "sum")
        )
    )
    fac_df["Portfolio Margin (%)"] = (fac_df["Gross_Profit"] / fac_df["Sales"]) * 100
    fac_df["Profit Share (%)"] = (fac_df["Gross_Profit"] / total_profit) * 100
    fac_df = fac_df.merge(factories_df, on="Factory", how="inner")

    f1, f2 = st.columns([1.15, 1])

    with f1:
        st.markdown("#### 🌍 Interactive Factory Location Map")
        m = folium.Map(
            location=[39.8283, -98.5795],
            zoom_start=4,
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
            attr="Esri WorldStreetMap"
        )
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
            attr="Esri WorldTopoMap",
            name="Terrain + Place Labels"
        ).add_to(m)

        sat_group = folium.FeatureGroup(name="Satellite + Place Labels", show=False)
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri WorldImagery"
        ).add_to(sat_group)
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
            attr="Esri Boundaries & Places",
            overlay=True
        ).add_to(sat_group)
        sat_group.add_to(m)

        for _, row in fac_df.iterrows():
            pin_color = (
                "green" if row["Portfolio Margin (%)"] >= 60
                else ("orange" if row["Portfolio Margin (%)"] >= 40 else "red")
            )
            popup_html = f"""
            <div style="font-family: Arial; width: 215px;">
                <h4 style="margin-bottom:4px; color:#1f4e79;">🏭 {row['Factory']}</h4>
                <b>State:</b> {row['State']}<br>
                <b>Assigned SKUs:</b> {row['Assigned_SKUs']}<br>
                <b>Units Sold:</b> {int(row['Units']):,}<br>
                <b>Sales:</b> ${row['Sales']:,.2f}<br>
                <b>Gross Profit:</b> ${row['Gross_Profit']:,.2f}<br>
                <b>Profit Share:</b> {row['Profit Share (%)']:.2f}%<br>
                <b>Margin:</b> {row['Portfolio Margin (%)']:.2f}%
            </div>
            """
            folium.Marker(
                location=[row["Latitude"], row["Longitude"]],
                popup=folium.Popup(popup_html, max_width=245),
                tooltip=f"{row['Factory']} (${row['Gross_Profit']:,.2f} Profit)",
                icon=folium.Icon(color=pin_color, icon="industry", prefix="fa")
            ).add_to(m)

            folium.CircleMarker(
                location=[row["Latitude"], row["Longitude"]],
                radius=max(8, row["Profit Share (%)"] * 0.55),
                color=pin_color,
                fill=True,
                fill_opacity=0.25
            ).add_to(m)

        folium.LayerControl().add_to(m)
        st_folium(m, width=None, height=470, returned_objects=[])

    with f2:
        st.markdown("#### 🔥 Product vs. Factory Correlation Heatmap")
        heatmap_metric = st.selectbox(
            "Select Metric for Heatmap",
            options=["Gross_Profit", "Sales", "Gross Margin (%)", "Units"],
            index=0
        )
        pf_pivot = prod_df.pivot_table(
            index="Product Name",
            columns="Factory",
            values=heatmap_metric,
            fill_value=0
        )
        pf_pivot = pf_pivot.loc[prod_df.sort_values("Gross_Profit", ascending=False)["Product Name"]]

        fig_hm = px.imshow(
            pf_pivot,
            text_auto=".1f" if heatmap_metric == "Gross Margin (%)" else ",.0f",
            aspect="auto",
            color_continuous_scale="YlGnBu",
            title=f"Product vs. Factory ({heatmap_metric})"
        )
        fig_hm.update_layout(height=420)
        st.plotly_chart(fig_hm, use_container_width=True)

    st.dataframe(
        fac_df.sort_values("Gross_Profit", ascending=False)[[
            "Factory", "State", "Assigned_SKUs", "Units", "Sales", "Cost",
            "Gross_Profit", "Portfolio Margin (%)", "Profit Share (%)"
        ]].style.format({
            "Sales": "${:,.2f}",
            "Cost": "${:,.2f}",
            "Gross_Profit": "${:,.2f}",
            "Portfolio Margin (%)": "{:.2f}%",
            "Profit Share (%)": "{:.2f}%"
        }),
        use_container_width=True
    )
