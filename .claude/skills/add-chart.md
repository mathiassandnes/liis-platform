# Add Chart

Add a new visualization to the dashboard.

## Usage

```
/add-chart <description>
```

Example: `/add-chart show CO2 savings comparison`

## Instructions

1. Read `app.py` to understand current structure (sections numbered 1-7)

2. Identify where the new chart should go:
   - Product-level metrics → near Section 1-2
   - Per-product economics → near Section 3-4
   - Lifecycle/material flow → near Section 5
   - Sensitivity analysis → near Section 6-7

3. Create the chart using Plotly:
   ```python
   fig = go.Figure()
   fig.add_trace(go.Bar/Scatter/Pie(...))
   fig.update_layout(...)
   st.plotly_chart(fig, width="stretch")
   ```

4. Use dark theme colors:
   - Green (positive): `#2ecc71`
   - Red (negative): `#e74c3c`
   - Blue (neutral): `#3498db`
   - Yellow (warning): `#f1c40f`
   - Purple (accent): `#9b59b6`

5. Use `st.columns()` for side-by-side charts

6. Add explanatory text with `st.markdown()`

## Common Chart Types

| Type | Use For | Example |
|------|---------|---------|
| `go.Bar` | Comparisons, categories | Cost breakdown |
| `go.Scatter` | Trends, time series | Profit over cycles |
| `go.Pie` | Proportions | Grade distribution |
| `go.Waterfall` | Build-up totals | Cost waterfall |

## Template

```python
# ============================================================
# SECTION X: YOUR SECTION NAME
# ============================================================
st.markdown("---")
st.header("Your Header")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Chart 1")
    fig = go.Figure()
    # ... add traces
    st.plotly_chart(fig, width="stretch")

with col2:
    st.subheader("Chart 2")
    # ... second chart
```
