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

# Strategy view session state (NOK currency - approximately EUR × 10)
if "saved_scenarios" not in st.session_state:
    st.session_state.saved_scenarios = []
if "strategy_linear_price" not in st.session_state:
    st.session_state.strategy_linear_price = int(retail_price * 10)  # EUR to NOK
if "strategy_lease_price" not in st.session_state:
    st.session_state.strategy_lease_price = int(default_lease_price * 10)  # EUR to NOK
if "strategy_mfg_cost" not in st.session_state:
    st.session_state.strategy_mfg_cost = int(default_mfg_cost * 10)  # EUR to NOK
if "strategy_fleet_size" not in st.session_state:
    st.session_state.strategy_fleet_size = 1000
if "strategy_utilization" not in st.session_state:
    st.session_state.strategy_utilization = 85
if "strategy_logistics_cost" not in st.session_state:
    st.session_state.strategy_logistics_cost = int(default_logistics * 10)  # EUR to NOK
if "strategy_repair_cost" not in st.session_state:
    st.session_state.strategy_repair_cost = 50
if "strategy_cycle_length" not in st.session_state:
    st.session_state.strategy_cycle_length = 24

# Render sidebar based on selected view
if selected_view == "Strategy":
    st.sidebar.header("💼 Strategy Controls (NOK)")
    st.sidebar.caption("Economic model for product lifespan profitability")

    st.sidebar.subheader("Pricing")
    st.session_state.strategy_linear_price = st.sidebar.slider(
        "Linear Model Price", 500, 2000, st.session_state.strategy_linear_price, step=50, format="%d NOK",
        help="What customers pay to buy outright"
    )
    st.session_state.strategy_lease_price = st.sidebar.slider(
        "Monthly Lease Price", 100, 600, st.session_state.strategy_lease_price, step=10, format="%d NOK",
        help="Monthly revenue per leased product"
    )

    st.sidebar.subheader("Costs")
    st.session_state.strategy_mfg_cost = st.sidebar.slider(
        "Manufacturing Cost", 500, 2500, st.session_state.strategy_mfg_cost, step=50, format="%d NOK",
        help="Cost to produce one unit"
    )
    st.session_state.strategy_logistics_cost = st.sidebar.slider(
        "Logistics Cost", 50, 400, st.session_state.strategy_logistics_cost, step=10, format="%d NOK",
        help="Cost between cycles (pickup + delivery)"
    )
    st.session_state.strategy_repair_cost = st.sidebar.slider(
        "Repair Cost/Month", 10, 100, st.session_state.strategy_repair_cost, step=5, format="%d NOK",
        help="Monthly degradation cost (wear & tear)"
    )

    st.sidebar.subheader("Fleet & Operations")
    st.session_state.strategy_fleet_size = st.sidebar.slider(
        "Fleet Size", 100, 10000, st.session_state.strategy_fleet_size, step=100,
        help="Total products in fleet"
    )
    st.session_state.strategy_utilization = st.sidebar.slider(
        "Utilization Rate", 50, 100, st.session_state.strategy_utilization, format="%d%%",
        help="Percentage of fleet currently leased out"
    )
    st.session_state.strategy_cycle_length = st.sidebar.slider(
        "Cycle Length", 12, 60, st.session_state.strategy_cycle_length, step=6, format="%d months",
        help="Duration of one lease cycle"
    )

    # Keep EUR values in sync for other views (convert NOK back to EUR)
    st.session_state.lease_price = st.session_state.strategy_lease_price // 10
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
# STRATEGY: EARNINGS CALCULATION FUNCTION
# ============================================================
def calculate_cumulative_earnings(
    fleet_size: int,
    utilization_rate: float,
    lease_price: float,
    mfg_cost: float,
    logistics_cost: float,
    repair_cost_per_month: float,
    cycle_length_months: int,
    max_months: int = 120,
) -> pd.DataFrame:
    """
    Calculate cumulative earnings over time for a circular lease model.

    Returns DataFrame with columns: month, cumulative_profit, cycle_transitions
    """
    products_in_use = fleet_size * utilization_rate

    # Initial investment (manufacturing cost for entire fleet)
    initial_investment = fleet_size * mfg_cost

    data = []
    cumulative_profit = -initial_investment  # Start negative (investment)
    cycle_transitions = 0

    for month in range(max_months + 1):
        if month == 0:
            data.append({
                "month": month,
                "cumulative_profit": cumulative_profit,
                "is_cycle_transition": False,
            })
            continue

        # Monthly revenue from products in use
        monthly_revenue = products_in_use * lease_price

        # Monthly degradation/repair cost
        monthly_degradation = products_in_use * repair_cost_per_month

        # Check for cycle transition (every cycle_length_months)
        is_transition = (month % cycle_length_months == 0) and (month > 0)
        transition_cost = 0
        if is_transition:
            # Logistics cost for the entire fleet at cycle end
            transition_cost = fleet_size * logistics_cost
            cycle_transitions += 1

        # Update cumulative profit
        cumulative_profit += monthly_revenue - monthly_degradation - transition_cost

        data.append({
            "month": month,
            "cumulative_profit": cumulative_profit,
            "is_cycle_transition": is_transition,
        })

    return pd.DataFrame(data)

# ============================================================
# SHARED PRODUCT HEADER (compact)
# ============================================================
header_col1, header_col2 = st.columns([1, 3])

with header_col1:
    if "image_url" in product_info:
        st.image(product_info["image_url"], width=200)

with header_col2:
    st.subheader(product_info["name"])
    st.caption(f"**{product_info['brand']}** | Retail: €{retail_price:,} | Lease: €{lease_price}/mo (€{total_lease_cost} total)")

st.markdown("---")

# ============================================================
# EXECUTIVE SUMMARY (visible in all views)
# ============================================================
st.markdown("**Executive Summary**")

# Model Status Badge
st.markdown(f'''
<span style="background-color: {status_color}; color: white; padding: 0.3rem 0.8rem;
border-radius: 20px; font-weight: 600; font-size: 0.85rem;">
Model: {model_status}</span>
<span style="color: #888; margin-left: 1rem; font-size: 0.85rem;">
{operating_margin:.1f}% margin across {max_cycles} cycles</span>
''', unsafe_allow_html=True)

# 5 KPI Metrics Row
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

# Contextual insight based on status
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
    st.header("Strategy: Business Model at Scale")
    st.markdown("*For executives, investors, and board members — All values in NOK*")

    # Get Strategy slider values
    s_fleet_size = st.session_state.strategy_fleet_size
    s_utilization = st.session_state.strategy_utilization / 100  # Convert to decimal
    s_lease_price = st.session_state.strategy_lease_price
    s_mfg_cost = st.session_state.strategy_mfg_cost
    s_logistics = st.session_state.strategy_logistics_cost
    s_repair_cost = st.session_state.strategy_repair_cost
    s_cycle_length = st.session_state.strategy_cycle_length
    s_linear_price = st.session_state.strategy_linear_price

    # ============================================================
    # EARNINGS OVER TIME CHART
    # ============================================================
    st.subheader("Cumulative Earnings Over Time")

    # Calculate current scenario
    max_display_months = 120
    current_earnings = calculate_cumulative_earnings(
        fleet_size=s_fleet_size,
        utilization_rate=s_utilization,
        lease_price=s_lease_price,
        mfg_cost=s_mfg_cost,
        logistics_cost=s_logistics,
        repair_cost_per_month=s_repair_cost,
        cycle_length_months=s_cycle_length,
        max_months=max_display_months,
    )

    # Find breakeven month
    breakeven_month = None
    for idx, row in current_earnings.iterrows():
        if row["cumulative_profit"] >= 0 and idx > 0:
            breakeven_month = row["month"]
            break

    # Create the chart
    fig_earnings = go.Figure()

    # Add saved scenarios first (so current is on top)
    scenario_colors = ["#9b59b6", "#e67e22", "#1abc9c", "#e74c3c", "#3498db"]
    for i, scenario in enumerate(st.session_state.saved_scenarios):
        color = scenario_colors[i % len(scenario_colors)]
        fig_earnings.add_trace(go.Scatter(
            x=scenario["data"]["month"],
            y=scenario["data"]["cumulative_profit"],
            mode="lines",
            name=scenario["name"],
            line=dict(color=color, width=2, dash="dot"),
            opacity=0.7,
        ))

    # Add current scenario
    fig_earnings.add_trace(go.Scatter(
        x=current_earnings["month"],
        y=current_earnings["cumulative_profit"],
        mode="lines",
        name="Current Scenario",
        line=dict(color="#2ecc71", width=3),
    ))

    # Add breakeven marker
    if breakeven_month:
        breakeven_profit = current_earnings[current_earnings["month"] == breakeven_month]["cumulative_profit"].values[0]
        fig_earnings.add_trace(go.Scatter(
            x=[breakeven_month],
            y=[breakeven_profit],
            mode="markers+text",
            name=f"Breakeven (Month {breakeven_month})",
            marker=dict(size=12, color="#f1c40f", symbol="star"),
            text=[f"Month {breakeven_month}"],
            textposition="top center",
        ))

    # Add cycle transition markers (vertical dashed lines)
    for month in range(s_cycle_length, max_display_months + 1, s_cycle_length):
        fig_earnings.add_vline(
            x=month, line_dash="dash", line_color="rgba(255,255,255,0.3)",
            annotation_text=f"Cycle {month // s_cycle_length}" if month <= s_cycle_length * 3 else None,
            annotation_position="top",
        )

    # Add zero line (breakeven threshold)
    fig_earnings.add_hline(y=0, line_color="rgba(255,255,255,0.5)", line_width=1)

    fig_earnings.update_layout(
        xaxis_title="Months",
        yaxis_title="Cumulative Profit (NOK)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hovermode="x unified",
    )

    st.plotly_chart(fig_earnings, use_container_width=True)

    # Save/Clear scenario buttons
    btn_col1, btn_col2, btn_col3 = st.columns([1, 1, 3])
    with btn_col1:
        if st.button("💾 Save Current Scenario", use_container_width=True):
            scenario_num = len(st.session_state.saved_scenarios) + 1
            st.session_state.saved_scenarios.append({
                "name": f"Scenario {scenario_num}",
                "params": {
                    "fleet_size": s_fleet_size,
                    "utilization": s_utilization,
                    "lease_price": s_lease_price,
                    "mfg_cost": s_mfg_cost,
                    "logistics": s_logistics,
                    "repair_cost": s_repair_cost,
                    "cycle_length": s_cycle_length,
                },
                "data": current_earnings.to_dict(),
            })
            st.rerun()
    with btn_col2:
        if st.button("🗑️ Clear All Scenarios", use_container_width=True):
            st.session_state.saved_scenarios = []
            st.rerun()

    st.markdown("---")

    # ============================================================
    # HERO METRICS (updated for new model)
    # ============================================================
    # Calculate key metrics
    products_in_use = s_fleet_size * s_utilization
    monthly_net_revenue = products_in_use * (s_lease_price - s_repair_cost)
    annual_profit = monthly_net_revenue * 12 - (s_fleet_size * s_logistics)  # One cycle transition per year approx

    # Linear model comparison: selling s_fleet_size products
    linear_profit = s_fleet_size * (s_linear_price - s_mfg_cost)

    # Minimum lifespan calculation (months to breakeven)
    min_lifespan = breakeven_month if breakeven_month else "> 120"

    hero_cols = st.columns(4)
    with hero_cols[0]:
        st.metric(
            "Breakeven",
            f"Month {breakeven_month}" if breakeven_month else "Not reached",
            delta="profitable after" if breakeven_month else "needs adjustment",
            help="When cumulative profit crosses zero"
        )
    with hero_cols[1]:
        st.metric(
            "Monthly Net Revenue",
            f"{monthly_net_revenue:,.0f} NOK",
            delta=f"{products_in_use:,.0f} products in use",
            help="(Lease price - repair cost) × products in use"
        )
    with hero_cols[2]:
        profit_at_120 = current_earnings[current_earnings["month"] == 120]["cumulative_profit"].values[0]
        st.metric(
            "Profit at Year 10",
            f"{profit_at_120:,.0f} NOK",
            delta="positive" if profit_at_120 > 0 else "loss",
            help="Cumulative profit after 120 months"
        )
    with hero_cols[3]:
        # Compare circular vs linear (10-year horizon)
        circular_10yr = profit_at_120
        linear_10yr = linear_profit  # One-time sale
        advantage = circular_10yr - linear_10yr
        st.metric(
            "vs Linear (10yr)",
            f"{advantage:+,.0f} NOK",
            delta="circular wins" if advantage > 0 else "linear wins",
            help="Circular 10yr profit minus one-time linear sale profit"
        )

    st.markdown("---")

    # Fleet Scale Economics
    st.subheader("Fleet Scale Economics: Volume Advantage")

    # Calculate 10-year profit for different fleet sizes using the new model
    fleet_sizes = [500, 1000, 2000, 5000]
    scale_data = []
    co2_per_unit = config["environmental"]["co2_manufacturing_kg"]

    for fleet in fleet_sizes:
        # Calculate 10-year (120 month) earnings for this fleet size
        earnings_df = calculate_cumulative_earnings(
            fleet_size=fleet,
            utilization_rate=s_utilization,
            lease_price=s_lease_price,
            mfg_cost=s_mfg_cost,
            logistics_cost=s_logistics,
            repair_cost_per_month=s_repair_cost,
            cycle_length_months=s_cycle_length,
            max_months=120,
        )
        circular_profit_10yr = earnings_df[earnings_df["month"] == 120]["cumulative_profit"].values[0]

        # Linear model: one-time sale
        linear_profit = fleet * (s_linear_price - s_mfg_cost)

        # Number of cycles in 10 years
        num_cycles = 120 // s_cycle_length
        customers_served = fleet * num_cycles

        # Products saved (circular reuses, linear needs one per customer)
        products_saved = customers_served - fleet
        co2_saved = products_saved * co2_per_unit

        scale_data.append({
            "Fleet Size": fleet,
            "Fleet Label": f"{fleet:,}",
            "Customers Served": customers_served,
            "Circular Profit (10yr)": circular_profit_10yr,
            "Linear Profit": linear_profit,
            "Profit Advantage": circular_profit_10yr - linear_profit,
            "Products Saved": products_saved,
            "CO2 Saved (kg)": co2_saved,
            "Linear Products Needed": customers_served,
        })

    scale_df = pd.DataFrame(scale_data)

    scale_col1, scale_col2 = st.columns(2)

    with scale_col1:
        fig_advantage = go.Figure()
        fig_advantage.add_trace(go.Bar(
            x=scale_df["Fleet Label"],
            y=scale_df["Profit Advantage"],
            name="Circular Profit Advantage",
            marker_color=["#2ecc71" if v > 0 else "#e74c3c" for v in scale_df["Profit Advantage"]],
            text=[f"{v:,.0f} NOK" for v in scale_df["Profit Advantage"]],
            textposition="outside",
        ))
        fig_advantage.update_layout(
            title="10-Year Profit Advantage: Circular vs Linear",
            xaxis_title="Fleet Size",
            yaxis_title="Extra Profit from Circular Model (NOK)",
            showlegend=False,
        )
        st.plotly_chart(fig_advantage, use_container_width=True)

    with scale_col2:
        fig_products = go.Figure()
        fig_products.add_trace(go.Bar(
            x=scale_df["Fleet Label"], y=scale_df["Fleet Size"],
            name="Circular (reuse)", marker_color="#2ecc71",
            text=[f"{v:,}" for v in scale_df["Fleet Size"]], textposition="outside",
        ))
        fig_products.add_trace(go.Bar(
            x=scale_df["Fleet Label"], y=scale_df["Linear Products Needed"],
            name="Linear (sell each)", marker_color="#e74c3c",
            text=[f"{v:,}" for v in scale_df["Linear Products Needed"]], textposition="outside",
        ))
        fig_products.update_layout(
            title="Products Needed to Serve Same Customers (10yr)",
            xaxis_title="Fleet Size Target", yaxis_title="Products to Manufacture",
            barmode="group", legend=dict(orientation="h", yanchor="bottom", y=1.02),
            yaxis=dict(rangemode='tozero'),
        )
        st.plotly_chart(fig_products, use_container_width=True)

    # Business case summary using current fleet size
    current_fleet_data = None
    for row in scale_data:
        if row["Fleet Size"] == s_fleet_size or row == scale_data[-1]:
            current_fleet_data = row
            if row["Fleet Size"] == s_fleet_size:
                break

    # If current fleet size not in list, calculate it
    if current_fleet_data["Fleet Size"] != s_fleet_size:
        current_10yr = current_earnings[current_earnings["month"] == 120]["cumulative_profit"].values[0]
        num_cycles = 120 // s_cycle_length
        customers_served = s_fleet_size * num_cycles
        products_saved = customers_served - s_fleet_size
        current_fleet_data = {
            "Fleet Size": s_fleet_size,
            "Customers Served": customers_served,
            "Circular Profit (10yr)": current_10yr,
            "Linear Profit": s_fleet_size * (s_linear_price - s_mfg_cost),
            "Profit Advantage": current_10yr - s_fleet_size * (s_linear_price - s_mfg_cost),
            "Products Saved": products_saved,
            "CO2 Saved (kg)": products_saved * co2_per_unit,
        }

    st.success(f"""
    **The Business Case:** With **{s_fleet_size:,} products** in our fleet at **{s_utilization*100:.0f}% utilization**,
    we serve **{current_fleet_data['Customers Served']:,} families** over 10 years.

    Circular model generates **{current_fleet_data['Profit Advantage']:+,.0f} NOK** compared to linear model.

    Environmental impact: **{current_fleet_data['CO2 Saved (kg)']:,.0f} kg CO2 saved** ({current_fleet_data['Products Saved']:,} fewer products manufactured).
    """)

    st.markdown("---")

    # Cycle Sensitivity
    st.subheader("Sensitivity: Impact of Cycle Length")

    # Test different cycle lengths
    cycle_lengths = [12, 18, 24, 36, 48, 60]
    sensitivity_data = []

    for test_cycle in cycle_lengths:
        # Calculate 10-year profit for this cycle length
        earnings_df = calculate_cumulative_earnings(
            fleet_size=s_fleet_size,
            utilization_rate=s_utilization,
            lease_price=s_lease_price,
            mfg_cost=s_mfg_cost,
            logistics_cost=s_logistics,
            repair_cost_per_month=s_repair_cost,
            cycle_length_months=test_cycle,
            max_months=120,
        )
        profit_10yr = earnings_df[earnings_df["month"] == 120]["cumulative_profit"].values[0]

        # Find breakeven
        be_month = None
        for idx, row in earnings_df.iterrows():
            if row["cumulative_profit"] >= 0 and idx > 0:
                be_month = row["month"]
                break

        num_cycles = 120 // test_cycle
        num_transitions = num_cycles  # Logistics cost at each cycle end

        sensitivity_data.append({
            "Cycle Length": f"{test_cycle}mo",
            "Cycle Months": test_cycle,
            "10yr Profit": profit_10yr,
            "Breakeven Month": be_month if be_month else 120,
            "Num Cycles": num_cycles,
            "Total Logistics": num_transitions * s_fleet_size * s_logistics,
        })

    sens_df = pd.DataFrame(sensitivity_data)

    sens_col1, sens_col2 = st.columns(2)

    with sens_col1:
        fig_sens = go.Figure()
        fig_sens.add_trace(go.Bar(
            x=sens_df["Cycle Length"], y=sens_df["10yr Profit"],
            marker_color=["#2ecc71" if x > 0 else "#e74c3c" for x in sens_df["10yr Profit"]],
            text=[f"{v:,.0f} NOK" for v in sens_df["10yr Profit"]], textposition="outside",
        ))
        fig_sens.update_layout(
            title="10-Year Profit by Cycle Length",
            xaxis_title="Cycle Length", yaxis_title="Cumulative Profit (NOK)",
        )
        # Mark current cycle length
        current_cycle_label = f"{s_cycle_length}mo"
        if current_cycle_label in sens_df["Cycle Length"].values:
            fig_sens.add_vline(
                x=sens_df[sens_df["Cycle Length"] == current_cycle_label].index[0],
                line_dash="dash", line_color="#f1c40f",
                annotation_text=f"Current: {s_cycle_length}mo"
            )
        st.plotly_chart(fig_sens, use_container_width=True)

    with sens_col2:
        fig_be = go.Figure()
        fig_be.add_trace(go.Bar(
            x=sens_df["Cycle Length"], y=sens_df["Breakeven Month"],
            marker_color="#3498db",
            text=[f"{v:.0f}mo" for v in sens_df["Breakeven Month"]], textposition="outside",
        ))
        fig_be.update_layout(
            title="Breakeven Month by Cycle Length",
            xaxis_title="Cycle Length", yaxis_title="Months to Breakeven",
            yaxis=dict(rangemode='tozero'),
        )
        st.plotly_chart(fig_be, use_container_width=True)

    # Summary table
    with st.expander("Full Scale Comparison Table"):
        display_df = scale_df[["Fleet Label", "Customers Served", "Circular Profit (10yr)", "Linear Profit",
                               "Profit Advantage", "Products Saved", "CO2 Saved (kg)"]].copy()
        display_df.columns = ["Fleet", "Customers (10yr)", "Circular Profit", "Linear Profit",
                              "Advantage", "Products Saved", "CO2 Saved"]
        st.dataframe(display_df.style.format({
            "Customers (10yr)": "{:,}", "Circular Profit": "{:,.0f} NOK", "Linear Profit": "{:,.0f} NOK",
            "Advantage": "{:+,.0f} NOK", "Products Saved": "{:,}", "CO2 Saved": "{:,.0f} kg",
        }), use_container_width=True, hide_index=True)

    # Model parameters summary
    with st.expander("Current Model Parameters"):
        params_col1, params_col2, params_col3 = st.columns(3)
        with params_col1:
            st.markdown("**Pricing**")
            st.write(f"- Linear Price: {s_linear_price:,} NOK")
            st.write(f"- Monthly Lease: {s_lease_price:,} NOK")
        with params_col2:
            st.markdown("**Costs**")
            st.write(f"- Manufacturing: {s_mfg_cost:,} NOK")
            st.write(f"- Logistics/cycle: {s_logistics:,} NOK")
            st.write(f"- Repair/month: {s_repair_cost:,} NOK")
        with params_col3:
            st.markdown("**Operations**")
            st.write(f"- Fleet Size: {s_fleet_size:,}")
            st.write(f"- Utilization: {s_utilization*100:.0f}%")
            st.write(f"- Cycle Length: {s_cycle_length} months")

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
