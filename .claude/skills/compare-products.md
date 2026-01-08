# Compare Products

Compare CTI metrics and P&L across multiple products.

## Usage

```
/compare-products <product1> <product2> [product3...]
```

Example: `/compare-products besafe hamax`

## Instructions

1. Load configs from `products/{name}/config.yaml` for each product

2. Calculate CTI metrics for each product

3. Display side-by-side comparison table

4. Highlight which product performs best on each metric

## Output Format

```markdown
## Product Comparison

| Metric | BeSafe Bilseat | Hamax Trailer | Best |
|--------|----------------|---------------|------|
| EoLRR | 72% | 68% | BeSafe |
| PRI (Year 2) | 28% | 35% | BeSafe |
| Lifetime Extension | 1.0x | 0.9x | BeSafe |
| Margin % | 85% | 78% | BeSafe |
| Break-even | €6.80/mo | €8.20/mo | BeSafe |

### Key Differences
- BeSafe has higher return rate (80% vs 75%)
- Hamax has higher manufacturing cost (€150 vs €100)
- Hamax logistics cost is higher due to size

### Recommendation
Use `streamlit run app.py` to explore sensitivity for each product.
```
