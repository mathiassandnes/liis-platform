# Add Slider

Add a new configuration slider to the sidebar.

## Usage

```
/add-slider <parameter-name>
```

Example: `/add-slider lease-term-months`

## Instructions

1. Read the "SIDEBAR CONTROLS" section in `app.py` (~line 115)

2. Identify which category the slider belongs to:
   - 💰 **Pricing** - Revenue-related parameters
   - ♻️ **Circularity** - Return rates, product condition
   - 💵 **Costs** - Manufacturing, refurb, logistics

3. Add the slider in the appropriate category:
   ```python
   my_param = st.sidebar.slider(
       "Parameter Name",
       min_value=X,
       max_value=Y,
       value=config["section"]["param"],  # Default from config
       step=Z,
       format="€%d" or "%d%%",  # Currency or percentage
       help="What this parameter controls",
   )
   ```

4. For percentage sliders, use integers (50-100) and divide by 100:
   ```python
   rate_pct = st.sidebar.slider("Rate", 50, 100, 90, format="%d%%")
   rate = rate_pct / 100  # Convert to decimal
   ```

5. Connect the slider to calculations in the "Derived values" section

6. Update any charts that should respond to this parameter

## Slider Formatting

| Type | Format | Example |
|------|--------|---------|
| Currency | `format="€%d"` | €100 |
| Percentage | `format="%d%%"` | 50% |
| Years/Months | `format="%d months"` | 24 months |
| Plain number | (no format) | 10 |

## Example

Adding a "Lease Term" slider:

```python
# In SIDEBAR CONTROLS, under Pricing:
lease_term_months = st.sidebar.slider(
    "Lease Term",
    min_value=6,
    max_value=48,
    value=config["pricing"]["lease_term_months"],
    step=6,
    format="%d months",
    help="Duration of lease contract",
)

# Then update where lease_term is used:
lease_term = lease_term_months  # Use slider value instead of config
```
