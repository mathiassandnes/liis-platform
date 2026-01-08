# Claude Code Development Guide

## Project Context

This is a circular economy simulator for LiiS.com, a Norwegian children's product rental platform. The simulator evaluates how product configurations affect profitability and environmental impact.

## Key Terminology

| Term | Definition |
|------|------------|
| **CTI** | Circular Transition Indicators - WBCSD framework for measuring circularity |
| **EoLRR** | End-of-Life Recovery Rate - % of distributed products recovered for reuse |
| **PRI** | Primary Resource Input - % of supply requiring virgin materials |
| **Lifetime Extension** | Ratio of actual use to design lifetime |
| **Grade A/B/C** | Product condition grades (A=reusable, B=refurbish, C=scrap) |

## Consortium Partners

- **BeSafe**: Car seat manufacturer (bilseter)
- **Hamax**: Bicycle trailer manufacturer
- **Lundebygruppen**: Refurbishment facility
- **LiiS.com**: Platform operator (us)

## Product Config Structure

All product data lives in `products/{name}/config.yaml`. Key sections:

```yaml
product:      # Name, category, description
design:       # Lifetime, cycles, durability specs
costs:        # Manufacturing, refurbishment by grade, logistics
cti_parameters:  # Target metrics
return_assumptions:  # Return rate, grade distribution
environmental:  # CO2 data
```

## Working With This Repo

### Running the Dashboard

The main entry point is the Streamlit dashboard:

```bash
streamlit run app.py
```

This opens an interactive browser app with:
- Product selector
- Sliders for return rate, grade distribution, lease price
- Live-updating CTI metrics and P&L charts
- Sensitivity analysis visualization

### Reading Product Configs

```python
import yaml
from pathlib import Path

def load_product(name: str) -> dict:
    config_path = Path(f"products/{name}/config.yaml")
    return yaml.safe_load(config_path.read_text())
```

### CTI Calculations

**EoLRR** (most important):
```python
eolrr = return_rate * (grade_a_pct + grade_b_pct)
# Example: 0.80 * (0.70 + 0.20) = 0.72 (72%)
```

**Blended Cost**:
```python
new_units = monthly_demand
refurb_units = distributed_units * eolrr / months_until_return
blended_cost = (new_units * mfg_cost + refurb_units * avg_refurb_cost) / total_units
```

**Lifetime Extension**:
```python
lifetime_extension = cycles_achieved * years_per_cycle / design_lifetime
# Example: 3 * 4 / 12 = 1.0x (full design life extracted)
```

### Interactive Exploration

Use the Streamlit dashboard (`streamlit run app.py`) for:

1. **Sensitivity analysis** - adjust sliders to see how parameters affect metrics
2. **Product comparison** - switch between products in the dropdown
3. **P&L visualization** - charts update live as you change inputs

## Available Skills

| Skill | Usage | Purpose |
|-------|-------|---------|
| `/analyze-product` | `/analyze-product besafe` | CTI analysis for single product |
| `/compare-products` | `/compare-products besafe hamax` | Side-by-side comparison |
| `/add-product` | `/add-product stokke` | Create new product config |

## Code Style

- Python 3.11+
- Type hints required
- Use `pathlib` for file paths
- YAML for configs, Markdown for reports
- Keep calculations transparent (show formulas in reports)

## Common Tasks

### Add a new product
1. Copy `products/besafe/config.yaml` as template
2. Update all values for the new product
3. Run `/analyze-product {name}` to validate

### Update CTI targets
Edit the `cti_parameters` section in the product config. Recalculate reports.

### Generate grant documentation
Use `/generate-report` with `--format grant` (when implemented) for Innovation Norway-aligned output.

## Data Sources

- Manufacturing costs: From BeSafe/Hamax engineering
- Refurbishment costs: From Lundebygruppen operations
- Return rates: From LiiS platform data (Parkdressen pilot: ~78%)
- CO2 data: Industry lifecycle assessments

## Important Assumptions

1. **Return timing**: Products return after one use cycle (4 years for bilseat)
2. **Grade distribution**: Based on Parkdressen pilot data, adjusted for product type
3. **Refurbishment capacity**: Assumes Lundebygruppen can handle volume
4. **Safety certification**: BeSafe products require re-certification (included in Grade B cost)
