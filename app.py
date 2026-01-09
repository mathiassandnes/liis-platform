"""
LiiS Circular Economy Simulator
Interactive dashboard for exploring product configurations and CTI impact.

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

# Custom CSS for professional dark theme styling
st.markdown("""
<style>
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1a472a 0%, #2ecc71 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 20px rgba(46, 204, 113, 0.3);
    }
    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 2rem;
    }
    .main-header p {
        color: rgba(255,255,255,0.9);
        margin: 0.5rem 0 0 0;
    }

    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 1.8rem;
    }

    /* Section headers */
    .stMarkdown h2 {
        border-bottom: 2px solid #2ecc71;
        padding-bottom: 0.5rem;
    }

    /* Product image container */
    [data-testid="stImage"] {
        border-radius: 10px;
        background: #1a1f2e;
        padding: 10px;
    }

    /* Success/info boxes */
    .stSuccess, .stInfo {
        border-radius: 8px;
    }

    /* Tables */
    .stDataFrame {
        border-radius: 8px;
    }

    /* Expander */
    .streamlit-expanderHeader {
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>♻️ LiiS Circular Economy Simulator</h1>
    <p>Explore how product configurations affect CTI metrics and profitability</p>
</div>
""", unsafe_allow_html=True)


# Load product configs (no cache to pick up config changes)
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

# Sidebar - Product Selection
st.sidebar.header("Product Selection")
selected_product = st.sidebar.selectbox(
    "Choose a product",
    options=list(products.keys()),
    format_func=lambda x: products[x]["product"]["name"],
)

config = products[selected_product]

# ============================================================
# SIDEBAR CONTROLS
# ============================================================

# --- PRICING ---
st.sidebar.header("💰 Pricing")
lease_price = st.sidebar.slider(
    "Monthly Lease Price",
    min_value=10,
    max_value=60,
    value=config["pricing"]["lease_monthly"],
    step=1,
    format="€%d",
    help="What customers pay per month",
)

# --- CIRCULARITY ---
st.sidebar.markdown("---")
st.sidebar.header("♻️ Circularity")

return_rate_pct = st.sidebar.slider(
    "Return Rate",
    min_value=50,
    max_value=100,
    value=int(config["return_assumptions"]["return_rate"] * 100),
    step=5,
    format="%d%%",
    help="% of products returned at end of lease",
)
return_rate = return_rate_pct / 100

# Simplified: What % of returned products need significant repair?
default_refurb_pct = config["return_assumptions"]["grade_distribution"]["b"] + config["return_assumptions"]["grade_distribution"].get("c", 0.05)
refurb_needed_pct_slider = st.sidebar.slider(
    "Products Needing Repair",
    min_value=5,
    max_value=50,
    value=int(min(50, default_refurb_pct * 100)),
    step=5,
    format="%d%%",
    help="% of returns needing parts replacement (rest just need cleaning)",
)
refurb_needed_pct = refurb_needed_pct_slider / 100

# Derive grade distribution from single slider
grade_a_pct = 1.0 - refurb_needed_pct - 0.05  # 5% always scrap
grade_b_pct = refurb_needed_pct
grade_c_pct = 0.05  # Fixed 5% scrap rate

# --- COSTS ---
st.sidebar.markdown("---")
st.sidebar.header("💵 Costs")

mfg_cost = st.sidebar.slider(
    "Manufacturing Cost",
    min_value=50,
    max_value=250,
    value=config["costs"]["manufacturing_unit_cost"],
    step=10,
    format="€%d",
    help="Cost to manufacture a new unit",
)

# Simplified: single refurb cost (weighted average handled internally)
default_avg_refurb = (config["costs"]["refurbishment"]["grade_a"] * 0.7 +
                      config["costs"]["refurbishment"]["grade_b"] * 0.3)
avg_refurb_cost_input = st.sidebar.slider(
    "Avg. Refurbishment Cost",
    min_value=10,
    max_value=80,
    value=int(default_avg_refurb),
    step=5,
    format="€%d",
    help="Average cost to refurbish a returned product",
)

logistics = st.sidebar.slider(
    "Logistics (per cycle)",
    min_value=5,
    max_value=40,
    value=config["costs"]["logistics"]["delivery"] + config["costs"]["logistics"]["return"],
    step=5,
    format="€%d",
    help="Delivery + return shipping",
)

# Derive individual refurb costs from average (for calculations that need them)
refurb_a = int(avg_refurb_cost_input * 0.4)  # Grade A is ~40% of average
refurb_b = int(avg_refurb_cost_input * 1.8)  # Grade B is ~180% of average

# Fixed simulation parameter (not exposed)
customers_per_month = 10

# ============================================================
# PRODUCT HEADER (uses slider values)
# ============================================================
product_info = config["product"]
retail_price = product_info.get("retail_price", 0)
lease_term = config["pricing"]["lease_term_months"]
total_lease_cost = lease_price * lease_term  # Uses slider value

# Create header with image and product info
header_col1, header_col2 = st.columns([1, 2])

with header_col1:
    if "image_url" in product_info:
        st.image(product_info["image_url"], width=280)

with header_col2:
    st.subheader(product_info["name"])
    st.caption(f"**{product_info['brand']}** | {product_info.get('safety_standard', '')}")
    st.markdown(product_info["description"])

    # Features list
    if "features" in product_info:
        with st.expander("Key Features", expanded=False):
            for feature in product_info["features"]:
                st.markdown(f"- {feature}")

    # Price comparison
    if retail_price > 0:
        price_cols = st.columns(3)
        with price_cols[0]:
            st.metric("Retail Price", f"€{retail_price:,}")
        with price_cols[1]:
            st.metric("LiiS Lease", f"€{lease_price}/mo",  # Uses slider value
                     delta=f"€{total_lease_cost} total ({lease_term}mo)")
        with price_cols[2]:
            savings_vs_buy = retail_price - total_lease_cost
            if savings_vs_buy > 0:
                st.metric("vs Buying", f"Save €{savings_vs_buy:,}",
                         delta=f"{savings_vs_buy/retail_price*100:.0f}% less")
            else:
                st.metric("vs Buying", f"€{-savings_vs_buy:,} more",
                         help="Premium for flexibility and circularity")

st.markdown("---")

# Calculate EoLRR (End-of-Life Recovery Rate)
eolrr = return_rate * (grade_a_pct + grade_b_pct)

# Use the slider value directly for avg refurb cost
avg_refurb_cost = avg_refurb_cost_input

# Unit costs
new_unit_cost = mfg_cost + logistics
refurb_unit_cost = avg_refurb_cost + logistics

# Revenue per customer
revenue_per_customer = lease_price * lease_term

# ============================================================
# SECTION 1: KEY METRICS
# ============================================================
st.header("Key Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "EoLRR",
        f"{eolrr:.1%}",
        delta=f"{(eolrr - config['cti_parameters']['target_eolrr']):.1%}",
        delta_color="normal",
        help="End-of-Life Recovery Rate = Return Rate × (Grade A + B)",
    )

with col2:
    st.metric(
        "New Unit Cost",
        f"€{new_unit_cost:.0f}",
        help="Manufacturing + Logistics",
    )

with col3:
    st.metric(
        "Refurb Unit Cost",
        f"€{refurb_unit_cost:.0f}",
        delta=f"-€{new_unit_cost - refurb_unit_cost:.0f} vs new",
        delta_color="normal",
        help="Refurbishment + Logistics",
    )

with col4:
    st.metric(
        "Revenue per Customer",
        f"€{revenue_per_customer:.0f}",
        help=f"€{lease_price}/month × {lease_term} months",
    )

# ============================================================
# SECTION 2: COST BREAKDOWN (NEW)
# ============================================================
st.markdown("---")
st.header("Manufacturing Cost Breakdown")

# Check if materials data exists in config
has_materials = "materials" in config and "bom" in config.get("materials", {})
has_labor = "labor" in config
has_overhead = "overhead" in config

if has_materials and has_labor and has_overhead:
    # First, collect adjustable recycled content for recyclable materials
    bom = config["materials"]["bom"]

    # Create expander for recycled content adjustments
    with st.expander("Adjust Recycled Content (click to expand)", expanded=False):
        st.markdown("**Adjust recycled material percentages to see cost impact:**")
        recycled_sliders = {}
        slider_cols = st.columns(3)
        col_idx = 0

        for component_key, component in bom.items():
            if "virgin_cost_per_kg" in component:  # Has recyclable option
                default_pct = component.get("recycled_content_pct", 0)
                with slider_cols[col_idx % 3]:
                    recycled_sliders[component_key] = st.slider(
                        f"{component.get('name', component_key)}",
                        min_value=0,
                        max_value=100,
                        value=int(default_pct * 100),
                        step=5,
                        key=f"recycled_{selected_product}_{component_key}",
                        help=f"Virgin: €{component['virgin_cost_per_kg']:.2f}/kg, Recycled: €{component.get('recycled_cost_per_kg', component['virgin_cost_per_kg']):.2f}/kg"
                    )
                col_idx += 1

    # Calculate material costs from BOM with slider values
    material_data = []
    total_material_cost = 0
    total_material_cost_virgin = 0  # For comparison
    total_weight = 0

    for component_key, component in bom.items():
        weight = component.get("weight_kg", 0)
        total_weight += weight

        # Calculate cost based on virgin/recycled content
        if "virgin_cost_per_kg" in component:
            # Use slider value if available, otherwise use config default
            recycled_pct = recycled_sliders.get(component_key, component.get("recycled_content_pct", 0) * 100) / 100
            virgin_cost = component["virgin_cost_per_kg"]
            recycled_cost = component.get("recycled_cost_per_kg", virgin_cost)
            cost_per_kg = (virgin_cost * (1 - recycled_pct)) + (recycled_cost * recycled_pct)
            cost = weight * cost_per_kg
            cost_virgin = weight * virgin_cost  # 100% virgin comparison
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

    # Get labor and overhead costs
    labor_cost = config["labor"]["manufacturing"].get("total",
                    config["labor"]["manufacturing"]["hours_per_unit"] *
                    config["labor"]["manufacturing"]["hourly_rate"])
    overhead_cost = config["overhead"]["manufacturing_per_unit"]

    # Display waterfall chart
    cost_col1, cost_col2 = st.columns([1, 1])

    with cost_col1:
        st.subheader("Cost Waterfall")

        # Create waterfall data
        waterfall_data = [
            {"Category": "Materials", "Amount": total_material_cost, "Type": "relative"},
            {"Category": "Labor", "Amount": labor_cost, "Type": "relative"},
            {"Category": "Overhead", "Amount": overhead_cost, "Type": "relative"},
            {"Category": "Total", "Amount": total_material_cost + labor_cost + overhead_cost, "Type": "total"},
        ]

        fig_waterfall = go.Figure(go.Waterfall(
            name="Cost Breakdown",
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

        fig_waterfall.update_layout(
            title=f"Manufacturing Cost: €{mfg_cost:.0f}",
            yaxis_title="EUR",
            showlegend=False,
        )

        st.plotly_chart(fig_waterfall, width="stretch")

        # Show cost split percentages
        st.markdown(f"""
        | Category | Amount | % of Total |
        |----------|--------|------------|
        | Materials | €{total_material_cost:.0f} | {total_material_cost/mfg_cost*100:.0f}% |
        | Labor | €{labor_cost:.0f} | {labor_cost/mfg_cost*100:.0f}% |
        | Overhead | €{overhead_cost:.0f} | {overhead_cost/mfg_cost*100:.0f}% |
        """)

    with cost_col2:
        st.subheader("Bill of Materials")

        # Create material breakdown table
        mat_df = pd.DataFrame(material_data)

        # Display as styled dataframe
        st.dataframe(
            mat_df.style.format({
                "Weight (kg)": "{:.1f}",
                "Cost/kg": "€{:.2f}",
                "Total Cost": "€{:.2f}",
                "Recycled %": "{:.0f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )

        # Summary stats
        recyclable_weight = sum(m["Weight (kg)"] for m in material_data if m["Recyclable"] == "Yes")
        recyclable_pct = recyclable_weight / total_weight * 100 if total_weight > 0 else 0
        cost_savings = total_material_cost_virgin - total_material_cost

        st.markdown(f"""
        **Summary:**
        - Total Weight: **{total_weight:.1f} kg**
        - Total Material Cost: **€{total_material_cost:.2f}**
        - Recyclable Materials: **{recyclable_pct:.0f}%** by weight
        """)

        # Show savings if using recycled materials
        if cost_savings > 0:
            st.success(f"Recycled content saves **€{cost_savings:.2f}** vs 100% virgin materials ({cost_savings/total_material_cost_virgin*100:.1f}% reduction)")
        elif cost_savings == 0:
            st.info("Adjust recycled content sliders above to see potential cost savings")

else:
    st.info("Detailed cost breakdown not available for this product. Add `materials`, `labor`, and `overhead` sections to the config.")

# ============================================================
# SECTION 3: PER-PRODUCT ECONOMICS (Main Chart)
# ============================================================
st.markdown("---")
st.header("Per-Product Economics: Single Unit Over Multiple Cycles")

st.markdown("""
**How to read this:** Track a single product through its lifetime. In the circular model,
higher upfront manufacturing cost is offset by reuse - each additional cycle only costs refurbishment.
""")

# Calculate per-product economics over multiple use cycles
max_cycles = config["design"]["max_cycles"]
design_lifetime = config["design"]["lifetime_years"]
use_cycle_years = config["design"]["use_cycle_years"]

# Build per-product data
product_data = []

# Track cumulative values for ONE product
circular_cum_cost = 0
circular_cum_revenue = 0
circular_cum_profit = 0

linear_cum_cost = 0
linear_cum_revenue = 0
linear_cum_profit = 0

for cycle in range(1, max_cycles + 1):
    # === CIRCULAR MODEL (one product, multiple cycles) ===
    if cycle == 1:
        cycle_cost = new_unit_cost  # First cycle: full manufacturing
    else:
        # Probability of successful return and refurb
        cycle_cost = refurb_unit_cost  # Subsequent cycles: just refurbishment

    circular_cum_cost += cycle_cost
    circular_cum_revenue += revenue_per_customer
    circular_cum_profit = circular_cum_revenue - circular_cum_cost

    # === LINEAR MODEL (new product each cycle) ===
    linear_cum_cost += new_unit_cost
    linear_cum_revenue += revenue_per_customer
    linear_cum_profit = linear_cum_revenue - linear_cum_cost

    # Cost per use (amortized)
    circular_cost_per_use = circular_cum_cost / cycle
    linear_cost_per_use = new_unit_cost  # Always the same

    product_data.append({
        "Cycle": cycle,
        "Cycle Label": f"Cycle {cycle}",
        "Years": cycle * use_cycle_years,
        # Circular
        "Circular: Cycle Cost": cycle_cost,
        "Circular: Cumulative Cost": circular_cum_cost,
        "Circular: Cumulative Revenue": circular_cum_revenue,
        "Circular: Cumulative Profit": circular_cum_profit,
        "Circular: Cost per Use": circular_cost_per_use,
        # Linear (equivalent # of products)
        "Linear: Cumulative Cost": linear_cum_cost,
        "Linear: Cumulative Revenue": linear_cum_revenue,
        "Linear: Cumulative Profit": linear_cum_profit,
        "Linear: Cost per Use": linear_cost_per_use,
    })

df_product = pd.DataFrame(product_data)

# Create two columns for charts
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Cumulative Profit per Product")

    fig_profit = go.Figure()

    # Circular model - cumulative profit
    fig_profit.add_trace(go.Scatter(
        x=df_product["Cycle"],
        y=df_product["Circular: Cumulative Profit"],
        name="Circular (1 product reused)",
        mode="lines+markers",
        line=dict(color="#2ecc71", width=3),
        marker=dict(size=12),
    ))

    # Linear model - cumulative profit (need N products for N cycles)
    fig_profit.add_trace(go.Scatter(
        x=df_product["Cycle"],
        y=df_product["Linear: Cumulative Profit"],
        name="Linear (N new products)",
        mode="lines+markers",
        line=dict(color="#e74c3c", width=3),
        marker=dict(size=12),
    ))

    fig_profit.update_layout(
        xaxis_title="Use Cycle",
        yaxis_title="Cumulative Profit (EUR)",
        hovermode="x unified",
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    )

    st.plotly_chart(fig_profit, width="stretch")

with chart_col2:
    st.subheader("Cost per Use Cycle (Amortized)")

    fig_cost = go.Figure()

    # Circular: cost per use drops as product is reused
    fig_cost.add_trace(go.Bar(
        x=df_product["Cycle Label"],
        y=df_product["Circular: Cost per Use"],
        name="Circular (amortized)",
        marker_color="#2ecc71",
        text=[f"€{c:.0f}" for c in df_product["Circular: Cost per Use"]],
        textposition="outside",
    ))

    # Linear: cost per use is always the same
    fig_cost.add_trace(go.Bar(
        x=df_product["Cycle Label"],
        y=df_product["Linear: Cost per Use"],
        name="Linear (always new)",
        marker_color="#e74c3c",
        text=[f"€{c:.0f}" for c in df_product["Linear: Cost per Use"]],
        textposition="outside",
    ))

    fig_cost.update_layout(
        xaxis_title="Use Cycle",
        yaxis_title="Cost per Use (EUR)",
        barmode="group",
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    )

    st.plotly_chart(fig_cost, width="stretch")

# Summary table
st.subheader("Per-Product Summary")

summary_df = pd.DataFrame({
    "Metric": [
        "Products needed",
        "Total cost",
        f"Total revenue ({max_cycles} cycles)",
        "Total profit",
        "Profit margin",
        "Cost per use cycle",
    ],
    "Circular Model": [
        "1",
        f"€{circular_cum_cost:.0f}",
        f"€{circular_cum_revenue:.0f}",
        f"€{circular_cum_profit:.0f}",
        f"{circular_cum_profit/circular_cum_revenue*100:.0f}%",
        f"€{circular_cum_cost/max_cycles:.0f}",
    ],
    "Linear Model": [
        f"{max_cycles}",
        f"€{linear_cum_cost:.0f}",
        f"€{linear_cum_revenue:.0f}",
        f"€{linear_cum_profit:.0f}",
        f"{linear_cum_profit/linear_cum_revenue*100:.0f}%",
        f"€{new_unit_cost:.0f}",
    ],
    "Advantage": [
        f"{max_cycles - 1} fewer",
        f"€{linear_cum_cost - circular_cum_cost:.0f} saved",
        "Same",
        f"+€{circular_cum_profit - linear_cum_profit:.0f}",
        f"+{(circular_cum_profit/circular_cum_revenue - linear_cum_profit/linear_cum_revenue)*100:.0f}pp",
        f"€{new_unit_cost - circular_cum_cost/max_cycles:.0f} less",
    ],
})

st.dataframe(summary_df, use_container_width=True, hide_index=True)

# Highlight the key insight
profit_advantage = circular_cum_profit - linear_cum_profit
cost_savings = linear_cum_cost - circular_cum_cost

if profit_advantage > 0:
    st.success(f"""
    **Circular advantage:** By reusing 1 product for {max_cycles} cycles instead of buying {max_cycles} new ones:
    - Save **€{cost_savings:.0f}** in costs ({cost_savings/linear_cum_cost*100:.0f}% reduction)
    - Earn **€{profit_advantage:.0f}** more profit per product lifecycle
    """)

# ============================================================
# SECTION 4: COST PER CYCLE BREAKDOWN
# ============================================================
st.markdown("---")
st.header("Cost Breakdown by Cycle")

cycle_col1, cycle_col2 = st.columns(2)

with cycle_col1:
    st.subheader("What You Pay Each Cycle")

    # Create stacked bar chart showing cost components per cycle
    cycle_costs = []
    for cycle in range(1, max_cycles + 1):
        if cycle == 1:
            cycle_costs.append({
                "Cycle": f"Cycle {cycle}",
                "Manufacturing": mfg_cost,
                "Refurbishment": 0,
                "Logistics": logistics,
            })
        else:
            cycle_costs.append({
                "Cycle": f"Cycle {cycle}",
                "Manufacturing": 0,
                "Refurbishment": avg_refurb_cost,
                "Logistics": logistics,
            })

    df_cycle_costs = pd.DataFrame(cycle_costs)

    fig_cycle = go.Figure()
    fig_cycle.add_trace(go.Bar(
        name="Manufacturing",
        x=df_cycle_costs["Cycle"],
        y=df_cycle_costs["Manufacturing"],
        marker_color="#3498db",
        text=[f"€{v:.0f}" if v > 0 else "" for v in df_cycle_costs["Manufacturing"]],
        textposition="inside",
    ))
    fig_cycle.add_trace(go.Bar(
        name="Refurbishment",
        x=df_cycle_costs["Cycle"],
        y=df_cycle_costs["Refurbishment"],
        marker_color="#2ecc71",
        text=[f"€{v:.0f}" if v > 0 else "" for v in df_cycle_costs["Refurbishment"]],
        textposition="inside",
    ))
    fig_cycle.add_trace(go.Bar(
        name="Logistics",
        x=df_cycle_costs["Cycle"],
        y=df_cycle_costs["Logistics"],
        marker_color="#9b59b6",
        text=[f"€{v:.0f}" for v in df_cycle_costs["Logistics"]],
        textposition="inside",
    ))

    fig_cycle.update_layout(
        barmode="stack",
        yaxis_title="Cost (EUR)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )

    st.plotly_chart(fig_cycle, width="stretch")

    st.markdown(f"""
    **Key insight:** Cycle 1 costs **€{new_unit_cost:.0f}** (manufacturing + logistics).
    Cycles 2+ cost only **€{refurb_unit_cost:.0f}** (refurbishment + logistics) - a **{(1-refurb_unit_cost/new_unit_cost)*100:.0f}% reduction**.
    """)

with cycle_col2:
    st.subheader("Grade Distribution & Costs")

    st.markdown("What happens to returned products:")

    grades_df = pd.DataFrame({
        "Grade": ["A (Reusable)", "B (Refurbish)", "C (Scrap)"],
        "Percentage": [grade_a_pct * 100, grade_b_pct * 100, grade_c_pct * 100],
        "Refurb Cost": [refurb_a, refurb_b, config["costs"]["refurbishment"]["grade_c"]],
    })

    fig_grades = px.bar(
        grades_df,
        x="Grade",
        y="Percentage",
        color="Grade",
        color_discrete_map={
            "A (Reusable)": "#2ecc71",
            "B (Refurbish)": "#f1c40f",
            "C (Scrap)": "#e74c3c",
        },
        title="Return Grade Distribution",
        text="Percentage",
    )
    fig_grades.update_traces(texttemplate='%{text:.0f}%', textposition='outside')
    fig_grades.update_layout(showlegend=False, yaxis_title="% of Returns")
    st.plotly_chart(fig_grades, width="stretch")

# ============================================================
# SECTION 5: PRODUCT & MATERIAL LIFECYCLE
# ============================================================
st.markdown("---")
st.header("Product & Material Lifecycle")

st.markdown("""
Track **100 products** through their lifecycle. Products are **repaired and kept in service** -
parts get replaced, with old parts recycled or discarded.
""")

# Simulate product and material flow through cycles
lifecycle_data = []
starting_units = 100

# Products in circulation (repairs keep them going)
products_in_service = starting_units
products_lost = 0  # Only from non-returns

# Material/parts tracking (as % of original material)
original_material_pct = 100  # Start with 100% original parts
new_parts_added_pct = 0  # Cumulative new parts added through repairs
parts_recycled_pct = 0  # Old parts sent to recycling
parts_discarded_pct = 0  # Old parts discarded (non-recyclable)

# Estimate: Grade B refurb replaces ~20% of parts, Grade A replaces ~5%
parts_replaced_grade_a = 0.05  # 5% parts refreshed in Grade A
parts_replaced_grade_b = 0.20  # 20% parts replaced in Grade B
recyclable_fraction = 0.60  # 60% of replaced parts can be recycled

for cycle in range(0, max_cycles + 1):
    if cycle == 0:
        lifecycle_data.append({
            "Cycle": "New",
            "Products in Service": products_in_service,
            "Products Lost": products_lost,
            "Original Material %": original_material_pct,
            "New Parts Added %": new_parts_added_pct,
            "Parts Recycled %": parts_recycled_pct,
            "Parts Discarded %": parts_discarded_pct,
        })
    else:
        # Products: some don't return (lost), rest continue
        returned = products_in_service * return_rate
        not_returned = products_in_service * (1 - return_rate)
        products_lost += not_returned

        # Of returned products:
        grade_a_units = returned * grade_a_pct
        grade_b_units = returned * grade_b_pct
        grade_c_units = returned * grade_c_pct

        # Grade C products are fully scrapped - materials recycled
        products_lost += grade_c_units  # These products don't continue

        # Products continuing (repaired)
        products_in_service = grade_a_units + grade_b_units

        # Material flow from repairs
        # Grade A: minor refresh (5% parts)
        parts_from_a = grade_a_units / starting_units * parts_replaced_grade_a * 100
        # Grade B: significant repair (20% parts)
        parts_from_b = grade_b_units / starting_units * parts_replaced_grade_b * 100
        # Grade C: 100% of materials from scrapped units
        parts_from_c = grade_c_units / starting_units * 100

        total_parts_replaced = parts_from_a + parts_from_b + parts_from_c

        # Old parts: some recycled, some discarded
        parts_recycled_pct += total_parts_replaced * recyclable_fraction
        parts_discarded_pct += total_parts_replaced * (1 - recyclable_fraction)

        # New parts added to keep products running
        new_parts_added_pct += parts_from_a + parts_from_b

        # Original material decreases as parts are replaced
        original_material_pct = max(0, 100 - new_parts_added_pct)

        lifecycle_data.append({
            "Cycle": f"Cycle {cycle}",
            "Products in Service": products_in_service,
            "Products Lost": products_lost,
            "Original Material %": original_material_pct,
            "New Parts Added %": new_parts_added_pct,
            "Parts Recycled %": parts_recycled_pct,
            "Parts Discarded %": parts_discarded_pct,
        })

lifecycle_df = pd.DataFrame(lifecycle_data)

lifecycle_col1, lifecycle_col2 = st.columns(2)

with lifecycle_col1:
    st.subheader("Products in Service")

    fig_products = go.Figure()

    # Products still in service
    fig_products.add_trace(go.Bar(
        x=lifecycle_df["Cycle"],
        y=lifecycle_df["Products in Service"],
        name="In Service",
        marker_color="#2ecc71",
        text=[f"{v:.0f}" for v in lifecycle_df["Products in Service"]],
        textposition="outside",
    ))

    # Products lost (stacked)
    fig_products.add_trace(go.Bar(
        x=lifecycle_df["Cycle"],
        y=lifecycle_df["Products Lost"],
        name="Lost (non-returns + scrap)",
        marker_color="#e74c3c",
        text=[f"{v:.0f}" if v > 0 else "" for v in lifecycle_df["Products Lost"]],
        textposition="outside",
    ))

    fig_products.update_layout(
        barmode="group",
        yaxis_title="Number of Products",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )

    st.plotly_chart(fig_products, width="stretch")

    final_in_service = lifecycle_df.iloc[-1]["Products in Service"]
    final_lost = lifecycle_df.iloc[-1]["Products Lost"]
    st.markdown(f"After {max_cycles} cycles: **{final_in_service:.0f}** products still serviceable, **{final_lost:.0f}** lost")

with lifecycle_col2:
    st.subheader("Material Composition Over Time")

    fig_materials = go.Figure()

    # Stacked area showing material composition
    fig_materials.add_trace(go.Scatter(
        x=lifecycle_df["Cycle"],
        y=lifecycle_df["Original Material %"],
        name="Original Parts",
        mode="lines",
        fill="tozeroy",
        line=dict(color="#3498db", width=0),
        fillcolor="rgba(52, 152, 219, 0.7)",
    ))

    fig_materials.add_trace(go.Scatter(
        x=lifecycle_df["Cycle"],
        y=lifecycle_df["Original Material %"] + lifecycle_df["New Parts Added %"],
        name="Replacement Parts",
        mode="lines",
        fill="tonexty",
        line=dict(color="#2ecc71", width=0),
        fillcolor="rgba(46, 204, 113, 0.7)",
    ))

    fig_materials.update_layout(
        yaxis_title="Material Composition (%)",
        yaxis_range=[0, 120],
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        hovermode="x unified",
    )

    st.plotly_chart(fig_materials, width="stretch")

    final_original = lifecycle_df.iloc[-1]["Original Material %"]
    final_new = lifecycle_df.iloc[-1]["New Parts Added %"]
    st.markdown(f"After {max_cycles} cycles: **{final_original:.0f}%** original parts, **{final_new:.0f}%** replacement parts")

# Material flow summary
st.subheader("Material Flow Summary")

flow_col1, flow_col2, flow_col3 = st.columns(3)

final_recycled = lifecycle_df.iloc[-1]["Parts Recycled %"]
final_discarded = lifecycle_df.iloc[-1]["Parts Discarded %"]

with flow_col1:
    st.metric(
        "Parts Recycled",
        f"{final_recycled:.0f}%",
        help="Old parts sent for recycling during repairs"
    )

with flow_col2:
    st.metric(
        "Parts Discarded",
        f"{final_discarded:.0f}%",
        help="Non-recyclable parts disposed"
    )

with flow_col3:
    circularity = final_recycled / (final_recycled + final_discarded) * 100 if (final_recycled + final_discarded) > 0 else 0
    st.metric(
        "Material Circularity",
        f"{circularity:.0f}%",
        help="% of replaced parts that were recycled"
    )

# ============================================================
# SECTION 6: CYCLE SENSITIVITY
# ============================================================
st.markdown("---")
st.header("Sensitivity: Impact of Reuse Cycles")

st.markdown("How does changing the number of reuse cycles affect the circular advantage?")

# Calculate profit advantage for different cycle counts
sensitivity_data = []
for test_cycles in range(1, 6):
    # Circular: 1 product, N cycles
    circ_cost = new_unit_cost + (test_cycles - 1) * refurb_unit_cost
    circ_revenue = test_cycles * revenue_per_customer
    circ_profit = circ_revenue - circ_cost

    # Linear: N products, 1 cycle each
    lin_cost = test_cycles * new_unit_cost
    lin_revenue = test_cycles * revenue_per_customer
    lin_profit = lin_revenue - lin_cost

    advantage = circ_profit - lin_profit
    cost_saved = lin_cost - circ_cost

    sensitivity_data.append({
        "Cycles": test_cycles,
        "Circular Profit": circ_profit,
        "Linear Profit": lin_profit,
        "Profit Advantage": advantage,
        "Cost Saved": cost_saved,
    })

sens_df = pd.DataFrame(sensitivity_data)

sens_col1, sens_col2 = st.columns(2)

with sens_col1:
    fig_sens = go.Figure()

    fig_sens.add_trace(go.Bar(
        x=sens_df["Cycles"],
        y=sens_df["Profit Advantage"],
        name="Profit Advantage",
        marker_color=["#e74c3c" if x <= 0 else "#2ecc71" for x in sens_df["Profit Advantage"]],
        text=[f"€{v:,.0f}" for v in sens_df["Profit Advantage"]],
        textposition="outside",
    ))

    fig_sens.update_layout(
        title="Circular vs Linear: Profit Advantage by # of Cycles",
        xaxis_title="Number of Use Cycles",
        yaxis_title="Profit Advantage (EUR)",
        xaxis=dict(tickmode='linear', tick0=1, dtick=1),
    )

    # Mark current setting
    fig_sens.add_vline(x=max_cycles, line_dash="dash", line_color="blue",
                       annotation_text=f"Current: {max_cycles} cycles")

    st.plotly_chart(fig_sens, width="stretch")

with sens_col2:
    fig_cost_saved = go.Figure()

    fig_cost_saved.add_trace(go.Bar(
        x=sens_df["Cycles"],
        y=sens_df["Cost Saved"],
        name="Cost Saved",
        marker_color="#3498db",
        text=[f"€{v:,.0f}" for v in sens_df["Cost Saved"]],
        textposition="outside",
    ))

    fig_cost_saved.update_layout(
        title="Cost Savings from Reuse",
        xaxis_title="Number of Use Cycles",
        yaxis_title="Cost Saved vs Linear (EUR)",
        xaxis=dict(tickmode='linear', tick0=1, dtick=1),
    )

    st.plotly_chart(fig_cost_saved, width="stretch")

# Show the math
st.markdown(f"""
**The circular math:**
- Each additional cycle after the first saves **€{new_unit_cost - refurb_unit_cost:.0f}** (manufacturing vs refurb cost)
- At **{max_cycles} cycles**, you save **€{(max_cycles-1) * (new_unit_cost - refurb_unit_cost):.0f}** in costs
- Break-even happens after just **1 cycle** (circular starts equal, then pulls ahead)
""")

# ============================================================
# SECTION 7: FLEET SCALE ECONOMICS
# ============================================================
st.markdown("---")
st.header("Fleet Scale Economics: Volume Advantage")

st.markdown("""
**The service model advantage:** With fewer products in circulation, serve more customers over time.
This is the key to proving the circular business case at scale.
""")

# Fleet sizes to analyze (Jonas's request: 500, 1000, 5000)
fleet_sizes = [500, 1000, 2000, 5000]

scale_data = []
for fleet in fleet_sizes:
    # Circular: fleet × cycles = total customers served
    customers_served = fleet * max_cycles

    # Circular costs: first cycle mfg, subsequent cycles refurb
    circular_mfg_cost = fleet * new_unit_cost
    circular_refurb_cost = fleet * (max_cycles - 1) * refurb_unit_cost
    circular_total_cost = circular_mfg_cost + circular_refurb_cost
    circular_revenue = customers_served * revenue_per_customer
    circular_profit = circular_revenue - circular_total_cost

    # Linear equivalent: to serve same customers, need to manufacture that many products
    linear_products_needed = customers_served  # 1 product per customer
    linear_cost = linear_products_needed * new_unit_cost
    linear_revenue = customers_served * revenue_per_customer
    linear_profit = linear_revenue - linear_cost

    # Savings
    products_saved = linear_products_needed - fleet
    cost_saved = linear_cost - circular_total_cost
    profit_advantage = circular_profit - linear_profit

    # CO2 savings (fewer products manufactured)
    co2_per_unit = config["environmental"]["co2_manufacturing_kg"]
    co2_saved = products_saved * co2_per_unit

    scale_data.append({
        "Fleet Size": fleet,
        "Fleet Label": f"{fleet:,}",
        "Customers Served": customers_served,
        "Circular Profit": circular_profit,
        "Linear Profit": linear_profit,
        "Profit Advantage": profit_advantage,
        "Products Saved": products_saved,
        "Cost Saved": cost_saved,
        "CO2 Saved (kg)": co2_saved,
        "Linear Products Needed": linear_products_needed,
    })

scale_df = pd.DataFrame(scale_data)

scale_col1, scale_col2 = st.columns(2)

with scale_col1:
    st.subheader("Profit at Scale: Circular vs Linear")

    fig_scale = go.Figure()

    # Circular profit
    fig_scale.add_trace(go.Bar(
        x=scale_df["Fleet Label"],
        y=scale_df["Circular Profit"],
        name=f"Circular ({max_cycles} cycles)",
        marker_color="#2ecc71",
        text=[f"€{v:,.0f}" for v in scale_df["Circular Profit"]],
        textposition="outside",
    ))

    # Linear profit (same customers)
    fig_scale.add_trace(go.Bar(
        x=scale_df["Fleet Label"],
        y=scale_df["Linear Profit"],
        name="Linear (sell once)",
        marker_color="#e74c3c",
        text=[f"€{v:,.0f}" for v in scale_df["Linear Profit"]],
        textposition="outside",
    ))

    fig_scale.update_layout(
        xaxis_title="Fleet Size (products in circulation)",
        yaxis_title="Total Profit (EUR)",
        barmode="group",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )

    st.plotly_chart(fig_scale, width="stretch")

with scale_col2:
    st.subheader("Products Needed to Serve Same Customers")

    fig_products = go.Figure()

    # Circular: products needed
    fig_products.add_trace(go.Bar(
        x=scale_df["Fleet Label"],
        y=scale_df["Fleet Size"],
        name="Circular (reuse)",
        marker_color="#2ecc71",
        text=[f"{v:,}" for v in scale_df["Fleet Size"]],
        textposition="outside",
    ))

    # Linear: products needed
    fig_products.add_trace(go.Bar(
        x=scale_df["Fleet Label"],
        y=scale_df["Linear Products Needed"],
        name="Linear (sell each)",
        marker_color="#e74c3c",
        text=[f"{v:,}" for v in scale_df["Linear Products Needed"]],
        textposition="outside",
    ))

    fig_products.update_layout(
        xaxis_title="Fleet Size Target",
        yaxis_title="Products to Manufacture",
        barmode="group",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )

    st.plotly_chart(fig_products, width="stretch")

# Key insight box for Jonas's pitch
st.subheader("The Business Case")

# Use 5000 as the key example
key_fleet = 5000
key_data = scale_df[scale_df["Fleet Size"] == key_fleet].iloc[0]

metric_cols = st.columns(4)
with metric_cols[0]:
    st.metric(
        "Fleet Size",
        f"{key_fleet:,}",
        help="Products in circulation"
    )
with metric_cols[1]:
    st.metric(
        "Customers Served",
        f"{key_data['Customers Served']:,}",
        delta=f"{max_cycles} cycles",
        help="Total families served over product lifetime"
    )
with metric_cols[2]:
    st.metric(
        "Products Saved",
        f"{key_data['Products Saved']:,}",
        delta=f"vs linear",
        help="Fewer products to manufacture"
    )
with metric_cols[3]:
    st.metric(
        "Extra Profit",
        f"€{key_data['Profit Advantage']:,.0f}",
        delta=f"vs selling {key_data['Linear Products Needed']:,}",
        help="Circular profit advantage"
    )

st.success(f"""
**Jonas's pitch:** With **{key_fleet:,} products** in our fleet, we serve **{key_data['Customers Served']:,} families**
and generate **€{key_data['Circular Profit']:,.0f}** in profit.

A linear model would need to **manufacture {key_data['Linear Products Needed']:,} products** to serve the same customers,
costing **€{key_data['Cost Saved']:,.0f} more** and generating **€{key_data['Profit Advantage']:,.0f} less profit**.

Environmental impact: **{key_data['CO2 Saved (kg)']:,.0f} kg CO2 saved** by manufacturing fewer products.
""")

# Summary table
with st.expander("Full Scale Comparison Table"):
    display_df = scale_df[["Fleet Label", "Customers Served", "Circular Profit", "Linear Profit",
                           "Profit Advantage", "Products Saved", "CO2 Saved (kg)"]].copy()
    display_df.columns = ["Fleet", "Customers", "Circular Profit", "Linear Profit",
                          "Advantage", "Products Saved", "CO2 Saved"]
    st.dataframe(
        display_df.style.format({
            "Customers": "{:,}",
            "Circular Profit": "€{:,.0f}",
            "Linear Profit": "€{:,.0f}",
            "Advantage": "€{:,.0f}",
            "Products Saved": "{:,}",
            "CO2 Saved": "{:,.0f} kg",
        }),
        use_container_width=True,
        hide_index=True,
    )

# ============================================================
# SECTION 8: PRICING SENSITIVITY
# ============================================================
st.markdown("---")
st.header("Pricing Analysis: Finding the Sweet Spot")

st.markdown("How does monthly lease price affect profitability and customer value?")

# Calculate metrics at different price points
price_range = list(range(15, 51, 5))  # €15 to €50
pricing_data = []

for test_price in price_range:
    test_revenue = test_price * lease_term
    test_total_revenue = test_revenue * max_cycles  # Over full product lifecycle

    # Per-product profit (circular model)
    circ_cost = new_unit_cost + (max_cycles - 1) * refurb_unit_cost
    circ_profit = test_total_revenue - circ_cost
    profit_margin = (circ_profit / test_total_revenue * 100) if test_total_revenue > 0 else 0

    # Customer perspective: lease vs buy
    customer_total_cost = test_revenue  # What customer pays for one lease term
    vs_retail = retail_price - customer_total_cost if retail_price > 0 else 0

    pricing_data.append({
        "Monthly Price": test_price,
        "Revenue per Cycle": test_revenue,
        "Total Revenue (all cycles)": test_total_revenue,
        "Profit per Product": circ_profit,
        "Profit Margin %": profit_margin,
        "Customer Saves vs Buy": vs_retail,
    })

pricing_df = pd.DataFrame(pricing_data)

price_col1, price_col2 = st.columns(2)

with price_col1:
    st.subheader("Profit vs Monthly Price")

    fig_price_profit = go.Figure()

    # Profit line
    fig_price_profit.add_trace(go.Scatter(
        x=pricing_df["Monthly Price"],
        y=pricing_df["Profit per Product"],
        mode="lines+markers",
        name="Profit per Product",
        line=dict(color="#2ecc71", width=3),
        marker=dict(size=10),
        hovertemplate="€%{x}/mo → €%{y:,.0f} profit<extra></extra>"
    ))

    # Mark current price
    current_profit = new_unit_cost + (max_cycles - 1) * refurb_unit_cost
    current_profit = (lease_price * lease_term * max_cycles) - current_profit

    fig_price_profit.add_trace(go.Scatter(
        x=[lease_price],
        y=[current_profit],
        mode="markers",
        name=f"Current (€{lease_price}/mo)",
        marker=dict(size=16, color="#e74c3c", symbol="star"),
    ))

    # Break-even line
    break_even_price = circ_cost / (lease_term * max_cycles)
    fig_price_profit.add_hline(
        y=0, line_dash="dash", line_color="gray",
        annotation_text="Break-even"
    )

    fig_price_profit.update_layout(
        xaxis_title="Monthly Lease Price (EUR)",
        yaxis_title="Profit per Product Lifecycle (EUR)",
        hovermode="x unified",
    )

    st.plotly_chart(fig_price_profit, width="stretch")

    st.markdown(f"**Break-even price:** €{break_even_price:.0f}/month (over {max_cycles} cycles)")

with price_col2:
    st.subheader("Customer Value vs Retail")

    fig_customer = go.Figure()

    # What customer pays (bar)
    fig_customer.add_trace(go.Bar(
        x=pricing_df["Monthly Price"],
        y=pricing_df["Revenue per Cycle"],
        name="Lease Cost (1 term)",
        marker_color="#3498db",
        hovertemplate="€%{x}/mo × {lease_term}mo = €%{y}<extra></extra>"
    ))

    # Retail price reference line
    if retail_price > 0:
        fig_customer.add_hline(
            y=retail_price, line_dash="dash", line_color="#e74c3c", line_width=2,
            annotation_text=f"Retail: €{retail_price}",
            annotation_position="right"
        )

    # Mark current price
    fig_customer.add_trace(go.Scatter(
        x=[lease_price],
        y=[lease_price * lease_term],
        mode="markers",
        name=f"Current (€{lease_price}/mo)",
        marker=dict(size=14, color="#e74c3c", symbol="star"),
    ))

    fig_customer.update_layout(
        xaxis_title="Monthly Lease Price (EUR)",
        yaxis_title="Total Customer Cost (EUR)",
        hovermode="x unified",
    )

    st.plotly_chart(fig_customer, width="stretch")

    if retail_price > 0:
        current_total = lease_price * lease_term
        if current_total < retail_price:
            st.success(f"At €{lease_price}/mo, customers **save €{retail_price - current_total}** vs buying ({(retail_price - current_total)/retail_price*100:.0f}% less)")
        else:
            st.warning(f"At €{lease_price}/mo, customers pay **€{current_total - retail_price} more** than retail (premium for flexibility)")

# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown(
    f"**Product:** {config['product']['name']} | "
    f"**Design Life:** {config['design']['lifetime_years']} years | "
    f"**Lease Term:** {lease_term} months | "
    f"**Max Cycles:** {config['design']['max_cycles']}"
)
