"""
LiiS Circular Economy Simulator
Interactive dashboard with stakeholder-specific views.

Run with: streamlit run app.py
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from pathlib import Path
import yaml
import plotly.io as pio

# Set Plotly to dark theme
pio.templates.default = "plotly_dark"

# Page config
st.set_page_config(
    page_title="LiiS Simulator",
    page_icon="♻️",
    layout="wide",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a472a 0%, #2ecc71 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 20px rgba(46, 204, 113, 0.3);
    }
    .main-header h1 { color: white; margin: 0; font-size: 2rem; }
    .main-header p { color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0; }
    [data-testid="stMetricValue"] { font-size: 1.8rem; }
    .stMarkdown h2 { border-bottom: 2px solid #2ecc71; padding-bottom: 0.5rem; }
    [data-testid="stImage"] { border-radius: 10px; background: #1a1f2e; padding: 10px; }
    .stSuccess, .stInfo { border-radius: 8px; }
    .stDataFrame { border-radius: 8px; }
    .streamlit-expanderHeader { border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>♻️ LiiS Circular Economy Simulator</h1>
    <p>Explore how product configurations affect CTI metrics and profitability</p>
</div>
""", unsafe_allow_html=True)


# Load product configs
def load_products():
    products = {}
    products_dir = Path("products")
    for product_dir in products_dir.iterdir():
        if product_dir.is_dir():
            config_path = product_dir / "config.yaml"
            if config_path.exists():
                products[product_dir.name] = yaml.safe_load(config_path.read_text())
    return products


products = load_products()

# ============================================================
# SIDEBAR - Product Selection & View Selection
# ============================================================
st.sidebar.header("Product Selection")
selected_product = st.sidebar.selectbox(
    "Choose a product",
    options=list(products.keys()),
    format_func=lambda x: products[x]["product"]["name"],
)
config = products[selected_product]

st.sidebar.markdown("---")
st.sidebar.header("View")
selected_view = st.sidebar.radio(
    "Select stakeholder view",
    options=["Strategy", "Design", "Logistics", "Sourcing", "Market"],
    index=0,
    help="Each view shows relevant controls and insights"
)

st.sidebar.markdown("---")

# ============================================================
# TAB-SPECIFIC SIDEBAR CONTROLS
# ============================================================

# Initialize all values with defaults from config
product_info = config["product"]
retail_price = product_info.get("retail_price", 0)
lease_term = config["pricing"]["lease_term_months"]
max_cycles = config["design"]["max_cycles"]

# Default values
default_lease_price = config["pricing"]["lease_monthly"]
default_return_rate = config["return_assumptions"]["return_rate"]
default_refurb_pct = config["return_assumptions"]["grade_distribution"]["b"] + config["return_assumptions"]["grade_distribution"].get("c", 0.05)
default_mfg_cost = config["costs"]["manufacturing_unit_cost"]
default_avg_refurb = (config["costs"]["refurbishment"]["grade_a"] * 0.7 + config["costs"]["refurbishment"]["grade_b"] * 0.3)
default_logistics = config["costs"]["logistics"]["delivery"] + config["costs"]["logistics"]["return"]

# Session state for shared values across views
if "lease_price" not in st.session_state:
    st.session_state.lease_price = default_lease_price
if "mfg_cost" not in st.session_state:
    st.session_state.mfg_cost = default_mfg_cost
if "return_rate" not in st.session_state:
    st.session_state.return_rate = default_return_rate
if "refurb_needed_pct" not in st.session_state:
    st.session_state.refurb_needed_pct = default_refurb_pct
if "avg_refurb_cost" not in st.session_state:
    st.session_state.avg_refurb_cost = int(default_avg_refurb)
if "logistics" not in st.session_state:
    st.session_state.logistics = default_logistics
if "max_cycles_override" not in st.session_state:
    st.session_state.max_cycles_override = max_cycles

# Strategy view session state (simplified C-Level view)
if "strategy_portfolio" not in st.session_state:
    st.session_state.strategy_portfolio = 300
if "strategy_monthly_lease" not in st.session_state:
    st.session_state.strategy_monthly_lease = 250
if "strategy_mfg_cost" not in st.session_state:
    st.session_state.strategy_mfg_cost = 2500
if "strategy_reuse_cycles" not in st.session_state:
    st.session_state.strategy_reuse_cycles = 3
if "strategy_customer_base" not in st.session_state:
    st.session_state.strategy_customer_base = 1000

# Render sidebar based on selected view
if selected_view == "Strategy":
    st.sidebar.header("💼 Portfolio Parameters")
    st.sidebar.caption("Adjust to see impact on profitability")

    st.session_state.strategy_portfolio = st.sidebar.slider(
        "Product Portfolio", 50, 1000, st.session_state.strategy_portfolio, step=50,
        help="Number of units in your fleet"
    )
    st.session_state.strategy_monthly_lease = st.sidebar.slider(
        "Monthly Lease Price", 250, 650, st.session_state.strategy_monthly_lease, step=25,
        format="%d NOK", help="What customers pay per month"
    )
    st.session_state.strategy_mfg_cost = st.sidebar.slider(
        "Manufacturing Cost", 2500, 7500, st.session_state.strategy_mfg_cost, step=250,
        format="%d NOK", help="Cost to produce one unit"
    )
    st.session_state.strategy_reuse_cycles = st.sidebar.slider(
        "Reuse Cycles", 2, 10, st.session_state.strategy_reuse_cycles,
        help="How many families use each product"
    )

    # Keep EUR values in sync for other views
    st.session_state.lease_price = st.session_state.strategy_monthly_lease // 10
    st.session_state.mfg_cost = st.session_state.strategy_mfg_cost // 10

elif selected_view == "Design":
    st.sidebar.header("🎨 Design Controls")
    refurb_pct = st.sidebar.slider(
        "Products Needing Repair", 5, 50, int(st.session_state.refurb_needed_pct * 100), format="%d%%"
    )
    st.session_state.refurb_needed_pct = refurb_pct / 100
    return_rate_pct = st.sidebar.slider(
        "Return Rate", 50, 100, int(st.session_state.return_rate * 100), format="%d%%"
    )
    st.session_state.return_rate = return_rate_pct / 100

elif selected_view == "Logistics":
    st.sidebar.header("🚚 Logistics Controls")
    return_rate_pct = st.sidebar.slider(
        "Return Rate", 50, 100, int(st.session_state.return_rate * 100), format="%d%%"
    )
    st.session_state.return_rate = return_rate_pct / 100
    refurb_pct = st.sidebar.slider(
        "Products Needing Repair", 5, 50, int(st.session_state.refurb_needed_pct * 100), format="%d%%"
    )
    st.session_state.refurb_needed_pct = refurb_pct / 100
    st.session_state.logistics = st.sidebar.slider(
        "Logistics (per cycle)", 5, 40, st.session_state.logistics, format="€%d"
    )
    st.session_state.avg_refurb_cost = st.sidebar.slider(
        "Avg. Refurbishment Cost", 10, 80, st.session_state.avg_refurb_cost, format="€%d"
    )

elif selected_view == "Sourcing":
    st.sidebar.header("📦 Sourcing Controls")
    st.session_state.mfg_cost = st.sidebar.slider(
        "Manufacturing Cost", 50, 250, st.session_state.mfg_cost, step=10, format="€%d"
    )

elif selected_view == "Market":
    st.sidebar.header("📈 Market Controls")
    st.session_state.lease_price = st.sidebar.slider(
        "Monthly Lease Price", 10, 60, st.session_state.lease_price, format="€%d"
    )

# ============================================================
# DERIVED VALUES (used across all views)
# ============================================================
lease_price = st.session_state.lease_price
mfg_cost = st.session_state.mfg_cost
return_rate = st.session_state.return_rate
refurb_needed_pct = st.session_state.refurb_needed_pct
avg_refurb_cost = st.session_state.avg_refurb_cost
logistics = st.session_state.logistics
max_cycles = st.session_state.max_cycles_override

grade_a_pct = 1.0 - refurb_needed_pct - 0.05
grade_b_pct = refurb_needed_pct
grade_c_pct = 0.05

eolrr = return_rate * (grade_a_pct + grade_b_pct)
new_unit_cost = mfg_cost + logistics
refurb_unit_cost = avg_refurb_cost + logistics
revenue_per_customer = lease_price * lease_term
total_lease_cost = lease_price * lease_term

refurb_a = int(avg_refurb_cost * 0.4)
refurb_b = int(avg_refurb_cost * 1.8)

# Executive Summary calculations
lifecycle_revenue = max_cycles * revenue_per_customer
lifecycle_cost = new_unit_cost + (max_cycles - 1) * refurb_unit_cost
lifecycle_profit = lifecycle_revenue - lifecycle_cost
operating_margin = (lifecycle_profit / lifecycle_revenue) * 100 if lifecycle_revenue > 0 else 0

# Model status thresholds
if operating_margin >= 30:
    model_status, status_color = "Profitable", "#2ecc71"
elif operating_margin >= 15:
    model_status, status_color = "Healthy", "#f1c40f"
elif operating_margin >= 0:
    model_status, status_color = "Break-even", "#e67e22"
else:
    model_status, status_color = "Loss", "#e74c3c"


# ============================================================
# SHARED PRODUCT HEADER & EXECUTIVE SUMMARY
# (Hidden for Strategy view - it has its own clean layout)
# ============================================================
if selected_view != "Strategy":
    header_col1, header_col2 = st.columns([1, 3])

    with header_col1:
        if "image_url" in product_info:
            st.image(product_info["image_url"], width=200)

    with header_col2:
        st.subheader(product_info["name"])
        st.caption(f"**{product_info['brand']}** | Retail: €{retail_price:,} | Lease: €{lease_price}/mo (€{total_lease_cost} total)")

    st.markdown("---")

    # Executive Summary
    st.markdown("**Executive Summary**")

    st.markdown(f'''
    <span style="background-color: {status_color}; color: white; padding: 0.3rem 0.8rem;
    border-radius: 20px; font-weight: 600; font-size: 0.85rem;">
    Model: {model_status}</span>
    <span style="color: #888; margin-left: 1rem; font-size: 0.85rem;">
    {operating_margin:.1f}% margin across {max_cycles} cycles</span>
    ''', unsafe_allow_html=True)

    kpi_cols = st.columns(5)
    with kpi_cols[0]:
        st.metric("A: Monthly Lease", f"€{lease_price}", help="Revenue driver")
    with kpi_cols[1]:
        st.metric("B: Operating Margin", f"{operating_margin:.1f}%",
                  delta="healthy" if operating_margin >= 25 else "tight",
                  help="Lifecycle profit / revenue")
    with kpi_cols[2]:
        st.metric("C: Manufacturing", f"€{mfg_cost}", help="First-cycle cost")
    with kpi_cols[3]:
        st.metric("D: Recovery Rate", f"{eolrr:.1%}", help="Enables reuse cycles")
    with kpi_cols[4]:
        st.metric("E: Max Cycles", f"{max_cycles}", help="Families per product")

    if model_status == "Loss":
        st.error("Action needed: Raise lease price, reduce costs, or increase cycles.")
    elif model_status == "Break-even":
        st.warning(f"Margin thin at {operating_margin:.1f}%. Review pricing or costs.")
    else:
        st.success(f"Strong: {operating_margin:.1f}% margin, {eolrr:.0%} recovery, {max_cycles} cycles.")

    st.markdown("---")

# ============================================================
# VIEW: STRATEGY (C-Level)
# ============================================================
if selected_view == "Strategy":
    st.header("Strategy: Portfolio Economics")
    st.markdown("*C-Level View — All values in NOK*")

    # Get Strategy slider values
    portfolio_size = st.session_state.strategy_portfolio
    monthly_lease = st.session_state.strategy_monthly_lease
    s_mfg_cost = st.session_state.strategy_mfg_cost
    reuse_cycles = st.session_state.strategy_reuse_cycles

    # ============================================================
    # CALCULATIONS
    # ============================================================
    lease_term_months = 12  # Each cycle is 12 months
    logistics_per_cycle = 150  # NOK - pickup + delivery per cycle
    repair_per_cycle = 200  # NOK - average repair/refurb per cycle

    # Per-product economics
    revenue_per_product = monthly_lease * lease_term_months * reuse_cycles
    total_cost_per_product = s_mfg_cost + (logistics_per_cycle + repair_per_cycle) * reuse_cycles
    blended_cost_per_product = total_cost_per_product / reuse_cycles
    profit_per_product = revenue_per_product - total_cost_per_product
    operating_margin_strat = (profit_per_product / revenue_per_product) * 100 if revenue_per_product > 0 else 0

    # Portfolio level
    revenue_portfolio = portfolio_size * revenue_per_product
    profit_portfolio = portfolio_size * profit_per_product
    blended_cost_portfolio = portfolio_size * blended_cost_per_product

    # Break-even calculation (months)
    monthly_revenue_portfolio = portfolio_size * monthly_lease
    monthly_cost_portfolio = portfolio_size * (repair_per_cycle / lease_term_months)
    initial_investment = portfolio_size * s_mfg_cost

    breakeven_month = None
    cumulative = -initial_investment
    for month in range(1, 121):
        if month % lease_term_months == 0:
            cumulative -= portfolio_size * logistics_per_cycle
        cumulative += monthly_revenue_portfolio - monthly_cost_portfolio
        if cumulative >= 0 and breakeven_month is None:
            breakeven_month = month
            break

    # Linear model comparison
    linear_margin = 0.20
    linear_breakeven_months = 24  # Typical retail payback

    # ============================================================
    # TIER 1: PRIMARY METRICS (Hero)
    # ============================================================
    st.markdown('<p style="color: #888; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px;">Primary Metrics</p>', unsafe_allow_html=True)

    hero_col1, hero_col2 = st.columns(2)

    with hero_col1:
        be_display = f"{breakeven_month}" if breakeven_month else "> 120"
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%); padding: 1.5rem; border-radius: 12px; border-left: 4px solid #2ecc71;">
            <p style="color: #888; margin: 0; font-size: 0.9rem;">BREAK EVEN</p>
            <h2 style="color: #2ecc71; margin: 0.3rem 0; font-size: 2.5rem;">{be_display} MONTHS</h2>
            <p style="color: #666; margin: 0; font-size: 0.85rem;">For entire portfolio of {portfolio_size:,} units</p>
        </div>
        """, unsafe_allow_html=True)

    with hero_col2:
        profit_color = "#2ecc71" if profit_portfolio > 0 else "#e74c3c"
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%); padding: 1.5rem; border-radius: 12px; border-left: 4px solid {profit_color};">
            <p style="color: #888; margin: 0; font-size: 0.9rem;">TOTAL PORTFOLIO PROFIT</p>
            <h2 style="color: {profit_color}; margin: 0.3rem 0; font-size: 2.5rem;">{profit_portfolio:,.0f} NOK</h2>
            <p style="color: #666; margin: 0; font-size: 0.85rem;">Net revenue across {portfolio_size:,} units over {reuse_cycles} cycles</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ============================================================
    # TIER 2: SUPPORTING METRICS
    # ============================================================
    st.markdown('<p style="color: #888; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px;">Unit Economics</p>', unsafe_allow_html=True)

    metric_col1, metric_col2, metric_col3 = st.columns(3)

    with metric_col1:
        st.metric("Revenue per Product", f"{revenue_per_product:,.0f} NOK",
                  delta=f"{monthly_lease} × {lease_term_months}mo × {reuse_cycles} cycles")
        st.metric("Revenue per Portfolio", f"{revenue_portfolio:,.0f} NOK",
                  delta=f"{portfolio_size:,} units")

    with metric_col2:
        st.metric("Blended Cost per Product", f"{blended_cost_per_product:,.0f} NOK",
                  delta=f"Total {total_cost_per_product:,.0f} ÷ {reuse_cycles} cycles")
        st.metric("Blended Cost per Portfolio", f"{blended_cost_portfolio:,.0f} NOK",
                  delta=f"{portfolio_size:,} units")

    with metric_col3:
        margin_delta = "healthy" if operating_margin_strat >= 50 else "review pricing"
        st.metric("Operating Margin", f"{operating_margin_strat:.0f}%", delta=margin_delta)
        st.metric("Profit per Product", f"{profit_per_product:,.0f} NOK", delta="lifetime profit")

    st.markdown("---")

    # ============================================================
    # CHART 1: Break Even Comparison
    # ============================================================
    st.markdown('<p style="color: #888; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px;">Model Comparison</p>', unsafe_allow_html=True)
    st.subheader("Break Even: Circular vs Linear Model")

    comp_col1, comp_col2 = st.columns(2)

    with comp_col1:
        st.markdown(f"""
        <div style="background: #2c3e50; padding: 1.5rem; border-radius: 12px; text-align: center;">
            <p style="color: #888; margin: 0;">LINEAR MODEL</p>
            <h2 style="color: #e74c3c; margin: 0.5rem 0;">{linear_breakeven_months} MONTHS</h2>
            <p style="color: #888; margin: 0;">{linear_margin*100:.0f}% margin</p>
            <p style="color: #666; font-size: 0.8rem; margin-top: 0.5rem;">Sell once, done</p>
        </div>
        """, unsafe_allow_html=True)

    with comp_col2:
        be_text = f"{breakeven_month}" if breakeven_month else "> 120"
        st.markdown(f"""
        <div style="background: #2c3e50; padding: 1.5rem; border-radius: 12px; text-align: center; border: 2px solid #2ecc71;">
            <p style="color: #888; margin: 0;">CIRCULAR MODEL</p>
            <h2 style="color: #2ecc71; margin: 0.5rem 0;">{be_text} MONTHS</h2>
            <p style="color: #2ecc71; margin: 0;">{operating_margin_strat:.0f}% margin</p>
            <p style="color: #666; font-size: 0.8rem; margin-top: 0.5rem;">Reuse {reuse_cycles}× per product</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ============================================================
    # CHART 2: Blended Cost vs Revenue Across Cycles
    # ============================================================
    st.subheader("Cost & Revenue Trajectory by Reuse Cycles")

    cycles_range = list(range(2, 11))
    chart_data = []
    for c in cycles_range:
        rev = monthly_lease * lease_term_months * c
        total_cost = s_mfg_cost + (logistics_per_cycle + repair_per_cycle) * c
        blended = total_cost / c
        chart_data.append({"Cycles": c, "Revenue": rev, "Total Cost": total_cost, "Blended Cost": blended})

    chart_df = pd.DataFrame(chart_data)

    fig_cycles = go.Figure()
    fig_cycles.add_trace(go.Scatter(
        x=chart_df["Cycles"], y=chart_df["Revenue"],
        mode="lines+markers", name="Revenue per Product",
        line=dict(color="#2ecc71", width=3), marker=dict(size=8),
    ))
    fig_cycles.add_trace(go.Scatter(
        x=chart_df["Cycles"], y=chart_df["Blended Cost"],
        mode="lines+markers", name="Blended Cost per Product",
        line=dict(color="#e74c3c", width=3), marker=dict(size=8),
    ))
    fig_cycles.add_trace(go.Scatter(
        x=chart_df["Cycles"], y=chart_df["Total Cost"],
        mode="lines+markers", name="Total Cost per Product",
        line=dict(color="#e74c3c", width=2, dash="dot"), marker=dict(size=6), opacity=0.6,
    ))
    fig_cycles.add_vline(x=reuse_cycles, line_dash="dash", line_color="#f1c40f",
                         annotation_text=f"Current: {reuse_cycles} cycles", annotation_position="top")
    fig_cycles.update_layout(
        xaxis_title="Reuse Cycles", yaxis_title="NOK per Product",
        legend=dict(orientation="h", yanchor="bottom", y=1.02), hovermode="x unified",
    )
    st.plotly_chart(fig_cycles, use_container_width=True)

    st.info(f"**Key insight:** More cycles = lower blended cost = higher profit. At {reuse_cycles} cycles, blended cost is {blended_cost_per_product:,.0f} NOK vs {s_mfg_cost:,} NOK manufacturing cost.")

    st.markdown("---")

    # ============================================================
    # TIER 3: AT SCALE
    # ============================================================
    st.markdown('<p style="color: #888; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px;">Scale Projection</p>', unsafe_allow_html=True)
    st.subheader("At Scale: Customer Base Projection")

    scale_col1, scale_col2 = st.columns([1, 2])

    with scale_col1:
        customer_base = st.slider("Customer Base", 500, 10000, st.session_state.strategy_customer_base, step=100,
                                  help="Target number of active customers", key="customer_base_slider")
        st.session_state.strategy_customer_base = customer_base

        utilization_rate = 0.80
        fleet_needed = int(customer_base / utilization_rate)
        annual_revenue_scale = customer_base * monthly_lease * lease_term_months
        total_cost_scale = fleet_needed * blended_cost_per_product
        annual_profit_scale = annual_revenue_scale - total_cost_scale

        st.metric("Fleet Size Needed", f"{fleet_needed:,} units", delta=f"{utilization_rate*100:.0f}% utilization")
        st.metric("Annual Revenue", f"{annual_revenue_scale:,.0f} NOK", delta=f"{customer_base:,} customers")
        st.metric("Total Blended Cost", f"{total_cost_scale:,.0f} NOK", delta=f"{fleet_needed:,} units")
        st.metric("Annual Profit", f"{annual_profit_scale:,.0f} NOK",
                  delta="profit" if annual_profit_scale > 0 else "loss")

    with scale_col2:
        st.markdown("**5-Year Cumulative Profit Trajectory**")

        months = list(range(0, 61))
        cumulative_profit = []
        cumulative = -fleet_needed * s_mfg_cost
        current_util = utilization_rate

        for month in months:
            if month == 0:
                cumulative_profit.append(cumulative)
                continue
            if month > 0 and month % lease_term_months == 0:
                current_util = max(0.5, current_util - 0.10)
                cumulative -= fleet_needed * logistics_per_cycle
            active_customers = int(fleet_needed * current_util)
            monthly_rev = active_customers * monthly_lease
            monthly_cost = active_customers * (repair_per_cycle / lease_term_months)
            cumulative += monthly_rev - monthly_cost
            cumulative_profit.append(cumulative)

        fig_trajectory = go.Figure()
        fig_trajectory.add_trace(go.Scatter(
            x=months, y=cumulative_profit, mode="lines", name="Cumulative Profit",
            line=dict(color="#2ecc71", width=3), fill="tozeroy", fillcolor="rgba(46, 204, 113, 0.2)",
        ))
        fig_trajectory.add_hline(y=0, line_color="rgba(255,255,255,0.5)", line_width=1)

        for cycle_month in range(lease_term_months, 61, lease_term_months):
            fig_trajectory.add_vline(x=cycle_month, line_dash="dot", line_color="rgba(255,255,255,0.3)")

        for i, cp in enumerate(cumulative_profit):
            if cp >= 0 and i > 0:
                fig_trajectory.add_trace(go.Scatter(
                    x=[i], y=[cp], mode="markers+text", name="Breakeven",
                    marker=dict(size=12, color="#f1c40f", symbol="star"),
                    text=["Breakeven"], textposition="top center",
                ))
                break

        fig_trajectory.update_layout(
            xaxis_title="Months", yaxis_title="Cumulative Profit (NOK)",
            showlegend=False, yaxis=dict(tickformat=","),
        )
        st.plotly_chart(fig_trajectory, use_container_width=True)

        final_profit = cumulative_profit[-1]
        st.caption(f"5-year projection with {fleet_needed:,} unit fleet. Final cumulative profit: **{final_profit:,.0f} NOK**")

# ============================================================
# VIEW: DESIGN
# ============================================================
elif selected_view == "Design":
    st.header("Design: Product Design for Circularity")
    st.markdown("*For product designers and sustainability officers*")

    # Design for Circularity metrics
    st.subheader("Design Impact on Circular Economics")

    design_cols = st.columns(4)
    with design_cols[0]:
        st.metric("EoLRR", f"{eolrr:.1%}", help="End-of-Life Recovery Rate")
    with design_cols[1]:
        st.metric("Grade A Rate", f"{grade_a_pct:.0%}", help="Products needing only cleaning")
    with design_cols[2]:
        st.metric("Repair Rate", f"{grade_b_pct:.0%}", help="Products needing parts replacement")
    with design_cols[3]:
        st.metric("Scrap Rate", f"{grade_c_pct:.0%}", help="Products that can't be reused")

    st.markdown("---")

    # Grade Distribution - Design Impact framing
    st.subheader("Design Choices → Return Grades")
    st.markdown("Better design for durability and repairability reduces the repair rate and increases Grade A returns.")

    grades_df = pd.DataFrame({
        "Grade": ["A (Clean only)", "B (Repair needed)", "C (Scrap)"],
        "Percentage": [grade_a_pct * 100, grade_b_pct * 100, grade_c_pct * 100],
        "Refurb Cost": [refurb_a, refurb_b, config["costs"]["refurbishment"]["grade_c"]],
    })

    fig_grades = px.bar(
        grades_df, x="Grade", y="Percentage", color="Grade",
        color_discrete_map={"A (Clean only)": "#2ecc71", "B (Repair needed)": "#f1c40f", "C (Scrap)": "#e74c3c"},
        title="Return Grade Distribution", text="Percentage",
    )
    fig_grades.update_traces(texttemplate='%{text:.0f}%', textposition='outside')
    fig_grades.update_layout(showlegend=False, yaxis_title="% of Returns")
    st.plotly_chart(fig_grades, use_container_width=True)

    st.info(f"**Design insight:** Reducing repair rate from {grade_b_pct:.0%} to {max(5, grade_b_pct*100-10):.0f}% would save €{(grade_b_pct - max(0.05, grade_b_pct-0.10)) * refurb_b:.0f} per returned product.")

    st.markdown("---")

    # Material Composition Over Time
    st.subheader("Material Composition Over Time")
    st.markdown("How the product's material composition changes through repair cycles.")

    lifecycle_data = []
    original_material_pct = 100
    new_parts_added_pct = 0
    parts_replaced_grade_a = 0.05
    parts_replaced_grade_b = 0.20

    for cycle in range(0, max_cycles + 1):
        if cycle == 0:
            lifecycle_data.append({
                "Cycle": "New",
                "Original Material %": original_material_pct,
                "New Parts Added %": new_parts_added_pct,
            })
        else:
            parts_from_a = grade_a_pct * parts_replaced_grade_a * 100
            parts_from_b = grade_b_pct * parts_replaced_grade_b * 100
            new_parts_added_pct += parts_from_a + parts_from_b
            original_material_pct = max(0, 100 - new_parts_added_pct)

            lifecycle_data.append({
                "Cycle": f"Cycle {cycle}",
                "Original Material %": original_material_pct,
                "New Parts Added %": new_parts_added_pct,
            })

    lifecycle_df = pd.DataFrame(lifecycle_data)

    fig_materials = go.Figure()
    fig_materials.add_trace(go.Scatter(
        x=lifecycle_df["Cycle"], y=lifecycle_df["Original Material %"],
        name="Original Parts", mode="lines", fill="tozeroy",
        line=dict(color="#3498db", width=0), fillcolor="rgba(52, 152, 219, 0.7)",
    ))
    fig_materials.add_trace(go.Scatter(
        x=lifecycle_df["Cycle"],
        y=lifecycle_df["Original Material %"] + lifecycle_df["New Parts Added %"],
        name="Replacement Parts", mode="lines", fill="tonexty",
        line=dict(color="#2ecc71", width=0), fillcolor="rgba(46, 204, 113, 0.7)",
    ))
    fig_materials.update_layout(
        yaxis_title="Material Composition (%)", yaxis_range=[0, 120],
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_materials, use_container_width=True)

    final_original = lifecycle_df.iloc[-1]["Original Material %"]
    final_new = lifecycle_df.iloc[-1]["New Parts Added %"]
    st.info(f"After {max_cycles} cycles: **{final_original:.0f}%** original parts remain, **{final_new:.0f}%** replaced through repairs.")

# ============================================================
# VIEW: LOGISTICS
# ============================================================
elif selected_view == "Logistics":
    st.header("Logistics: Operations & Warehouse Planning")
    st.markdown("*For logistics managers and warehouse operations*")

    # Return assumptions summary
    st.subheader("Return Flow Assumptions")

    assumptions_cols = st.columns(4)
    with assumptions_cols[0]:
        st.metric("Return Rate", f"{return_rate:.0%}")
    with assumptions_cols[1]:
        st.metric("Grade A (Clean only)", f"{grade_a_pct:.0%}")
    with assumptions_cols[2]:
        st.metric("Grade B (Repair)", f"{grade_b_pct:.0%}")
    with assumptions_cols[3]:
        st.metric("Grade C (Scrap)", f"{grade_c_pct:.0%}")

    st.markdown("---")

    # Grade Distribution & Costs
    grade_col1, grade_col2 = st.columns(2)

    with grade_col1:
        st.subheader("Grade Distribution & Costs")

        grades_df = pd.DataFrame({
            "Grade": ["A (Reusable)", "B (Refurbish)", "C (Scrap)"],
            "Percentage": [grade_a_pct * 100, grade_b_pct * 100, grade_c_pct * 100],
            "Refurb Cost": [refurb_a, refurb_b, config["costs"]["refurbishment"]["grade_c"]],
        })

        fig_grades = px.bar(
            grades_df, x="Grade", y="Percentage", color="Grade",
            color_discrete_map={"A (Reusable)": "#2ecc71", "B (Refurbish)": "#f1c40f", "C (Scrap)": "#e74c3c"},
            title="Return Grade Distribution", text="Percentage",
        )
        fig_grades.update_traces(texttemplate='%{text:.0f}%', textposition='outside')
        fig_grades.update_layout(showlegend=False, yaxis_title="% of Returns")
        st.plotly_chart(fig_grades, use_container_width=True)

    with grade_col2:
        st.subheader("Cost per Cycle")

        cycle_costs = []
        for cycle in range(1, max_cycles + 1):
            if cycle == 1:
                cycle_costs.append({"Cycle": f"Cycle {cycle}", "Manufacturing": mfg_cost, "Refurbishment": 0, "Logistics": logistics})
            else:
                cycle_costs.append({"Cycle": f"Cycle {cycle}", "Manufacturing": 0, "Refurbishment": avg_refurb_cost, "Logistics": logistics})

        df_cycle_costs = pd.DataFrame(cycle_costs)

        fig_cycle = go.Figure()
        fig_cycle.add_trace(go.Bar(name="Manufacturing", x=df_cycle_costs["Cycle"], y=df_cycle_costs["Manufacturing"],
                                   marker_color="#3498db", text=[f"€{v:.0f}" if v > 0 else "" for v in df_cycle_costs["Manufacturing"]], textposition="inside"))
        fig_cycle.add_trace(go.Bar(name="Refurbishment", x=df_cycle_costs["Cycle"], y=df_cycle_costs["Refurbishment"],
                                   marker_color="#2ecc71", text=[f"€{v:.0f}" if v > 0 else "" for v in df_cycle_costs["Refurbishment"]], textposition="inside"))
        fig_cycle.add_trace(go.Bar(name="Logistics", x=df_cycle_costs["Cycle"], y=df_cycle_costs["Logistics"],
                                   marker_color="#9b59b6", text=[f"€{v:.0f}" for v in df_cycle_costs["Logistics"]], textposition="inside"))
        fig_cycle.update_layout(barmode="stack", yaxis_title="Cost (EUR)", legend=dict(orientation="h", yanchor="bottom", y=1.02))
        st.plotly_chart(fig_cycle, use_container_width=True)

    st.markdown(f"**Key insight:** Cycle 1 costs **€{new_unit_cost:.0f}**. Cycles 2+ cost **€{refurb_unit_cost:.0f}** ({(1-refurb_unit_cost/new_unit_cost)*100:.0f}% reduction)")

    st.markdown("---")

    # Products in Service tracking
    st.subheader("Products in Service Over Time")

    lifecycle_data = []
    starting_units = 100
    products_in_service = starting_units
    products_lost = 0

    for cycle in range(0, max_cycles + 1):
        if cycle == 0:
            lifecycle_data.append({"Cycle": "New", "Products in Service": products_in_service, "Products Lost": products_lost})
        else:
            returned = products_in_service * return_rate
            not_returned = products_in_service * (1 - return_rate)
            products_lost += not_returned
            grade_a_units = returned * grade_a_pct
            grade_b_units = returned * grade_b_pct
            grade_c_units = returned * grade_c_pct
            products_lost += grade_c_units
            products_in_service = grade_a_units + grade_b_units
            lifecycle_data.append({"Cycle": f"Cycle {cycle}", "Products in Service": products_in_service, "Products Lost": products_lost})

    lifecycle_df = pd.DataFrame(lifecycle_data)

    fig_products = go.Figure()
    fig_products.add_trace(go.Bar(
        x=lifecycle_df["Cycle"], y=lifecycle_df["Products in Service"],
        name="In Service", marker_color="#2ecc71",
        text=[f"{v:.0f}" for v in lifecycle_df["Products in Service"]], textposition="outside",
    ))
    fig_products.add_trace(go.Bar(
        x=lifecycle_df["Cycle"], y=lifecycle_df["Products Lost"],
        name="Lost (non-returns + scrap)", marker_color="#e74c3c",
        text=[f"{v:.0f}" if v > 0 else "" for v in lifecycle_df["Products Lost"]], textposition="outside",
    ))
    fig_products.update_layout(
        barmode="group",
        yaxis_title="Number of Products (per 100)",
        yaxis=dict(range=[0, 110], rangemode='tozero'),
        xaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_products, use_container_width=True)

    final_in_service = lifecycle_df.iloc[-1]["Products in Service"]
    final_lost = lifecycle_df.iloc[-1]["Products Lost"]
    st.info(f"Per 100 products: After {max_cycles} cycles, **{final_in_service:.0f}** still serviceable, **{final_lost:.0f}** lost")

# ============================================================
# VIEW: SOURCING
# ============================================================
elif selected_view == "Sourcing":
    st.header("Sourcing: Material Costs & Supply")
    st.markdown("*For procurement, supply chain, and finance*")

    has_materials = "materials" in config and "bom" in config.get("materials", {})
    has_labor = "labor" in config
    has_overhead = "overhead" in config

    if has_materials and has_labor and has_overhead:
        bom = config["materials"]["bom"]

        # Recycled content sliders
        with st.expander("Adjust Recycled Content", expanded=True):
            st.markdown("**Adjust recycled material percentages to see cost impact:**")
            recycled_sliders = {}
            slider_cols = st.columns(3)
            col_idx = 0

            for component_key, component in bom.items():
                if "virgin_cost_per_kg" in component:
                    default_pct = component.get("recycled_content_pct", 0)
                    with slider_cols[col_idx % 3]:
                        recycled_sliders[component_key] = st.slider(
                            f"{component.get('name', component_key)}",
                            0, 100, int(default_pct * 100), step=5,
                            key=f"recycled_{selected_product}_{component_key}",
                            help=f"Virgin: €{component['virgin_cost_per_kg']:.2f}/kg, Recycled: €{component.get('recycled_cost_per_kg', component['virgin_cost_per_kg']):.2f}/kg"
                        )
                    col_idx += 1

        # Calculate material costs
        material_data = []
        total_material_cost = 0
        total_material_cost_virgin = 0
        total_weight = 0

        for component_key, component in bom.items():
            weight = component.get("weight_kg", 0)
            total_weight += weight

            if "virgin_cost_per_kg" in component:
                recycled_pct = recycled_sliders.get(component_key, component.get("recycled_content_pct", 0) * 100) / 100
                virgin_cost = component["virgin_cost_per_kg"]
                recycled_cost = component.get("recycled_cost_per_kg", virgin_cost)
                cost_per_kg = (virgin_cost * (1 - recycled_pct)) + (recycled_cost * recycled_pct)
                cost = weight * cost_per_kg
                cost_virgin = weight * virgin_cost
                recyclable = component.get("recyclable", False)
            else:
                cost_per_kg = component.get("cost_per_kg", 0)
                cost = weight * cost_per_kg
                cost_virgin = cost
                recycled_pct = 0
                recyclable = component.get("recyclable", False)

            total_material_cost += cost
            total_material_cost_virgin += cost_virgin

            material_data.append({
                "Component": component.get("name", component_key),
                "Weight (kg)": weight,
                "Cost/kg": cost_per_kg,
                "Total Cost": cost,
                "Recycled %": recycled_pct * 100,
                "Recyclable": "Yes" if recyclable else "No",
            })

        labor_cost = config["labor"]["manufacturing"].get("total",
                        config["labor"]["manufacturing"]["hours_per_unit"] *
                        config["labor"]["manufacturing"]["hourly_rate"])
        overhead_cost = config["overhead"]["manufacturing_per_unit"]

        cost_col1, cost_col2 = st.columns(2)

        with cost_col1:
            st.subheader("Manufacturing Cost Waterfall")

            fig_waterfall = go.Figure(go.Waterfall(
                orientation="v",
                measure=["relative", "relative", "relative", "total"],
                x=["Materials", "Labor", "Overhead", "Total"],
                y=[total_material_cost, labor_cost, overhead_cost, 0],
                text=[f"€{total_material_cost:.0f}", f"€{labor_cost:.0f}",
                      f"€{overhead_cost:.0f}", f"€{total_material_cost + labor_cost + overhead_cost:.0f}"],
                textposition="outside",
                connector={"line": {"color": "rgb(63, 63, 63)"}},
                increasing={"marker": {"color": "#3498db"}},
                totals={"marker": {"color": "#2ecc71"}},
            ))
            fig_waterfall.update_layout(title=f"Manufacturing Cost: €{mfg_cost:.0f}", yaxis_title="EUR", showlegend=False)
            st.plotly_chart(fig_waterfall, use_container_width=True)

        with cost_col2:
            st.subheader("Bill of Materials")
            mat_df = pd.DataFrame(material_data)
            st.dataframe(mat_df.style.format({
                "Weight (kg)": "{:.1f}", "Cost/kg": "€{:.2f}",
                "Total Cost": "€{:.2f}", "Recycled %": "{:.0f}%",
            }), use_container_width=True, hide_index=True)

        # Summary
        recyclable_weight = sum(m["Weight (kg)"] for m in material_data if m["Recyclable"] == "Yes")
        recyclable_pct = recyclable_weight / total_weight * 100 if total_weight > 0 else 0
        cost_savings = total_material_cost_virgin - total_material_cost

        st.markdown("---")
        st.subheader("Sourcing Summary")

        summary_cols = st.columns(4)
        with summary_cols[0]:
            st.metric("Total Weight", f"{total_weight:.1f} kg")
        with summary_cols[1]:
            st.metric("Material Cost", f"€{total_material_cost:.2f}")
        with summary_cols[2]:
            st.metric("Recyclable", f"{recyclable_pct:.0f}%", help="By weight")
        with summary_cols[3]:
            if cost_savings > 0:
                st.metric("Recycled Savings", f"€{cost_savings:.2f}", delta=f"{cost_savings/total_material_cost_virgin*100:.1f}% vs virgin")
            else:
                st.metric("Recycled Savings", "€0", help="Adjust sliders above")

        if cost_savings > 0:
            st.success(f"Using recycled content saves **€{cost_savings:.2f}** vs 100% virgin materials")

    else:
        st.info("Detailed cost breakdown not available. Add `materials`, `labor`, and `overhead` sections to config.")

# ============================================================
# VIEW: MARKET
# ============================================================
elif selected_view == "Market":
    st.header("Market: Customer Value & Positioning")
    st.markdown("*For marketing, sales, and business development*")

    # Customer Value Proposition
    st.subheader("Customer Value Proposition")

    value_cols = st.columns(3)
    with value_cols[0]:
        st.metric("Retail Price", f"€{retail_price:,}", help="What customers pay to buy")
    with value_cols[1]:
        st.metric("LiiS Lease Total", f"€{total_lease_cost:,}", delta=f"€{lease_price}/mo × {lease_term}mo")
    with value_cols[2]:
        savings = retail_price - total_lease_cost
        if savings > 0:
            st.metric("Customer Saves", f"€{savings:,}", delta=f"{savings/retail_price*100:.0f}% less than buying")
        else:
            st.metric("Premium", f"€{-savings:,}", help="Premium for flexibility")

    st.markdown("---")

    # Environmental Story
    st.subheader("Environmental Impact Story")

    co2_per_unit = config["environmental"]["co2_manufacturing_kg"]
    co2_saved_per_customer = co2_per_unit * (1 - 1/max_cycles)

    env_cols = st.columns(3)
    with env_cols[0]:
        st.metric("CO2 Saved per Customer", f"{co2_saved_per_customer:.1f} kg", help="vs buying new each time")
    with env_cols[1]:
        st.metric("Products Kept in Use", f"{max_cycles} families", help="One product serves multiple families")
    with env_cols[2]:
        st.metric("Quality Guarantee", f"{grade_a_pct:.0%} Grade A", help="Products inspected and certified")

    st.success(f"""
    **The LiiS Story:** Instead of buying a €{retail_price} product that sits unused after {config['design']['use_cycle_years']} years,
    families pay just **€{total_lease_cost}** and return it for the next family.

    Each product serves **{max_cycles} families**, saving **{co2_per_unit * (max_cycles-1):.0f} kg CO2** in manufacturing.
    """)

    st.markdown("---")

    # Price vs Value Analysis
    st.subheader("Price vs Value Analysis")

    price_range = list(range(15, 51, 5))
    pricing_data = []

    for test_price in price_range:
        test_revenue = test_price * lease_term
        vs_retail = retail_price - test_revenue if retail_price > 0 else 0

        pricing_data.append({
            "Monthly Price": test_price,
            "Total Lease Cost": test_revenue,
            "Savings vs Buy": vs_retail,
        })

    pricing_df = pd.DataFrame(pricing_data)

    fig_customer = go.Figure()
    fig_customer.add_trace(go.Bar(
        x=pricing_df["Monthly Price"], y=pricing_df["Total Lease Cost"],
        name="Lease Cost (1 term)", marker_color="#3498db",
    ))

    if retail_price > 0:
        fig_customer.add_hline(y=retail_price, line_dash="dash", line_color="#e74c3c", line_width=2,
                               annotation_text=f"Retail: €{retail_price}", annotation_position="right")

    fig_customer.add_trace(go.Scatter(
        x=[lease_price], y=[lease_price * lease_term], mode="markers",
        name=f"Current (€{lease_price}/mo)", marker=dict(size=14, color="#e74c3c", symbol="star"),
    ))
    fig_customer.update_layout(title="Customer Cost vs Retail Price", xaxis_title="Monthly Lease Price (EUR)",
                               yaxis_title="Total Customer Cost (EUR)")
    st.plotly_chart(fig_customer, use_container_width=True)

    if retail_price > 0 and total_lease_cost < retail_price:
        st.success(f"At €{lease_price}/mo, customers **save €{retail_price - total_lease_cost}** ({(retail_price - total_lease_cost)/retail_price*100:.0f}% less than buying)")

    # Market Positioning
    st.markdown("---")
    st.subheader("Market Positioning")

    st.markdown(f"""
    | Message | Proof Point |
    |---------|-------------|
    | **Save money** | €{retail_price - total_lease_cost if retail_price > total_lease_cost else 0} less than buying |
    | **Sustainable choice** | {co2_per_unit * (max_cycles-1):.0f} kg CO2 saved per product |
    | **Quality guaranteed** | {grade_a_pct:.0%} of products return in Grade A condition |
    | **Hassle-free** | Free delivery, easy returns, no storage needed |
    | **Circular economy** | One product serves {max_cycles} families |
    """)

    st.markdown("---")
    st.subheader("Competitive Advantages")

    st.markdown("""
    | vs Traditional Retail | vs Other Rental |
    |----------------------|-----------------|
    | Lower total cost | Professional refurbishment |
    | No resale hassle | Quality guarantee |
    | Sustainable choice | Circular model transparency |
    | Flexibility to upgrade | CTI-certified process |
    """)

# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown(
    f"**Product:** {config['product']['name']} | "
    f"**View:** {selected_view} | "
    f"**Max Cycles:** {max_cycles}"
)
