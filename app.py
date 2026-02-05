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
def sfmt(n, decimals=0):
    """Format number with space as thousands separator."""
    return f"{n:,.{decimals}f}".replace(",", " ")

# ── LiiS Brand Palette ──
COLORS = {
    "bg": "#f9fcf3",
    "surface": "#ffffff",
    "surface_alt": "#eef5e6",
    "primary": "#124b5f",
    "secondary": "#785964",
    "text": "#1a1a2e",
    "text_muted": "#4a5568",
    "text_subtle": "#718096",
    "border": "#d1ddc8",
    "positive": "#124b5f",
    "negative": "#a0444a",
    "warning": "#c87941",
    "info": "#4a7c9b",
}
CHART_COLORS = ["#124b5f", "#785964", "#2a7f62", "#c87941", "#4a7c9b", "#a0444a"]

# LiiS light Plotly theme
LIIS_LAYOUT = dict(
    paper_bgcolor=COLORS["bg"],
    plot_bgcolor=COLORS["surface"],
    font=dict(family="Futura, Century Gothic, Arial, sans-serif", color=COLORS["text"], size=14),
    xaxis=dict(gridcolor="#e2e8f0", zerolinecolor=COLORS["border"]),
    yaxis=dict(gridcolor="#e2e8f0", zerolinecolor=COLORS["border"]),
    colorway=CHART_COLORS,
    legend=dict(orientation="h", yanchor="bottom", y=1.02),
    hovermode="x unified",
)

import plotly.io as pio
liis_template = pio.templates["plotly"]
liis_template.layout.update(LIIS_LAYOUT)
liis_template.layout.separators = ", "  # decimal=comma-free, thousands=space
pio.templates["liis"] = liis_template
pio.templates.default = "liis"

# Page config
st.set_page_config(
    page_title="LiiS Simulator",
    page_icon="♻️",
    layout="wide",
)

# Custom CSS — LiiS brand
st.markdown(f"""
<style>
    [data-testid="stMetricValue"] {{ font-size: 1.8rem; color: {COLORS['primary']}; }}
    .stMarkdown h2 {{ border-bottom: 2px solid {COLORS['primary']}; padding-bottom: 0.5rem; }}
    [data-testid="stImage"] {{ border-radius: 10px; }}
    .stSuccess, .stInfo {{ border-radius: 8px; }}
    .stDataFrame {{ border-radius: 8px; }}
    .streamlit-expanderHeader {{ border-radius: 8px; }}
</style>
""", unsafe_allow_html=True)

# Header
st.title("LiiS Circular Economy Simulator")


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

if "image_url" in products[selected_product].get("product", {}):
    st.sidebar.image(products[selected_product]["product"]["image_url"], use_container_width=True)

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
    st.session_state.strategy_portfolio = 100
if "strategy_monthly_lease" not in st.session_state:
    st.session_state.strategy_monthly_lease = 100
if "strategy_mfg_cost" not in st.session_state:
    st.session_state.strategy_mfg_cost = 1500
if "strategy_reuse_cycles" not in st.session_state:
    st.session_state.strategy_reuse_cycles = 3
if "strategy_customer_base" not in st.session_state:
    st.session_state.strategy_customer_base = 1000

# Render sidebar based on selected view
if selected_view == "Strategy":
    st.sidebar.header("Portfolio Parameters")
    st.sidebar.caption("Adjust to see impact on profitability")

    st.sidebar.slider(
        "Product Portfolio", 100, 10000, step=50,
        key="strategy_portfolio", help="Number of units in your fleet"
    )
    st.sidebar.slider(
        "Monthly Lease Price", 0, 500, step=25,
        format="%d NOK", key="strategy_monthly_lease", help="What customers pay per month"
    )
    st.sidebar.slider(
        "Manufacturing Cost", 0, 7500, step=250,
        format="%d NOK", key="strategy_mfg_cost", help="Cost to produce one unit"
    )
    st.sidebar.slider(
        "Reuse Cycles", 1, 10,
        key="strategy_reuse_cycles", help="How many families use each product"
    )

    # Keep EUR values in sync for other views
    st.session_state.lease_price = st.session_state.strategy_monthly_lease // 10
    st.session_state.mfg_cost = st.session_state.strategy_mfg_cost // 10

elif selected_view == "Design":
    st.sidebar.header("Design Controls")
    if "design_damage_rate" not in st.session_state:
        st.session_state.design_damage_rate = 10
    if "design_repairability" not in st.session_state:
        st.session_state.design_repairability = 4
    if "design_spare_parts" not in st.session_state:
        st.session_state.design_spare_parts = 75

    st.sidebar.slider(
        "Expected Damage Rate", 0, 50,
        key="design_damage_rate", format="%d%%",
        help="% of products needing repair per cycle"
    )
    st.sidebar.slider(
        "Repairability Score", 1, 6,
        key="design_repairability",
        help="How easy to repair returned products (1=difficult, 6=very easy)"
    )
    st.sidebar.slider(
        "Spare Parts Availability", 0, 100,
        key="design_spare_parts", format="%d%%",
        help="% of components available in supply chain"
    )

    # Sync back to shared state so other views stay consistent
    _damage = st.session_state.design_damage_rate / 100
    _repair_factor = st.session_state.design_repairability / 6
    _spare_factor = st.session_state.design_spare_parts / 100
    st.session_state.refurb_needed_pct = _damage * _repair_factor * _spare_factor + (_damage - _damage * _repair_factor * _spare_factor)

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
    model_status, status_color = "Profitable", COLORS["positive"]
elif operating_margin >= 15:
    model_status, status_color = "Healthy", COLORS["warning"]
elif operating_margin >= 0:
    model_status, status_color = "Break-even", COLORS["secondary"]
else:
    model_status, status_color = "Loss", COLORS["negative"]


# ============================================================
# SHARED PRODUCT HEADER & EXECUTIVE SUMMARY
# (Hidden for Strategy view - it has its own clean layout)
# ============================================================
if selected_view not in ("Strategy", "Design"):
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
    <span style="color: {COLORS['text_subtle']}; margin-left: 1rem; font-size: 0.85rem;">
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
# HELPER: Break-even calculation
# ============================================================
def calculate_breakeven_months(portfolio, monthly_lease, mfg_cost_nok, lease_term_mo=12, logistics_nok=150, repair_nok=200, max_months=120):
    """Return (breakeven_month, cumulative_list) for given parameters."""
    monthly_revenue = portfolio * monthly_lease
    monthly_repair = portfolio * (repair_nok / lease_term_mo)
    initial = -portfolio * mfg_cost_nok
    cumulative = initial
    cumulative_list = [cumulative]
    breakeven = None
    for month in range(1, max_months + 1):
        if month % lease_term_mo == 0:
            cumulative -= portfolio * logistics_nok
        cumulative += monthly_revenue - monthly_repair
        cumulative_list.append(cumulative)
        if cumulative >= 0 and breakeven is None:
            breakeven = month
    return breakeven, cumulative_list


# ============================================================
# VIEW: STRATEGY (C-Level)
# ============================================================
if selected_view == "Strategy":
    st.header("Portfolio Economics")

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
    blended_cost_per_product = total_cost_per_product / reuse_cycles if reuse_cycles > 0 else total_cost_per_product
    profit_per_product = revenue_per_product - total_cost_per_product
    operating_margin_strat = (profit_per_product / revenue_per_product) * 100 if revenue_per_product > 0 else 0

    # Portfolio level
    revenue_portfolio = portfolio_size * revenue_per_product
    profit_portfolio = portfolio_size * profit_per_product

    # Break-even using helper
    breakeven_month, breakeven_cumulative = calculate_breakeven_months(
        portfolio_size, monthly_lease, s_mfg_cost,
        lease_term_months, logistics_per_cycle, repair_per_cycle,
    )

    # ============================================================
    # TIER 1: Break Even + Operating Margin
    # ============================================================
    be_display = f"{breakeven_month}" if breakeven_month else "> 120"

    t1_left, t1_right = st.columns(2)
    with t1_left:
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']}; border-radius: 10px; border: 1px solid {COLORS['border']};">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0; font-size: 1.3rem; font-weight: 700;">Break Even Period</p>
            <p style="color: {COLORS['primary']}; margin: 0; font-size: 3rem; font-weight: 700;">{be_display} <span style="font-size: 1.2rem; font-weight: 400; color: {COLORS['text_subtle']};">months</span></p>
        </div>
        """, unsafe_allow_html=True)
    with t1_right:
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']}; border-radius: 10px; border: 1px solid {COLORS['border']};">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0; font-size: 1.3rem; font-weight: 700;">Operating Margin</p>
            <p style="color: {COLORS['primary']}; margin: 0; font-size: 3rem; font-weight: 700;">{operating_margin_strat:.0f}%</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div style="margin-top: 1.5rem;"></div>', unsafe_allow_html=True)

    # ============================================================
    # TIER 2: Revenue + Blended Cost (per product & portfolio)
    # ============================================================
    st.subheader("Operating Efficiency")
    blended_cost_portfolio = portfolio_size * blended_cost_per_product

    # Row: Revenue
    r1_left, r1_right = st.columns(2)
    with r1_left:
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']}; border-radius: 10px; border: 1px solid {COLORS['border']};">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0; font-size: 1.2rem; font-weight: 700;">Revenue / Product</p>
            <p style="color: {COLORS['primary']}; margin: 0; font-size: 2.4rem; font-weight: 600;">{sfmt(revenue_per_product)} <span style="font-size: 1.1rem; font-weight: 400; color: {COLORS['text_subtle']};">NOK</span></p>
        </div>
        """, unsafe_allow_html=True)
    with r1_right:
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']}; border-radius: 10px; border: 1px solid {COLORS['border']};">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0; font-size: 1.2rem; font-weight: 700;">Portfolio Revenue</p>
            <p style="color: {COLORS['primary']}; margin: 0; font-size: 2.4rem; font-weight: 600;">{sfmt(revenue_portfolio)} <span style="font-size: 1.1rem; font-weight: 400; color: {COLORS['text_subtle']};">NOK</span></p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div style="margin-top: 0.75rem;"></div>', unsafe_allow_html=True)

    # Row: Blended Cost
    r2_left, r2_right = st.columns(2)
    with r2_left:
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']}; border-radius: 10px; border: 1px solid {COLORS['border']};">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0; font-size: 1.2rem; font-weight: 700;">Blended Cost / Product</p>
            <p style="color: {COLORS['secondary']}; margin: 0; font-size: 2.4rem; font-weight: 600;">{sfmt(blended_cost_per_product)} <span style="font-size: 1.1rem; font-weight: 400; color: {COLORS['text_subtle']};">NOK</span></p>
        </div>
        """, unsafe_allow_html=True)
    with r2_right:
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']}; border-radius: 10px; border: 1px solid {COLORS['border']};">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0; font-size: 1.2rem; font-weight: 700;">Portfolio Blended Cost</p>
            <p style="color: {COLORS['secondary']}; margin: 0; font-size: 2.4rem; font-weight: 600;">{sfmt(blended_cost_portfolio)} <span style="font-size: 1.1rem; font-weight: 400; color: {COLORS['text_subtle']};">NOK</span></p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f'<p style="text-align: center; color: {COLORS["text_muted"]}; font-size: 0.95rem; margin-top: 1rem;">Assuming {lease_term_months}-month cycle length.</p>', unsafe_allow_html=True)

    st.markdown("---")

    # ============================================================
    # CHART 1: Break Even Timeline
    # ============================================================
    st.subheader("Break Even Timeline")

    if monthly_lease == 0:
        st.warning("Set a lease price above 0 NOK to see the break-even timeline.")
    else:
        # Scale chart length with reuse cycles (each cycle = 12 months)
        chart_months = min(reuse_cycles * lease_term_months, len(breakeven_cumulative) - 1)
        be_months = list(range(chart_months + 1))
        be_values = breakeven_cumulative[:chart_months + 1]

        fig_be = go.Figure()

        # Split into loss (red) and profit (green) fill zones
        loss_y = [v if v <= 0 else 0 for v in be_values]
        profit_y = [v if v >= 0 else 0 for v in be_values]

        fig_be.add_trace(go.Scatter(
            x=be_months, y=loss_y, mode="none", name="Loss period",
            fill="tozeroy", fillcolor="rgba(160, 68, 74, 0.15)",
            showlegend=False,
        ))
        fig_be.add_trace(go.Scatter(
            x=be_months, y=profit_y, mode="none", name="Profit zone",
            fill="tozeroy", fillcolor="rgba(18, 75, 95, 0.15)",
            showlegend=False,
        ))
        fig_be.add_trace(go.Scatter(
            x=be_months, y=be_values, mode="lines", name="Cumulative Profit",
            line=dict(color=COLORS["primary"], width=3),
        ))
        fig_be.add_hline(y=0, line_color=COLORS["border"], line_width=1)

        if breakeven_month and breakeven_month <= chart_months:
            fig_be.add_trace(go.Scatter(
                x=[breakeven_month], y=[breakeven_cumulative[breakeven_month]],
                mode="markers+text", name="Break-even",
                marker=dict(size=14, color=COLORS["warning"], symbol="diamond"),
                text=[f"Month {breakeven_month}"], textposition="top center",
            ))

        fig_be.update_layout(
            xaxis_title="Months", yaxis_title="Cumulative Profit (NOK)",
            showlegend=False, yaxis=dict(separatethousands=True),
        )
        st.plotly_chart(fig_be)

    st.markdown("---")

    # ============================================================
    # CHART 2: Revenue & Cost Distribution
    # ============================================================
    st.subheader("Revenue & Cost Distribution")

    rev_per = monthly_lease * lease_term_months  # per cycle
    cost_per = blended_cost_per_product  # already blended across cycles
    margin_pct = operating_margin_strat

    profit_gap = rev_per - cost_per

    fig_rc = go.Figure()
    fig_rc.add_trace(go.Bar(
        x=["Revenue / Product / Cycle", "Blended Cost / Product / Cycle"],
        y=[rev_per, cost_per],
        marker_color=[COLORS["positive"], COLORS["negative"]],
        text=[sfmt(rev_per), sfmt(cost_per)],
        textposition="outside",
    ))

    # Profit gap annotation — bracket between the two bars
    gap_mid = (rev_per + cost_per) / 2
    gap_color = COLORS["positive"] if profit_gap >= 0 else COLORS["negative"]
    gap_label = f"+{sfmt(profit_gap)} NOK" if profit_gap >= 0 else f"{sfmt(profit_gap)} NOK"

    # Horizontal bracket line at gap midpoint
    fig_rc.add_shape(
        type="line", x0=0, x1=1, y0=rev_per, y1=rev_per,
        line=dict(color=gap_color, width=1, dash="dot"),
    )
    fig_rc.add_shape(
        type="line", x0=1, x1=1, y0=rev_per, y1=cost_per,
        line=dict(color=gap_color, width=2),
    )
    fig_rc.add_annotation(
        x=1, y=gap_mid,
        text=f"  <b>{gap_label}</b><br>  <span style='font-size:11px'>profit gap</span>",
        showarrow=False, xanchor="left",
        font=dict(size=14, color=gap_color),
    )
    fig_rc.add_annotation(
        x=0.5, y=max(rev_per, cost_per) * 1.18, xref="paper",
        text=f"Margin: {margin_pct:.0f}%", showarrow=False,
        font=dict(size=18, color=COLORS["primary"]),
    )
    fig_rc.update_layout(
        yaxis_title="NOK", showlegend=False,
        yaxis=dict(separatethousands=True),
    )
    st.plotly_chart(fig_rc)

    mfg_share = s_mfg_cost / reuse_cycles if reuse_cycles > 0 else s_mfg_cost
    st.caption(f"Blended cost breakdown: Mfg share {sfmt(mfg_share)} + logistics {sfmt(logistics_per_cycle)} + repair {sfmt(repair_per_cycle)} = **{sfmt(blended_cost_per_product)} NOK** per product per cycle")

    # ============================================================
    # AT SCALE (hidden — set show_at_scale=True to re-enable)
    # ============================================================
    show_at_scale = False
    if show_at_scale:
        st.markdown(f'<p style="color: {COLORS["text_subtle"]}; font-size: 1rem; text-transform: uppercase; letter-spacing: 1px;">Scale Projection</p>', unsafe_allow_html=True)
        st.subheader("At Scale: Customer Base Projection")

        scale_col1, scale_col2 = st.columns([1, 2])

        with scale_col1:
            st.slider("Customer Base", 500, 10000, step=100,
                      help="Target number of active customers", key="strategy_customer_base")
            customer_base = st.session_state.strategy_customer_base

            utilization_rate = 0.80
            fleet_needed = int(customer_base / utilization_rate)
            annual_revenue_scale = customer_base * monthly_lease * lease_term_months
            total_cost_scale = fleet_needed * blended_cost_per_product
            annual_profit_scale = annual_revenue_scale - total_cost_scale
            five_year_profit = annual_profit_scale * 5

            st.metric("Fleet Size Needed", f"{sfmt(fleet_needed)} units")
            st.metric("Annual Revenue", f"{sfmt(annual_revenue_scale)} NOK")
            st.metric("Total Blended Cost", f"{sfmt(total_cost_scale)} NOK")
            st.metric("Annual Profit", f"{sfmt(annual_profit_scale)} NOK")
            st.metric("5-Year Cumulative Profit", f"{sfmt(five_year_profit)} NOK")

        with scale_col2:
            st.markdown("**5-Year Cumulative Profit Trajectory**")

            months_range = list(range(0, 61))
            cumulative_profit = []
            cumulative = -fleet_needed * s_mfg_cost
            current_util = utilization_rate

            for month in months_range:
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
                x=months_range, y=cumulative_profit, mode="lines", name="Cumulative Profit",
                line=dict(color=COLORS["positive"], width=3), fill="tozeroy", fillcolor="rgba(18, 75, 95, 0.15)",
            ))
            fig_trajectory.add_hline(y=0, line_color=COLORS["border"], line_width=1)

            for cycle_month in range(lease_term_months, 61, lease_term_months):
                fig_trajectory.add_vline(x=cycle_month, line_dash="dot", line_color=COLORS["border"])

            for i, cp in enumerate(cumulative_profit):
                if cp >= 0 and i > 0:
                    fig_trajectory.add_trace(go.Scatter(
                        x=[i], y=[cp], mode="markers+text", name="Breakeven",
                        marker=dict(size=12, color=COLORS["warning"], symbol="diamond"),
                        text=["Breakeven"], textposition="top center",
                    ))
                    break

            fig_trajectory.update_layout(
                xaxis_title="Months", yaxis_title="Cumulative Profit (NOK)",
                showlegend=False, yaxis=dict(separatethousands=True),
            )
            st.plotly_chart(fig_trajectory)

            final_profit = cumulative_profit[-1]
            st.caption(f"5-year projection with {sfmt(fleet_needed)} unit fleet. Final cumulative profit: **{sfmt(final_profit)} NOK**")


# ============================================================
# VIEW: DESIGN
# ============================================================
elif selected_view == "Design":
    st.header("Product Design for Circularity")

    # ── Design-specific calculations from 3 sliders ──
    d_damage_rate = st.session_state.design_damage_rate / 100
    d_repairability_factor = st.session_state.design_repairability / 6
    d_spare_parts_factor = st.session_state.design_spare_parts / 100

    d_grade_a_pct = 1 - d_damage_rate
    d_grade_b_pct = d_damage_rate * d_repairability_factor * d_spare_parts_factor
    d_grade_c_pct = d_damage_rate - d_grade_b_pct
    d_recovery_rate = return_rate * (d_grade_a_pct + d_grade_b_pct)

    # Repair cost affected by repairability (easier repair = cheaper)
    base_repair = config["costs"]["refurbishment"]["grade_b"]
    d_repair_cost = base_repair * (1.4 - d_repairability_factor * 0.8)

    # Strategy foundation values
    s_portfolio = st.session_state.strategy_portfolio
    s_lease = st.session_state.strategy_monthly_lease
    s_mfg = st.session_state.strategy_mfg_cost
    s_cycles = st.session_state.strategy_reuse_cycles

    # ── 4a. Foundation section ──
    st.caption(f"Foundation: Built on C-Level Portfolio Decision  \n"
               f"Product Portfolio: **{sfmt(s_portfolio)} units** | "
               f"Monthly Lease: **{sfmt(s_lease)} NOK** | "
               f"Mfg Cost: **{sfmt(s_mfg)} NOK** | "
               f"Reuse Cycles: **{s_cycles}**")

    st.markdown('<div style="margin-top: 1rem;"></div>', unsafe_allow_html=True)

    # ── 4b. Hero metric: Recovery Rate ──
    st.markdown(f"""
    <div style="text-align: center; padding: 2rem 1.5rem; background: {COLORS['surface']};
        border-radius: 10px; border: 1px solid {COLORS['border']};">
        <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0;
           font-size: 1.3rem; font-weight: 700;">Recovery Rate</p>
        <p style="color: {COLORS['primary']}; margin: 0;
           font-size: 3rem; font-weight: 700;">{d_recovery_rate:.1%}</p>
        <p style="color: {COLORS['text_subtle']}; margin: 0.5rem 0 0 0;
           font-size: 0.95rem;">% of returned products that can be reused</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f'<p style="text-align: center; color: {COLORS["text_subtle"]}; font-size: 0.85rem; margin-top: 0.5rem;">'
                f'Affected by: Expected Damage Rate, Repairability Score, Spare Parts Availability</p>',
                unsafe_allow_html=True)

    st.markdown('<div style="margin-top: 1.5rem;"></div>', unsafe_allow_html=True)

    # ── 4c. Supporting metrics (2x2 grid) ──
    sup_left, sup_right = st.columns(2)

    with sup_left:
        st.markdown(f'<p style="color: {COLORS["text_muted"]}; font-size: 0.85rem; font-weight: 600; margin-bottom: 0.5rem;">Repair & Recovery</p>', unsafe_allow_html=True)
        # Repair Rate
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']};
            border-radius: 10px; border: 1px solid {COLORS['border']}; margin-bottom: 0.75rem;">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0;
               font-size: 1.2rem; font-weight: 700;">Repair Rate</p>
            <p style="color: {COLORS['warning']}; margin: 0;
               font-size: 2.4rem; font-weight: 700;">{d_grade_b_pct:.1%}</p>
        </div>
        """, unsafe_allow_html=True)
        # Scrap Rate
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']};
            border-radius: 10px; border: 1px solid {COLORS['border']};">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0;
               font-size: 1.2rem; font-weight: 700;">Scrap Rate</p>
            <p style="color: {COLORS['negative']}; margin: 0;
               font-size: 2.4rem; font-weight: 700;">{d_grade_c_pct:.1%}</p>
        </div>
        """, unsafe_allow_html=True)

    with sup_right:
        st.markdown(f'<p style="color: {COLORS["text_muted"]}; font-size: 0.85rem; font-weight: 600; margin-bottom: 0.5rem;">Waste & Quality</p>', unsafe_allow_html=True)
        # Grade A Rate
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']};
            border-radius: 10px; border: 1px solid {COLORS['border']}; margin-bottom: 0.75rem;">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0;
               font-size: 1.2rem; font-weight: 700;">Grade A Rate</p>
            <p style="color: {COLORS['positive']}; margin: 0;
               font-size: 2.4rem; font-weight: 700;">{d_grade_a_pct:.1%}</p>
        </div>
        """, unsafe_allow_html=True)
        # Repair Cost per Unit
        repair_cost_nok = d_repair_cost * 10  # EUR to NOK approx
        st.markdown(f"""
        <div style="text-align: center; padding: 1.5rem; background: {COLORS['surface']};
            border-radius: 10px; border: 1px solid {COLORS['border']};">
            <p style="color: {COLORS['text_muted']}; margin: 0 0 0.5rem 0;
               font-size: 1.2rem; font-weight: 700;">Repair Cost per Unit</p>
            <p style="color: {COLORS['secondary']}; margin: 0;
               font-size: 2.4rem; font-weight: 700;">{sfmt(int(repair_cost_nok))} <span style="font-size: 1.1rem; font-weight: 400; color: {COLORS['text_subtle']};">NOK</span></p>
            <p style="color: {COLORS['text_subtle']}; margin: 0.3rem 0 0 0;
               font-size: 0.8rem;">(Affected by repairability score)</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ── 4d. Chart 1: Design Choices → Return Grades ──
    st.subheader("Design Choices → Return Grades")
    st.markdown("Better design for durability and repairability reduces the damage rate and increases Grade A returns.")

    grades_df = pd.DataFrame({
        "Grade": ["A (Clean only)", "B (Repair needed)", "C (Scrap)"],
        "Percentage": [d_grade_a_pct * 100, d_grade_b_pct * 100, d_grade_c_pct * 100],
        "Refurb Cost": [int(d_repair_cost * 0.25), int(d_repair_cost), config["costs"]["refurbishment"]["grade_c"]],
    })

    fig_grades = px.bar(
        grades_df, x="Grade", y="Percentage", color="Grade",
        color_discrete_map={"A (Clean only)": COLORS["positive"], "B (Repair needed)": COLORS["warning"], "C (Scrap)": COLORS["negative"]},
        title="Return Grade Distribution", text="Percentage",
    )
    fig_grades.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig_grades.update_layout(showlegend=False, yaxis_title="% of Returns")
    st.plotly_chart(fig_grades)

    st.info(f"**Design insight:** At {st.session_state.design_damage_rate}% damage rate with repairability score "
            f"{st.session_state.design_repairability}/6, "
            f"**{d_grade_b_pct:.1%}** of products can be repaired while **{d_grade_c_pct:.1%}** are scrapped.")

    st.markdown("---")

    # ── 4e. Chart 2: Part Failure Distribution ──
    st.subheader("Part Failure Distribution")
    st.markdown("Which components fail most frequently, driving repair costs.")

    # Use BOM component names if available, otherwise defaults
    has_bom = "materials" in config and "bom" in config.get("materials", {})
    if has_bom:
        bom_keys = list(config["materials"]["bom"].keys())
        bom_names = [config["materials"]["bom"][k].get("name", k) for k in bom_keys]
        # Assign failure rates based on component type heuristics
        failure_map = {
            "wheels": 40, "tire": 40, "wheel": 40,
            "fabric": 20, "canopy": 20, "cover": 20, "mesh": 20,
            "hinge": 20, "joint": 20, "hitch": 15, "steel": 10,
            "fastener": 10, "hardware": 10,
            "foam": 8, "padding": 8,
            "frame": 5, "aluminum": 5, "shell": 10, "plastic": 10,
            "harness": 15,
        }
        raw_failures = []
        for k in bom_keys:
            name_lower = k.lower()
            rate = 5  # default
            for keyword, r in failure_map.items():
                if keyword in name_lower:
                    rate = r
                    break
            raw_failures.append(rate)
        # Normalize to 100%
        total_raw = sum(raw_failures)
        failure_pcts = [r / total_raw * 100 for r in raw_failures]
        failure_df = pd.DataFrame({"Component": bom_names, "Failure %": failure_pcts})
    else:
        failure_df = pd.DataFrame({
            "Component": ["Wheels", "Fabric/Cover", "Joints/Hinges", "Fasteners", "Frame", "Other"],
            "Failure %": [40, 20, 20, 10, 5, 5],
        })

    failure_df = failure_df.sort_values("Failure %", ascending=True)

    fig_failure = go.Figure(go.Bar(
        x=failure_df["Failure %"],
        y=failure_df["Component"],
        orientation="h",
        marker_color=COLORS["primary"],
        text=[f"{v:.0f}%" for v in failure_df["Failure %"]],
        textposition="outside",
    ))
    fig_failure.update_layout(
        xaxis_title="% of Total Failures",
        yaxis_title="",
        showlegend=False,
    )
    st.plotly_chart(fig_failure)

    st.caption("Prioritize design improvements on high-failure components to reduce damage rate and repair costs.")

    st.markdown("---")

    # ── 4f. Chart 3: Product Condition Degradation ──
    st.subheader("Product Condition Degradation")
    st.markdown("Estimated functional condition after each reuse cycle.")

    gauge_cols = st.columns(s_cycles)
    for i, col in enumerate(gauge_cols):
        cycle_num = i + 1
        functional_pct = (1 - d_damage_rate) ** cycle_num * 100
        # Color gradient: green → amber → red
        if functional_pct >= 80:
            gauge_color = COLORS["positive"]
        elif functional_pct >= 60:
            gauge_color = COLORS["warning"]
        else:
            gauge_color = COLORS["negative"]

        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=functional_pct,
            number={"suffix": "%", "font": {"size": 24}},
            title={"text": f"Cycle {cycle_num}", "font": {"size": 14}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1},
                "bar": {"color": gauge_color},
                "bgcolor": COLORS["surface"],
                "borderwidth": 1,
                "bordercolor": COLORS["border"],
                "steps": [
                    {"range": [0, 60], "color": "rgba(160, 68, 74, 0.1)"},
                    {"range": [60, 80], "color": "rgba(200, 121, 65, 0.1)"},
                    {"range": [80, 100], "color": "rgba(18, 75, 95, 0.1)"},
                ],
            },
        ))
        fig_gauge.update_layout(
            height=200,
            margin=dict(t=40, b=10, l=20, r=20),
        )
        with col:
            st.plotly_chart(fig_gauge, use_container_width=True)

    st.caption(f"Acceptable for recovery rate of {d_recovery_rate:.0%}")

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
            color_discrete_map={"A (Reusable)": COLORS["positive"], "B (Refurbish)": COLORS["warning"], "C (Scrap)": COLORS["negative"]},
            title="Return Grade Distribution", text="Percentage",
        )
        fig_grades.update_traces(texttemplate='%{text:.0f}%', textposition='outside')
        fig_grades.update_layout(showlegend=False, yaxis_title="% of Returns")
        st.plotly_chart(fig_grades)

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
                                   marker_color=COLORS["primary"], text=[f"€{v:.0f}" if v > 0 else "" for v in df_cycle_costs["Manufacturing"]], textposition="inside"))
        fig_cycle.add_trace(go.Bar(name="Refurbishment", x=df_cycle_costs["Cycle"], y=df_cycle_costs["Refurbishment"],
                                   marker_color=COLORS["info"], text=[f"€{v:.0f}" if v > 0 else "" for v in df_cycle_costs["Refurbishment"]], textposition="inside"))
        fig_cycle.add_trace(go.Bar(name="Logistics", x=df_cycle_costs["Cycle"], y=df_cycle_costs["Logistics"],
                                   marker_color=COLORS["secondary"], text=[f"€{v:.0f}" for v in df_cycle_costs["Logistics"]], textposition="inside"))
        fig_cycle.update_layout(barmode="stack", yaxis_title="Cost (EUR)", legend=dict(orientation="h", yanchor="bottom", y=1.02))
        st.plotly_chart(fig_cycle)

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
        name="In Service", marker_color=COLORS["positive"],
        text=[f"{v:.0f}" for v in lifecycle_df["Products in Service"]], textposition="outside",
    ))
    fig_products.add_trace(go.Bar(
        x=lifecycle_df["Cycle"], y=lifecycle_df["Products Lost"],
        name="Lost (non-returns + scrap)", marker_color=COLORS["negative"],
        text=[f"{v:.0f}" if v > 0 else "" for v in lifecycle_df["Products Lost"]], textposition="outside",
    ))
    fig_products.update_layout(
        barmode="group",
        yaxis_title="Number of Products (per 100)",
        yaxis=dict(range=[0, 110], rangemode='tozero'),
        xaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_products)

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
                connector={"line": {"color": COLORS["border"]}},
                increasing={"marker": {"color": COLORS["primary"]}},
                totals={"marker": {"color": COLORS["info"]}},
            ))
            fig_waterfall.update_layout(title=f"Manufacturing Cost: €{mfg_cost:.0f}", yaxis_title="EUR", showlegend=False)
            st.plotly_chart(fig_waterfall)

        with cost_col2:
            st.subheader("Bill of Materials")
            mat_df = pd.DataFrame(material_data)
            st.dataframe(mat_df.style.format({
                "Weight (kg)": "{:.1f}", "Cost/kg": "€{:.2f}",
                "Total Cost": "€{:.2f}", "Recycled %": "{:.0f}%",
            }), hide_index=True)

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
        name="Lease Cost (1 term)", marker_color=COLORS["primary"],
    ))

    if retail_price > 0:
        fig_customer.add_hline(y=retail_price, line_dash="dash", line_color=COLORS["negative"], line_width=2,
                               annotation_text=f"Retail: €{retail_price}", annotation_position="right")

    fig_customer.add_trace(go.Scatter(
        x=[lease_price], y=[lease_price * lease_term], mode="markers",
        name=f"Current (€{lease_price}/mo)", marker=dict(size=14, color=COLORS["warning"], symbol="star"),
    ))
    fig_customer.update_layout(title="Customer Cost vs Retail Price", xaxis_title="Monthly Lease Price (EUR)",
                               yaxis_title="Total Customer Cost (EUR)")
    st.plotly_chart(fig_customer)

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

