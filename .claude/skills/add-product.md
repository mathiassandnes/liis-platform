# Add Product

Create a new product configuration for the simulator.

## Usage

```
/add-product <product-name>
```

Example: `/add-product stokke`

## Instructions

1. Ask the user for key product details:
   - Product name and category
   - Design lifetime and use cycle duration
   - Manufacturing cost
   - Expected return rate
   - Grade distribution estimates

2. Create `products/{product-name}/config.yaml` using the schema from existing products

3. Use `products/besafe/config.yaml` as template

4. Validate the YAML syntax

5. Suggest running `/analyze-product {name}` to verify

## Required Information

| Field | Description | Example |
|-------|-------------|---------|
| name | Product display name | "Stokke Stroller" |
| category | Product type | "stroller" |
| lifetime_years | Design physical life | 8 |
| use_cycle_years | Typical use per family | 2 |
| manufacturing_cost | EUR per new unit | 120 |
| return_rate | Expected return % | 0.75 |
| grade_a_pct | % reusable as-is | 0.60 |
| grade_b_pct | % needing refurb | 0.25 |
| refurb_cost_a | EUR for Grade A | 15 |
| refurb_cost_b | EUR for Grade B | 50 |
| lease_monthly | EUR per month | 30 |

## Template

Copy from `products/besafe/config.yaml` and modify values.
