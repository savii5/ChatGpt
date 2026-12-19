import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from modules.data_manager import (
    load_data, save_demo_data, validate_sales, validate_inventory, validate_suppliers
)
from modules.forecasting import monthly_demand, forecast_demand, backtest_mape
from modules.inventory import build_inventory_recommendations
from modules.supplier import score_suppliers
from modules.analytics import calculate_kpis

st.set_page_config(page_title="OpenSupply | Supply Chain Intelligence",
                   page_icon="📦", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f5f7fb; }
[data-testid="stSidebar"] { background: #101b31; }
[data-testid="stSidebar"] * { color: #e7edf8 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding: 8px 10px; border-radius: 8px; }
h1,h2,h3 { font-family: 'Manrope', sans-serif !important; color: #17243b; }
.hero { background: linear-gradient(115deg,#13233f,#203f68); padding: 25px 28px;
        border-radius: 16px; color: white; margin-bottom: 22px; }
.hero h1 { color: white !important; font-size: 30px; margin: 0 0 5px 0; }
.hero p { color: #cbd8eb; margin: 0; }
.kpi { background: white; border: 1px solid #e8edf5; border-radius: 13px;
       padding: 17px 18px; min-height: 112px; box-shadow: 0 2px 8px rgba(20,40,70,.03); }
.kpi-label { color: #718096; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; }
.kpi-value { color: #17243b; font-family: 'Manrope'; font-size: 27px; font-weight: 800; margin-top: 8px; }
.kpi-note { color: #8290a4; font-size: 11px; margin-top: 2px; }
.section-note { color: #718096; font-size: 13px; margin-top: -10px; }
div[data-testid="stMetric"] { background: white; padding: 15px; border: 1px solid #e8edf5; border-radius: 12px; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] { background: white; border-radius: 8px 8px 0 0; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def get_default_data():
    try:
        return load_data()
    except Exception:
        return save_demo_data()

def money(value):
    return f"€{value:,.0f}"

sales, inventory, suppliers = get_default_data()
sales = validate_sales(sales)
inventory = validate_inventory(inventory)
suppliers = validate_suppliers(suppliers)

with st.sidebar:
    st.markdown("## 📦 OpenSupply")
    st.caption("SUPPLY CHAIN INTELLIGENCE")
    page = st.radio("WORKSPACE", ["Overview", "Demand Forecasting", "Inventory Optimisation",
                                  "Supplier Performance", "Data Manager"], label_visibility="collapsed")
    st.divider()
    st.caption("OPEN-SOURCE EDITION · v1.0.0")
    st.caption("Built for smarter supply chain decisions.")

supplier_scores = score_suppliers(suppliers)
recommendations = build_inventory_recommendations(sales, inventory)
kpis = calculate_kpis(sales, inventory, supplier_scores)

def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def kpi_card(label, value, note=""):
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',
                unsafe_allow_html=True)

if page == "Overview":
    hero("Supply chain control tower", "A unified view of demand, inventory health and supplier performance.")
    cols = st.columns(4)
    with cols[0]: kpi_card("Units sold", f'{kpis["units_sold"]:,}', "Across available sales history")
    with cols[1]: kpi_card("Inventory value", money(kpis["inventory_value"]), "At current unit cost")
    with cols[2]: kpi_card("Active SKUs", f'{kpis["skus"]:,}', "Products in inventory master")
    with cols[3]: kpi_card("Average supplier score", f'{kpis["supplier_score"]:.1f}/100', "Weighted performance index")
    st.write("")
    left, right = st.columns([1.55, 1])
    with left:
        st.subheader("Demand trend")
        trend = sales.groupby("date", as_index=False)["quantity"].sum()
        fig = px.area(trend, x="date", y="quantity", template="plotly_white",
                      labels={"date": "Month", "quantity": "Units sold"})
        fig.update_traces(line_color="#3578c8", fillcolor="rgba(53,120,200,.13)")
        fig.update_layout(height=330, margin=dict(l=10,r=10,t=15,b=10), yaxis_title="Units")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Inventory health")
        counts = recommendations["status"].value_counts().reindex(["Healthy","Reorder","Critical"], fill_value=0).reset_index()
        counts.columns = ["Status","SKUs"]
        fig = px.pie(counts, names="Status", values="SKUs", hole=.62,
                     color="Status", color_discrete_map={"Healthy":"#2ca58d","Reorder":"#f2b84b","Critical":"#e36b6b"})
        fig.update_layout(height=330, margin=dict(l=5,r=5,t=10,b=10), legend_title="")
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Priority actions")
    urgent = recommendations[recommendations["status"] != "Healthy"].sort_values("suggested_order_qty", ascending=False)
    if urgent.empty:
        st.success("No immediate replenishment actions based on the current parameters.")
    else:
        st.dataframe(urgent[["sku","product","on_hand","reorder_point","suggested_order_qty","status"]],
                     use_container_width=True, hide_index=True)
    st.caption("Planning estimates only. Validate recommendations against business rules and operational constraints.")

elif page == "Demand Forecasting":
    hero("Demand forecasting", "Explore historical demand and generate short-term planning forecasts.")
    sku = st.selectbox("Select product", inventory["sku"].tolist(),
                       format_func=lambda x: f'{x} — {inventory.loc[inventory["sku"] == x, "product"].iloc[0]}')
    c1, c2 = st.columns(2)
    with c1: horizon = st.slider("Forecast horizon (months)", 1, 12, 3)
    with c2: method = st.selectbox("Forecasting method", ["Holt-Winters", "Moving Average", "Exponential Smoothing"])
    history = monthly_demand(sales, sku)
    forecast = forecast_demand(sales, sku, horizon, method)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=history.index, y=history.values, name="Actual demand",
                             mode="lines+markers", line=dict(color="#3578c8", width=3)))
    fig.add_trace(go.Scatter(x=forecast["date"], y=forecast["forecast"], name="Forecast",
                             mode="lines+markers", line=dict(color="#ed9b40", width=3, dash="dash")))
    fig.update_layout(template="plotly_white", height=390, margin=dict(l=10,r=10,t=25,b=10),
                      xaxis_title="Month", yaxis_title="Units", legend=dict(orientation="h", y=1.12))
    st.plotly_chart(fig, use_container_width=True)
    mape = backtest_mape(sales, sku, "Moving Average" if method == "Moving Average" else "Holt-Winters")
    a, b, c = st.columns(3)
    with a: st.metric("Average historical demand", f"{history.mean():,.0f} units/month")
    with b: st.metric("Forecast total", f'{forecast["forecast"].sum():,.0f} units')
    with c: st.metric("Backtest MAPE", "N/A" if pd.isna(mape) else f"{mape:.1f}%")
    st.subheader("Forecast output")
    st.dataframe(forecast, use_container_width=True, hide_index=True)
    st.download_button("⬇ Download forecast CSV", forecast.to_csv(index=False).encode("utf-8"),
                       file_name=f"{sku.lower()}_forecast.csv", mime="text/csv")
    st.info("Forecasts are statistical estimates based on historical sales. MAPE is a backtest indicator, not a guarantee of future accuracy.")

elif page == "Inventory Optimisation":
    hero("Inventory optimisation", "Estimate safety stock, reorder points and replenishment quantities.")
    service = st.select_slider("Target service level", options=[0.90, 0.95, 0.975, 0.99], value=0.95,
                               format_func=lambda x: f"{x*100:g}%")
    recommendations = build_inventory_recommendations(sales, inventory, service)
    a,b,c = st.columns(3)
    with a: st.metric("SKUs requiring action", int((recommendations["status"] != "Healthy").sum()))
    with b: st.metric("Suggested replenishment", f'{recommendations["suggested_order_qty"].sum():,} units')
    with c: st.metric("Inventory value", money(recommendations["inventory_value"].sum()))
    st.subheader("Replenishment recommendations")
    status_filter = st.multiselect("Filter by status", ["Critical","Reorder","Healthy"],
                                   default=["Critical","Reorder","Healthy"])
    view = recommendations[recommendations["status"].isin(status_filter)]
    st.dataframe(view, use_container_width=True, hide_index=True,
                 column_config={"inventory_value": st.column_config.NumberColumn(format="€%.2f")})
    st.download_button("⬇ Download replenishment plan", view.to_csv(index=False).encode("utf-8"),
                       file_name="opensupply_replenishment_plan.csv", mime="text/csv")
    st.caption("Safety stock uses a normal-demand approximation. Actual policy should account for MOQ, pack sizes, review cycles, seasonality and demand intermittency.")

elif page == "Supplier Performance":
    hero("Supplier performance", "Compare supplier reliability, quality and cost competitiveness.")
    st.subheader("Supplier scorecard")
    fig = px.bar(supplier_scores, x="supplier", y="supplier_score", color="performance",
                 text="supplier_score", range_y=[0,100], template="plotly_white",
                 color_discrete_map={"Excellent":"#2ca58d","Good":"#e5ad46","Needs attention":"#dc7777"})
    fig.update_layout(height=340, margin=dict(l=10,r=10,t=20,b=10), xaxis_title="", yaxis_title="Weighted score")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(supplier_scores, use_container_width=True, hide_index=True)
    st.download_button("⬇ Download supplier scorecard", supplier_scores.to_csv(index=False).encode("utf-8"),
                       file_name="opensupply_supplier_scorecard.csv", mime="text/csv")
    st.caption("Score weights: on-time delivery 40%, quality 40%, cost competitiveness 20%. Cost index 100 represents the benchmark.")

else:
    hero("Data manager", "Use the included sample data or upload your own CSV files.")
    st.info("Required schemas are shown below. Uploading a file replaces that dataset for this session only.")
    with st.expander("Required CSV formats"):
        st.code("sales.csv: date, sku, quantity\ninventory.csv: sku, product, on_hand, lead_time_days, unit_cost\nsuppliers.csv: supplier, on_time_pct, quality_pct, cost_index")
    up1 = st.file_uploader("Upload sales.csv", type="csv", key="sales_upload")
    up2 = st.file_uploader("Upload inventory.csv", type="csv", key="inventory_upload")
    up3 = st.file_uploader("Upload suppliers.csv", type="csv", key="supplier_upload")
    try:
        if up1 is not None:
            sales = validate_sales(pd.read_csv(up1))
        if up2 is not None:
            inventory = validate_inventory(pd.read_csv(up2))
        if up3 is not None:
            suppliers = validate_suppliers(pd.read_csv(up3))
        if any(x is not None for x in [up1,up2,up3]):
            st.success("Uploaded datasets validated and loaded for this session.")
            st.write("Sales preview"); st.dataframe(sales.head(), use_container_width=True)
            st.write("Inventory preview"); st.dataframe(inventory.head(), use_container_width=True)
            st.write("Supplier preview"); st.dataframe(suppliers.head(), use_container_width=True)
    except Exception as exc:
        st.error(f"Could not load uploaded data: {exc}")
    st.warning("Uploads are session-only. To persist your own data, replace the CSV files in the repository's data/ directory.")

st.divider()
st.caption("OpenSupply is an open-source planning aid. It does not replace professional judgement, ERP controls or validated supply-chain policies.")
