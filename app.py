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
    options=["Strategy", "Design", "Operations", "Product", "Growth"],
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

# Render sidebar based on selected view
if selected_view == "Strategy":
    st.sidebar.header("💼 Strategy Controls")
    st.session_state.lease_price = st.sidebar.slider(
        "Monthly Lease Price", 10, 60, st.session_state.lease_price, format="€%d"
    )
    st.session_state.mfg_cost = st.sidebar.slider(
        "Manufacturing Cost", 50, 250, st.session_state.mfg_cost, step=10, format="€%d"
    )
    st.session_state.max_cycles_override = st.sidebar.slider(
        "Max Reuse Cycles", 1, 5, st.session_state.max_cycles_override
    )

elif selected_view == "Design":
    st.sidebar.header("🎨 Design Controls")
    st.session_state.mfg_cost = st.sidebar.slider(
        "Manufacturing Cost", 50, 250, st.session_state.mfg_cost, step=10, format="€%d"
    )
    # Recycled content sliders will be in main content area

elif selected_view == "Operations":
    st.sidebar.header("🔧 Operations Controls")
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

elif selected_view == "Product":
    st.sidebar.header("📊 Product Controls")
    st.session_state.lease_price = st.sidebar.slider(
        "Monthly Lease Price", 10, 60, st.session_state.lease_price, format="€%d"
    )
    st.session_state.mfg_cost = st.sidebar.slider(
        "Manufacturing Cost", 50, 250, st.session_state.mfg_cost, step=10, format="€%d"
    )
    st.session_state.avg_refurb_cost = st.sidebar.slider(
        "Avg. Refurbishment Cost", 10, 80, st.session_state.avg_refurb_cost, format="€%d"
    )
    st.session_state.logistics = st.sidebar.slider(
        "Logistics (per cycle)", 5, 40, st.session_state.logistics, format="€%d"
    )

elif selected_view == "Growth":
    st.sidebar.header("📈 Growth Controls")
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
# VIEW: STRATEGY (C-Level)
# ============================================================
if selected_view == "Strategy":
    st.header("Strategy: Business Model at Scale")
    st.markdown("*For executives, investors, and board members*")

    # Hero metrics
    fleet_5k = 5000
    customers_5k = fleet_5k * max_cycles
    circ_cost_5k = fleet_5k * new_unit_cost + fleet_5k * (max_cycles - 1) * refurb_unit_cost
    circ_profit_5k = customers_5k * revenue_per_customer - circ_cost_5k
    lin_cost_5k = customers_5k * new_unit_cost
    lin_profit_5k = customers_5k * revenue_per_customer - lin_cost_5k
    products_saved_5k = customers_5k - fleet_5k
    co2_per_unit = config["environmental"]["co2_manufacturing_kg"]
    co2_saved_5k = products_saved_5k * co2_per_unit

    hero_cols = st.columns(4)
    with hero_cols[0]:
        st.metric("Profit Advantage", f"€{circ_profit_5k - lin_profit_5k:,.0f}", delta="vs linear model")
    with hero_cols[1]:
        st.metric("Products Saved", f"{products_saved_5k:,}", delta=f"at {fleet_5k:,} fleet")
    with hero_cols[2]:
        st.metric("CO2 Avoided", f"{co2_saved_5k:,.0f} kg", delta="fewer manufactured")
    with hero_cols[3]:
        st.metric("Customers Served", f"{customers_5k:,}", delta=f"{max_cycles} cycles")

    st.markdown("---")

    # Fleet Scale Economics
    st.subheader("Fleet Scale Economics: Volume Advantage")

    fleet_sizes = [500, 1000, 2000, 5000]
    scale_data = []
    for fleet in fleet_sizes:
        customers_served = fleet * max_cycles
        circular_total_cost = fleet * new_unit_cost + fleet * (max_cycles - 1) * refurb_unit_cost
        circular_revenue = customers_served * revenue_per_customer
        circular_profit = circular_revenue - circular_total_cost
        linear_cost = customers_served * new_unit_cost
        linear_revenue = customers_served * revenue_per_customer
        linear_profit = linear_revenue - linear_cost
        products_saved = customers_served - fleet
        co2_saved = products_saved * co2_per_unit

        scale_data.append({
            "Fleet Size": fleet,
            "Fleet Label": f"{fleet:,}",
            "Customers Served": customers_served,
            "Circular Profit": circular_profit,
            "Linear Profit": linear_profit,
            "Profit Advantage": circular_profit - linear_profit,
            "Products Saved": products_saved,
            "CO2 Saved (kg)": co2_saved,
            "Linear Products Needed": customers_served,
        })

    scale_df = pd.DataFrame(scale_data)

    scale_col1, scale_col2 = st.columns(2)

    with scale_col1:
        fig_scale = go.Figure()
        fig_scale.add_trace(go.Bar(
            x=scale_df["Fleet Label"], y=scale_df["Circular Profit"],
            name=f"Circular ({max_cycles} cycles)", marker_color="#2ecc71",
            text=[f"€{v:,.0f}" for v in scale_df["Circular Profit"]], textposition="outside",
        ))
        fig_scale.add_trace(go.Bar(
            x=scale_df["Fleet Label"], y=scale_df["Linear Profit"],
            name="Linear (sell once)", marker_color="#e74c3c",
            text=[f"€{v:,.0f}" for v in scale_df["Linear Profit"]], textposition="outside",
        ))
        fig_scale.update_layout(
            title="Profit at Scale: Circular vs Linear",
            xaxis_title="Fleet Size", yaxis_title="Total Profit (EUR)",
            barmode="group", legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_scale, use_container_width=True)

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
            title="Products Needed to Serve Same Customers",
            xaxis_title="Fleet Size Target", yaxis_title="Products to Manufacture",
            barmode="group", legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_products, use_container_width=True)

    # Business case summary
    key_data = scale_df[scale_df["Fleet Size"] == 5000].iloc[0]
    st.success(f"""
    **The Business Case:** With **{5000:,} products** in our fleet, we serve **{key_data['Customers Served']:,} families**
    and generate **€{key_data['Circular Profit']:,.0f}** in profit.

    A linear model would need **{key_data['Linear Products Needed']:,} products** to serve the same customers,
    generating **€{key_data['Profit Advantage']:,.0f} less profit**.

    Environmental impact: **{key_data['CO2 Saved (kg)']:,.0f} kg CO2 saved**.
    """)

    st.markdown("---")

    # Cycle Sensitivity
    st.subheader("Sensitivity: Impact of Reuse Cycles")

    sensitivity_data = []
    for test_cycles in range(1, 6):
        circ_cost = new_unit_cost + (test_cycles - 1) * refurb_unit_cost
        circ_revenue = test_cycles * revenue_per_customer
        circ_profit = circ_revenue - circ_cost
        lin_cost = test_cycles * new_unit_cost
        lin_profit = test_cycles * revenue_per_customer - lin_cost

        sensitivity_data.append({
            "Cycles": test_cycles,
            "Profit Advantage": circ_profit - lin_profit,
            "Cost Saved": lin_cost - circ_cost,
        })

    sens_df = pd.DataFrame(sensitivity_data)

    sens_col1, sens_col2 = st.columns(2)

    with sens_col1:
        fig_sens = go.Figure()
        fig_sens.add_trace(go.Bar(
            x=sens_df["Cycles"], y=sens_df["Profit Advantage"],
            marker_color=["#e74c3c" if x <= 0 else "#2ecc71" for x in sens_df["Profit Advantage"]],
            text=[f"€{v:,.0f}" for v in sens_df["Profit Advantage"]], textposition="outside",
        ))
        fig_sens.update_layout(
            title="Profit Advantage by # of Cycles",
            xaxis_title="Number of Use Cycles", yaxis_title="Profit Advantage (EUR)",
        )
        fig_sens.add_vline(x=max_cycles, line_dash="dash", line_color="blue",
                          annotation_text=f"Current: {max_cycles}")
        st.plotly_chart(fig_sens, use_container_width=True)

    with sens_col2:
        fig_cost = go.Figure()
        fig_cost.add_trace(go.Bar(
            x=sens_df["Cycles"], y=sens_df["Cost Saved"],
            marker_color="#3498db",
            text=[f"€{v:,.0f}" for v in sens_df["Cost Saved"]], textposition="outside",
        ))
        fig_cost.update_layout(
            title="Cost Savings from Reuse",
            xaxis_title="Number of Use Cycles", yaxis_title="Cost Saved vs Linear (EUR)",
        )
        st.plotly_chart(fig_cost, use_container_width=True)

    # Summary table
    with st.expander("Full Scale Comparison Table"):
        display_df = scale_df[["Fleet Label", "Customers Served", "Circular Profit", "Linear Profit",
                               "Profit Advantage", "Products Saved", "CO2 Saved (kg)"]].copy()
        display_df.columns = ["Fleet", "Customers", "Circular Profit", "Linear Profit",
                              "Advantage", "Products Saved", "CO2 Saved"]
        st.dataframe(display_df.style.format({
            "Customers": "{:,}", "Circular Profit": "€{:,.0f}", "Linear Profit": "€{:,.0f}",
            "Advantage": "€{:,.0f}", "Products Saved": "{:,}", "CO2 Saved": "{:,.0f} kg",
        }), use_container_width=True, hide_index=True)

# ============================================================
# VIEW: DESIGN
# ============================================================
elif selected_view == "Design":
    st.header("Design: Material & Manufacturing Impact")
    st.markdown("*For product designers and sustainability officers*")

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
            st.subheader("Cost Waterfall")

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

            recyclable_weight = sum(m["Weight (kg)"] for m in material_data if m["Recyclable"] == "Yes")
            recyclable_pct = recyclable_weight / total_weight * 100 if total_weight > 0 else 0
            cost_savings = total_material_cost_virgin - total_material_cost

            st.markdown(f"""
            **Summary:** Total Weight: **{total_weight:.1f} kg** | Material Cost: **€{total_material_cost:.2f}** | Recyclable: **{recyclable_pct:.0f}%**
            """)

            if cost_savings > 0:
                st.success(f"Recycled content saves **€{cost_savings:.2f}** vs 100% virgin ({cost_savings/total_material_cost_virgin*100:.1f}% reduction)")

        st.markdown("---")

        # Material Composition Over Time
        st.subheader("Material Composition Over Time")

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
        st.info(f"After {max_cycles} cycles: **{final_original:.0f}%** original parts, **{final_new:.0f}%** replacement parts")

    else:
        st.info("Detailed cost breakdown not available. Add `materials`, `labor`, and `overhead` sections to config.")

# ============================================================
# VIEW: OPERATIONS
# ============================================================
elif selected_view == "Operations":
    st.header("Operations: Logistics & Refurbishment Planning")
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
    fig_products.update_layout(barmode="group", yaxis_title="Number of Products (per 100)", legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig_products, use_container_width=True)

    final_in_service = lifecycle_df.iloc[-1]["Products in Service"]
    final_lost = lifecycle_df.iloc[-1]["Products Lost"]
    st.info(f"Per 100 products: After {max_cycles} cycles, **{final_in_service:.0f}** still serviceable, **{final_lost:.0f}** lost")

# ============================================================
# VIEW: PRODUCT
# ============================================================
elif selected_view == "Product":
    st.header("Product: Lifecycle Economics & Pricing")
    st.markdown("*For product managers and pricing analysts*")

    # Key Metrics
    st.subheader("Key Metrics")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("EoLRR", f"{eolrr:.1%}", delta=f"{(eolrr - config['cti_parameters']['target_eolrr']):.1%}",
                  help="End-of-Life Recovery Rate = Return Rate × (Grade A + B)")
    with col2:
        st.metric("New Unit Cost", f"€{new_unit_cost:.0f}", help="Manufacturing + Logistics")
    with col3:
        st.metric("Refurb Unit Cost", f"€{refurb_unit_cost:.0f}", delta=f"-€{new_unit_cost - refurb_unit_cost:.0f} vs new")
    with col4:
        st.metric("Revenue per Customer", f"€{revenue_per_customer:.0f}", help=f"€{lease_price}/month × {lease_term} months")

    st.markdown("---")

    # Per-Product Economics
    st.subheader("Per-Product Economics: Single Unit Over Multiple Cycles")

    product_data = []
    circular_cum_cost = 0
    circular_cum_revenue = 0
    linear_cum_cost = 0
    linear_cum_revenue = 0

    for cycle in range(1, max_cycles + 1):
        if cycle == 1:
            cycle_cost = new_unit_cost
        else:
            cycle_cost = refurb_unit_cost

        circular_cum_cost += cycle_cost
        circular_cum_revenue += revenue_per_customer
        circular_cum_profit = circular_cum_revenue - circular_cum_cost

        linear_cum_cost += new_unit_cost
        linear_cum_revenue += revenue_per_customer
        linear_cum_profit = linear_cum_revenue - linear_cum_cost

        product_data.append({
            "Cycle": cycle,
            "Cycle Label": f"Cycle {cycle}",
            "Circular: Cumulative Profit": circular_cum_profit,
            "Circular: Cost per Use": circular_cum_cost / cycle,
            "Linear: Cumulative Profit": linear_cum_profit,
            "Linear: Cost per Use": new_unit_cost,
        })

    df_product = pd.DataFrame(product_data)

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        fig_profit = go.Figure()
        fig_profit.add_trace(go.Scatter(
            x=df_product["Cycle"], y=df_product["Circular: Cumulative Profit"],
            name="Circular (1 product reused)", mode="lines+markers",
            line=dict(color="#2ecc71", width=3), marker=dict(size=12),
        ))
        fig_profit.add_trace(go.Scatter(
            x=df_product["Cycle"], y=df_product["Linear: Cumulative Profit"],
            name="Linear (N new products)", mode="lines+markers",
            line=dict(color="#e74c3c", width=3), marker=dict(size=12),
        ))
        fig_profit.update_layout(title="Cumulative Profit per Product", xaxis_title="Use Cycle", yaxis_title="Cumulative Profit (EUR)",
                                 legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01))
        st.plotly_chart(fig_profit, use_container_width=True)

    with chart_col2:
        fig_cost = go.Figure()
        fig_cost.add_trace(go.Bar(
            x=df_product["Cycle Label"], y=df_product["Circular: Cost per Use"],
            name="Circular (amortized)", marker_color="#2ecc71",
            text=[f"€{c:.0f}" for c in df_product["Circular: Cost per Use"]], textposition="outside",
        ))
        fig_cost.add_trace(go.Bar(
            x=df_product["Cycle Label"], y=df_product["Linear: Cost per Use"],
            name="Linear (always new)", marker_color="#e74c3c",
            text=[f"€{c:.0f}" for c in df_product["Linear: Cost per Use"]], textposition="outside",
        ))
        fig_cost.update_layout(title="Cost per Use Cycle (Amortized)", xaxis_title="Use Cycle", yaxis_title="Cost per Use (EUR)",
                               barmode="group", legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01))
        st.plotly_chart(fig_cost, use_container_width=True)

    # Profit summary
    profit_advantage = df_product.iloc[-1]["Circular: Cumulative Profit"] - df_product.iloc[-1]["Linear: Cumulative Profit"]
    cost_savings = (max_cycles * new_unit_cost) - circular_cum_cost

    if profit_advantage > 0:
        st.success(f"**Circular advantage:** Save **€{cost_savings:.0f}** in costs, earn **€{profit_advantage:.0f}** more profit per product lifecycle")

    st.markdown("---")

    # Pricing Analysis
    st.subheader("Pricing Analysis: Finding the Sweet Spot")

    price_range = list(range(15, 51, 5))
    pricing_data = []

    for test_price in price_range:
        test_revenue = test_price * lease_term
        test_total_revenue = test_revenue * max_cycles
        circ_cost = new_unit_cost + (max_cycles - 1) * refurb_unit_cost
        circ_profit = test_total_revenue - circ_cost

        pricing_data.append({
            "Monthly Price": test_price,
            "Revenue per Cycle": test_revenue,
            "Profit per Product": circ_profit,
        })

    pricing_df = pd.DataFrame(pricing_data)

    fig_price_profit = go.Figure()
    fig_price_profit.add_trace(go.Scatter(
        x=pricing_df["Monthly Price"], y=pricing_df["Profit per Product"],
        mode="lines+markers", name="Profit per Product",
        line=dict(color="#2ecc71", width=3), marker=dict(size=10),
    ))

    circ_cost_current = new_unit_cost + (max_cycles - 1) * refurb_unit_cost
    current_profit = (lease_price * lease_term * max_cycles) - circ_cost_current
    fig_price_profit.add_trace(go.Scatter(
        x=[lease_price], y=[current_profit], mode="markers",
        name=f"Current (€{lease_price}/mo)", marker=dict(size=16, color="#e74c3c", symbol="star"),
    ))
    fig_price_profit.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="Break-even")
    fig_price_profit.update_layout(title="Profit vs Monthly Price", xaxis_title="Monthly Lease Price (EUR)",
                                   yaxis_title="Profit per Product Lifecycle (EUR)")
    st.plotly_chart(fig_price_profit, use_container_width=True)

    break_even_price = circ_cost_current / (lease_term * max_cycles)
    st.info(f"**Break-even price:** €{break_even_price:.0f}/month (over {max_cycles} cycles)")

# ============================================================
# VIEW: GROWTH
# ============================================================
elif selected_view == "Growth":
    st.header("Growth: Customer Value & Marketing Story")
    st.markdown("*For marketing, sales, and customer success*")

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
    co2_saved_per_customer = co2_per_unit * (1 - 1/max_cycles)  # Approximate savings per customer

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

    # Customer Value vs Retail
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

    # Marketing messages
    st.markdown("---")
    st.subheader("Key Marketing Messages")

    st.markdown(f"""
    | Message | Proof Point |
    |---------|-------------|
    | **Save money** | €{retail_price - total_lease_cost if retail_price > total_lease_cost else 0} less than buying |
    | **Sustainable choice** | {co2_per_unit * (max_cycles-1):.0f} kg CO2 saved per product |
    | **Quality guaranteed** | {grade_a_pct:.0%} of products return in Grade A condition |
    | **Hassle-free** | Free delivery, easy returns, no storage needed |
    | **Circular economy** | One product serves {max_cycles} families |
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
