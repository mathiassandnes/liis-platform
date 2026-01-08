# Add Product

Create a new product configuration for the simulator.

## Usage

```
/add-product <product-name>
```

Example: `/add-product stokke-stroller`

## Instructions

1. **Research the product online:**
   - Find retail price (EUR)
   - Find product image URL (from manufacturer or retailer)
   - Identify key features and specifications
   - Note safety standards if applicable

2. **Create the config file:**
   ```bash
   cp products/besafe/config.yaml products/{product-name}/config.yaml
   ```

3. **Update all values** - do NOT leave template values:

   **Product section:**
   - `name`: Full product name
   - `retail_price`: Actual EUR price from research
   - `image_url`: Direct link to product image
   - `features`: 4-6 key selling points

   **Design section:**
   - `lifetime_years`: How long product physically lasts
   - `use_cycle_years`: Typical use duration per family
   - `max_cycles`: Target number of reuse cycles

   **Costs section:**
   - `manufacturing_unit_cost`: Estimate based on retail price (~15-20% of retail)
   - `refurbishment`: Grade A (simple clean), Grade B (parts replacement)
   - `logistics`: Delivery + return costs

   **Materials section (optional but recommended):**
   - List main components with weights and costs
   - Include recyclability info

4. **Validate the config:**
   - Run `streamlit run app.py`
   - Select new product from dropdown
   - Verify all charts display correctly
   - Check that numbers make sense

## Required Fields

| Field | Example | Notes |
|-------|---------|-------|
| `product.name` | "Stokke Xplory" | Display name |
| `product.retail_price` | 1299 | EUR, from research |
| `product.image_url` | "https://..." | Must be accessible |
| `design.lifetime_years` | 8 | Physical durability |
| `design.use_cycle_years` | 2 | Per-family use |
| `design.max_cycles` | 4 | Reuse target |
| `costs.manufacturing_unit_cost` | 200 | Production cost |
| `pricing.lease_monthly` | 45 | Suggested price |
| `pricing.lease_term_months` | 24 | Contract length |

## Config Template

Copy from `products/besafe/config.yaml` which has all sections populated.

## After Creating

Test by running the dashboard and selecting the new product. All charts should update with the new product's data.
