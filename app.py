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


# Page config
st.set_page_config(
    page_title="LiiS Simulator",
    page_icon="♻️",
    layout="wide",
)

# Custom CSS for professional styling
st.markdown("""
<style>
    /* Header styling */
    .main-header {
        background: linear-gradient(90deg, #1a5f2a 0%, #2ecc71 100%);
        padding: 1.5rem 2rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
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
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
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
# PRODUCT HEADER
# ============================================================
product_info = config["product"]
retail_price = product_info.get("retail_price", 0)
lease_monthly = config["pricing"]["lease_monthly"]
lease_term = config["pricing"]["lease_term_months"]
total_lease_cost = lease_monthly * lease_term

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
            st.metric("LiiS Lease", f"€{lease_monthly}/mo",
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

st.sidebar.markdown("---")
st.sidebar.header("Adjust Parameters")

# Sliders for key parameters
return_rate = st.sidebar.slider(
    "Return Rate",
    min_value=0.50,
    max_value=1.00,
    value=config["return_assumptions"]["return_rate"],
    step=0.05,
    help="Percentage of distributed products that are returned",
)

grade_a_pct = st.sidebar.slider(
    "Grade A (Reusable) %",
    min_value=0.30,
    max_value=0.90,
    value=config["return_assumptions"]["grade_distribution"]["a"],
    step=0.05,
    help="Products needing only wash + inspect",
)

grade_b_pct = st.sidebar.slider(
    "Grade B (Refurbish) %",
    min_value=0.05,
    max_value=0.50,
    value=config["return_assumptions"]["grade_distribution"]["b"],
    step=0.05,
    help="Products needing parts replacement",
)

grade_c_pct = 1.0 - grade_a_pct - grade_b_pct
if grade_c_pct < 0:
    st.sidebar.error("Grade A + B cannot exceed 100%")
    grade_c_pct = 0.0
    grade_a_pct = 0.5
    grade_b_pct = 0.5

lease_price = st.sidebar.slider(
    "Monthly Lease Price (EUR)",
    min_value=10,
    max_value=50,
    value=config["pricing"]["lease_monthly"],
    step=1,
)

customers_per_month = st.sidebar.slider(
    "New Customers per Month",
    min_value=5,
    max_value=50,
    value=10,
    step=1,
    help="Monthly customer acquisition rate",
)

# Derived values
mfg_cost = config["costs"]["manufacturing_unit_cost"]
refurb_a = config["costs"]["refurbishment"]["grade_a"]
refurb_b = config["costs"]["refurbishment"]["grade_b"]
logistics = config["costs"]["logistics"]["delivery"] + config["costs"]["logistics"]["return"]

# Calculate EoLRR and average refurb cost
eolrr = return_rate * (grade_a_pct + grade_b_pct)
if grade_a_pct + grade_b_pct > 0:
    avg_refurb_cost = (refurb_a * grade_a_pct + refurb_b * grade_b_pct) / (grade_a_pct + grade_b_pct)
else:
    avg_refurb_cost = refurb_a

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
                        key=f"recycled_{component_key}",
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
            width="stretch",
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
# SECTION 3: PROFIT OVER TIME (Main Chart)
# ============================================================
st.markdown("---")
st.header("Cumulative Profit: Linear vs Circular Model")

def simulate_models(eolrr_val, avg_refurb, customers_pm, months=72):
    """
    Simulate profit over time for Linear vs Circular models.

    Linear: Every customer gets a NEW unit (always pay full manufacturing cost)
    Circular: After first cycle, use REFURBISHED units where available (lower cost)
    """
    results = []

    linear_cum_profit = 0
    circular_cum_profit = 0

    # For circular: track when units become available for refurb
    units_deployed_history = {}
    refurb_inventory = 0.0

    for month in range(1, months + 1):
        new_customers = customers_pm

        # === LINEAR MODEL ===
        # Every customer gets a new unit, always
        linear_cost = new_customers * new_unit_cost
        linear_revenue = new_customers * revenue_per_customer
        linear_profit = linear_revenue - linear_cost
        linear_cum_profit += linear_profit

        # === CIRCULAR MODEL ===
        # Check if units from lease_term months ago are returning
        returning_month = month - lease_term
        if returning_month > 0 and returning_month in units_deployed_history:
            returning_units = units_deployed_history[returning_month]
            recovered = returning_units * eolrr_val
            refurb_inventory += recovered

        # Fulfill demand: use refurbished first, then new
        refurb_used = min(new_customers, refurb_inventory)
        new_needed = new_customers - refurb_used
        refurb_inventory -= refurb_used

        # Track deployment for future returns
        units_deployed_history[month] = new_customers

        # Calculate circular costs
        circular_cost = (new_needed * new_unit_cost) + (refurb_used * refurb_unit_cost)
        circular_revenue = new_customers * revenue_per_customer
        circular_profit = circular_revenue - circular_cost
        circular_cum_profit += circular_profit

        # Calculate blended cost this month
        if new_customers > 0:
            blended_cost = circular_cost / new_customers
        else:
            blended_cost = new_unit_cost

        results.append({
            "Month": month,
            "Linear Model": linear_cum_profit,
            "Circular Model": circular_cum_profit,
            "Refurb Inventory": refurb_inventory,
            "Refurb Used %": (refurb_used / new_customers * 100) if new_customers > 0 else 0,
            "Blended Cost": blended_cost,
        })

    return pd.DataFrame(results)

# Run simulation for current settings
df_current = simulate_models(eolrr, avg_refurb_cost, customers_per_month)

# Run simulation for optimistic (85% EoLRR)
df_optimistic = simulate_models(0.85, refurb_a * 0.8 + refurb_b * 0.2, customers_per_month)

# Run simulation for pessimistic (50% EoLRR)
df_pessimistic = simulate_models(0.50, avg_refurb_cost, customers_per_month)

# Combine for plotting
df_current["Scenario"] = "Current Settings"
df_optimistic["Scenario"] = "Optimistic (85% EoLRR)"
df_pessimistic["Scenario"] = "Pessimistic (50% EoLRR)"

# Create line chart with all scenarios
fig_profit = go.Figure()

# Linear (same for all scenarios)
fig_profit.add_trace(go.Scatter(
    x=df_current["Month"],
    y=df_current["Linear Model"],
    name="Linear Model",
    line=dict(color="#e74c3c", width=3),
))

# Circular scenarios
fig_profit.add_trace(go.Scatter(
    x=df_pessimistic["Month"],
    y=df_pessimistic["Circular Model"],
    name="Circular (50% EoLRR)",
    line=dict(color="#f39c12", width=2, dash="dot"),
))

fig_profit.add_trace(go.Scatter(
    x=df_current["Month"],
    y=df_current["Circular Model"],
    name=f"Circular ({eolrr:.0%} EoLRR)",
    line=dict(color="#3498db", width=3),
))

fig_profit.add_trace(go.Scatter(
    x=df_optimistic["Month"],
    y=df_optimistic["Circular Model"],
    name="Circular (85% EoLRR)",
    line=dict(color="#2ecc71", width=2, dash="dot"),
))

# Add vertical line where returns begin
fig_profit.add_vline(
    x=lease_term,
    line_dash="dash",
    line_color="gray",
    annotation_text=f"Returns begin (Month {lease_term})",
    annotation_position="top",
)

fig_profit.update_layout(
    title="Cumulative Profit Over Time",
    xaxis_title="Month",
    yaxis_title="Cumulative Profit (EUR)",
    hovermode="x unified",
    legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
)

st.plotly_chart(fig_profit, width="stretch")

# Summary metrics
summary_col1, summary_col2, summary_col3 = st.columns(3)
final = df_current.iloc[-1]
final_opt = df_optimistic.iloc[-1]

with summary_col1:
    linear_final = final["Linear Model"]
    st.metric("Linear (6yr)", f"€{linear_final:,.0f}")

with summary_col2:
    circular_final = final["Circular Model"]
    diff = circular_final - linear_final
    st.metric(
        f"Circular @ {eolrr:.0%} (6yr)",
        f"€{circular_final:,.0f}",
        delta=f"+€{diff:,.0f}" if diff > 0 else f"€{diff:,.0f}",
    )

with summary_col3:
    opt_final = final_opt["Circular Model"]
    diff_opt = opt_final - linear_final
    st.metric(
        "Circular @ 85% (6yr)",
        f"€{opt_final:,.0f}",
        delta=f"+€{diff_opt:,.0f}",
    )

# ============================================================
# SECTION 4: COST STRUCTURE OVER TIME
# ============================================================
st.markdown("---")
st.header("Cost Structure Evolution")

cost_col1, cost_col2 = st.columns(2)

with cost_col1:
    st.subheader("Blended Unit Cost Over Time")
    fig_cost = px.line(
        df_current,
        x="Month",
        y="Blended Cost",
        title="How unit cost drops as refurb inventory builds",
    )
    fig_cost.add_hline(y=new_unit_cost, line_dash="dash", line_color="red",
                       annotation_text=f"New unit: €{new_unit_cost:.0f}")
    fig_cost.add_hline(y=refurb_unit_cost, line_dash="dash", line_color="green",
                       annotation_text=f"Refurb unit: €{refurb_unit_cost:.0f}")
    fig_cost.update_layout(yaxis_title="Cost per Unit (EUR)")
    st.plotly_chart(fig_cost, width="stretch")

with cost_col2:
    st.subheader("Refurbished Units Used (%)")
    fig_refurb = px.area(
        df_current,
        x="Month",
        y="Refurb Used %",
        title="Percentage of demand fulfilled by refurbished units",
    )
    fig_refurb.update_layout(yaxis_title="% of Units from Refurb")
    fig_refurb.add_vline(x=lease_term, line_dash="dash", line_color="gray")
    st.plotly_chart(fig_refurb, width="stretch")

# ============================================================
# SECTION 5: UNIT ECONOMICS
# ============================================================
st.markdown("---")
st.header("Unit Economics Comparison")

econ_col1, econ_col2 = st.columns(2)

with econ_col1:
    st.subheader("Per-Customer Economics")

    # At steady state (after refurb kicks in)
    steady_state_idx = min(lease_term + 12, len(df_current) - 1)
    steady_blended = df_current.iloc[steady_state_idx]["Blended Cost"]

    econ_df = pd.DataFrame({
        "Model": ["Linear", "Circular (Current)", "Circular (Steady State)"],
        "Unit Cost": [new_unit_cost, new_unit_cost, steady_blended],
        "Revenue": [revenue_per_customer, revenue_per_customer, revenue_per_customer],
    })
    econ_df["Margin"] = econ_df["Revenue"] - econ_df["Unit Cost"]
    econ_df["Margin %"] = (econ_df["Margin"] / econ_df["Revenue"] * 100).round(1)

    st.dataframe(
        econ_df.style.format({
            "Unit Cost": "€{:.0f}",
            "Revenue": "€{:.0f}",
            "Margin": "€{:.0f}",
            "Margin %": "{:.1f}%",
        }),
        width="stretch",
        hide_index=True,
    )

with econ_col2:
    st.subheader("Grade Distribution & Costs")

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
# SECTION 6: SENSITIVITY ANALYSIS
# ============================================================
st.markdown("---")
st.header("Sensitivity: What Drives Profitability?")

# Calculate profit at 6 years for various EoLRR values
sensitivity_data = []
for test_eolrr in [0.40, 0.50, 0.60, 0.70, 0.80, 0.90]:
    df_test = simulate_models(test_eolrr, avg_refurb_cost, customers_per_month)
    final_profit = df_test.iloc[-1]["Circular Model"]
    linear_profit = df_test.iloc[-1]["Linear Model"]
    advantage = final_profit - linear_profit
    sensitivity_data.append({
        "EoLRR": test_eolrr,
        "Circular Profit (6yr)": final_profit,
        "Advantage vs Linear": advantage,
        "Advantage %": (advantage / linear_profit * 100) if linear_profit > 0 else 0,
    })

sens_df = pd.DataFrame(sensitivity_data)

fig_sens = px.bar(
    sens_df,
    x="EoLRR",
    y="Advantage vs Linear",
    title="Circular Model Advantage by EoLRR",
    text="Advantage vs Linear",
    color="Advantage vs Linear",
    color_continuous_scale=["#e74c3c", "#f1c40f", "#2ecc71"],
)
fig_sens.update_traces(texttemplate='€%{text:,.0f}', textposition='outside')
fig_sens.update_layout(
    xaxis_title="End-of-Life Recovery Rate (EoLRR)",
    yaxis_title="Profit Advantage vs Linear (EUR)",
    xaxis_tickformat=".0%",
)

# Add current position marker
fig_sens.add_vline(x=eolrr, line_dash="dash", line_color="blue",
                   annotation_text=f"Current: {eolrr:.0%}")

st.plotly_chart(fig_sens, width="stretch")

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
