# Analyze Product

Analyze a product's CTI metrics and P&L projection.

## Usage

```
/analyze-product <product-name>
```

Example: `/analyze-product besafe`

## Instructions

1. Load the product config from `products/{product-name}/config.yaml`

2. Calculate and display:
   - **EoLRR** = Return Rate × (Grade A% + Grade B%)
   - **PRI** = Estimated virgin material % in Year 2
   - **Lifetime Extension** = (Cycles × Use Years) / Design Life
   - **P&L**: Revenue, blended cost, margin, break-even price

3. Compare to targets from config's `cti_parameters`

4. Suggest running `streamlit run app.py` for interactive exploration

## Output Format

```markdown
## CTI Analysis: {Product Name}

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| EoLRR | X% | Y% | ✓/✗ |
| PRI | X% | Y% | ✓/✗ |
| Lifetime Extension | X.Xx | 1.0x | ✓/✗ |

### P&L per Unit
- Revenue: EUR X (€Y/month × Z months)
- Cost: EUR X (blended)
- Margin: EUR X (Y%)

### Recommendation
Run `streamlit run app.py` to explore how changing parameters affects these metrics.
```
