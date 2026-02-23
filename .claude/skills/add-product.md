# Add Product

Create a new product configuration for the simulator.

## Usage

```
/add-product <product-name>
```

Example: `/add-product stokke-stroller`

## Instructions

1. **Create the product folder:**
   ```
   products/<product-name>/
   ├── config.yaml    # Product configuration
   └── image.png      # Product image (or .webp/.jpg)
   ```

2. **Product image:**
   - Ask the user to add an image to the product folder, OR
   - Download from the manufacturer's website
   - Name it `image.png` (or `image.webp`/`image.jpg`)
   - app.py checks for `.png` first, then `.webp`

3. **Research the product:**
   - Check liis.com first — it may be a LiiS product
   - Find retail price in NOK
   - Identify key features, materials, safety standards
   - Estimate manufacturing costs (~15-20% of retail for third-party, higher for own products)

4. **Create config.yaml** using an existing product as template:
   - Copy from `products/besafe/config.yaml` (most complete example)
   - Update ALL values — do NOT leave template values

5. **Key sections to update:**

   | Section | Key Fields | Notes |
   |---------|-----------|-------|
   | `product` | name, category, retail_price, features | All prices in NOK |
   | `design` | lifetime_years, use_cycle_years, max_cycles | How circular is it? |
   | `costs` | manufacturing, refurb grades A/B/C, logistics | All in NOK |
   | `materials.bom` | Components with weights, costs, recyclability | Optional but recommended |
   | `return_assumptions` | return_rate, grade_distribution | Drives circularity metrics |
   | `pricing` | lease_monthly, lease_term_months, deposit | Subscription pricing in NOK |
   | `environmental` | co2, water per manufacturing/refurb | Impact estimates |

6. **Validate:**
   - Run `streamlit run app.py`
   - Select new product from dropdown
   - Verify image displays in sidebar
   - Check all charts render with sensible data

## Required Fields

| Field | Example | Notes |
|-------|---------|-------|
| `product.name` | "Stokke Xplory" | Display name |
| `product.retail_price` | 12990 | NOK |
| `design.lifetime_years` | 8 | Physical durability |
| `design.use_cycle_years` | 2 | Per-family use |
| `design.max_cycles` | 4 | Reuse target |
| `costs.manufacturing_unit_cost` | 2000 | NOK |
| `costs.currency` | "NOK" | Always NOK |
| `pricing.lease_monthly` | 450 | NOK/month |
| `pricing.lease_term_months` | 24 | Contract length |

## Reference Products

- **BeSafe Beyond** (`products/besafe/`) — car seat, detailed BOM + labor breakdown
- **Hamax Outback** (`products/hamax/`) — bicycle trailer, bulky product example
- **LiiS Parkdress** (`products/parkdress/`) — clothing/textile, LiiS own brand, high return rate

## After Creating

Test by running the dashboard and selecting the new product. All charts should update with the new product's data.
