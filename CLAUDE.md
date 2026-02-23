# Claude Code Development Guide

## Project Context

This is a circular economy simulator for LiiS.com, a Norwegian children's product rental platform. The simulator evaluates how product configurations affect profitability and environmental impact using the CTI (Circular Transition Indicators) framework.

**Live Dashboard:** Deploy via Streamlit Cloud from this repo.

## Architecture

```
simulator/
├── app.py                 # Main Streamlit dashboard (single file)
├── products/
│   ├── besafe/
│   │   ├── config.yaml    # BeSafe Beyond car seat (6325 NOK retail)
│   │   └── image.png      # Product image
│   └── hamax/
│       ├── config.yaml    # Hamax Outback trailer (11489 NOK retail)
│       └── image.webp     # Product image
├── branding/              # Brand assets (Futura font, logo)
├── STYLE_GUIDE.md         # LiiS brand colors, fonts, chart theming
├── .streamlit/config.toml # LiiS light theme config
├── requirements.txt       # Python dependencies
└── .claude/skills/        # Claude skills for common tasks
```

## Key Concepts

| Term | Definition |
|------|------------|
| **EoLRR** | End-of-Life Recovery Rate = Return Rate × (Grade A% + Grade B%) |
| **Grade A** | Products needing only wash + inspect |
| **Grade B** | Products needing parts replacement |
| **Grade C** | Products scrapped (materials recycled) |
| **Circular Model** | 1 product reused N cycles (refurb between cycles) |
| **Linear Model** | N products, each used once |

## Dashboard Sections

1. **Product Header** - Image, retail price, lease vs buy comparison
2. **Key Metrics** - EoLRR, unit costs, revenue per customer
3. **Manufacturing Cost Breakdown** - BOM waterfall, recycled content sliders
4. **Per-Product Economics** - Profit over multiple cycles, cost amortization
5. **Cost Breakdown by Cycle** - Manufacturing vs refurb costs per cycle
6. **Product & Material Lifecycle** - Products in service, material flow
7. **Cycle Sensitivity** - Profit advantage by number of cycles
8. **Pricing Analysis** - Profit vs monthly price, customer value

## Sidebar Controls (Simplified)

```
💰 Pricing
├── Monthly Lease Price (€10-60)

♻️ Circularity
├── Return Rate (50-100%)
├── Products Needing Repair (5-50%)

💵 Costs
├── Manufacturing Cost (€50-250)
├── Avg. Refurbishment Cost (€10-80)
├── Logistics per cycle (€5-40)
```

## Product Config Schema

```yaml
product:
  name: "Product Name"
  retail_price: 669           # EUR - actual market price
  image_url: "https://..."    # Product image for dashboard
  features: [...]             # Key selling points

design:
  lifetime_years: 12          # Physical design life
  use_cycle_years: 4          # Typical use per family
  max_cycles: 3               # Target reuse cycles

costs:
  manufacturing_unit_cost: 100
  refurbishment:
    grade_a: 11               # Wash + inspect
    grade_b: 44               # Parts replacement
    grade_c: 6                # Disassembly
  logistics:
    delivery: 8
    return: 7

materials:                    # Bill of Materials (optional)
  bom:
    component_name:
      weight_kg: 5.2
      virgin_cost_per_kg: 3.50
      recycled_cost_per_kg: 2.80
      recycled_content_pct: 0.0
      recyclable: true

return_assumptions:
  return_rate: 0.90
  grade_distribution:
    a: 0.80
    b: 0.15
    c: 0.05
```

## Common Development Tasks

### Add a new product
1. Copy `products/besafe/config.yaml` as template
2. Research actual retail price and product image URL
3. Update all values for the new product
4. Test in dashboard by selecting from dropdown

### Add a new chart/section
1. Find appropriate section in `app.py` (sections numbered 1-7)
2. Add new section with header and charts
3. Use existing patterns: `go.Figure()`, `st.columns()`, `st.metric()`
4. **Follow `STYLE_GUIDE.md`** — use COLORS dict and LIIS_LAYOUT for all charts
5. Key colors: primary=`#124b5f`, secondary=`#785964`, negative=`#a0444a`, warning=`#c87941`

### Modify sliders
1. Sliders defined in "SIDEBAR CONTROLS" section (~line 115)
2. Group by category: Pricing, Circularity, Costs
3. Use `format="€%d"` for currency, `format="%d%%"` for percentages
4. Connect slider value to calculations in "Derived values" section

### Update calculations
Key formulas in app.py:
```python
eolrr = return_rate * (grade_a_pct + grade_b_pct)
new_unit_cost = mfg_cost + logistics
refurb_unit_cost = avg_refurb_cost + logistics
revenue_per_customer = lease_price * lease_term
```

## Deployment

### Hugging Face Spaces (Primary)

**IMPORTANT: Always deploy after each iteration!**

After making any changes, commit and push to HF:
```bash
git add <changed-files>
git commit -m "Description

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"
git push hf main
```

Live at: https://huggingface.co/spaces/Liisdotcom/simulator

Use `/deploy-hf` skill or manually run the commands above.

### Local Development
```bash
pip install -r requirements.txt
streamlit run app.py           # Main dashboard
streamlit run strategy_v2.py   # C-Level strategy view (draft)
```

## Tech Stack

- **Streamlit** - Dashboard framework
- **Plotly** - Interactive charts (custom `liis` template, light theme)
- **Pandas** - Data manipulation
- **PyYAML** - Config file parsing

## Design Principles

1. **Per-product focus** - Show economics for single product over its lifecycle
2. **Circular vs Linear** - Always compare both models
3. **Interactive exploration** - Sliders update all charts in real-time
4. **LiiS brand theme** - Light, airy palette per `STYLE_GUIDE.md` (bg: `#f9fcf3`, teal/mauve accents)
5. **Real data** - Use actual retail prices and product images

## Files to Know

| File | Purpose | When to Edit |
|------|---------|--------------|
| `app.py` | All dashboard code | Adding features, charts, sliders |
| `products/*/config.yaml` | Product data | Adding products, updating costs |
| `STYLE_GUIDE.md` | Brand colors & rules | Adding any UI/charts |
| `.streamlit/config.toml` | Theme settings | Changing colors |
| `requirements.txt` | Dependencies | Adding Python packages |
