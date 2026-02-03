# LiiS Design System

Apply LiiS brand styling to the simulator.

## Usage

```
/liis-design
```

## Brand Colors (to be updated)

```python
# Primary colors
LIIS_PRIMARY = "#2ecc71"      # TODO: Update with actual LiiS green
LIIS_SECONDARY = "#1a1a2e"    # TODO: Update with actual dark
LIIS_ACCENT = "#f1c40f"       # TODO: Update with actual accent
LIIS_BACKGROUND = "#0e0e1a"   # TODO: Update with actual bg
LIIS_TEXT = "#ffffff"         # TODO: Update with actual text
LIIS_MUTED = "#888888"        # TODO: Update with actual muted

# Semantic colors
LIIS_SUCCESS = "#2ecc71"
LIIS_WARNING = "#f1c40f"
LIIS_ERROR = "#e74c3c"
```

## Typography (to be updated)

```python
LIIS_FONT_FAMILY = "system-ui, -apple-system, sans-serif"  # TODO: Update
LIIS_HEADING_WEIGHT = "600"
LIIS_BODY_WEIGHT = "400"
```

## Design Principles

1. **Minimal & Clean** - Lots of whitespace, no clutter
2. **Family-friendly** - Warm, accessible, trustworthy
3. **Sustainability focus** - Green accents, circular imagery
4. **Functional simplicity** - Clear hierarchy, obvious actions

## CSS for Streamlit

```css
/* Apply in st.markdown() with unsafe_allow_html=True */
.liis-card {
    background: linear-gradient(135deg, #1a1a2e 0%, #252540 100%);
    padding: 1.5rem;
    border-radius: 12px;
    border-left: 4px solid #2ecc71;
}

.liis-hero-metric {
    font-size: 2.5rem;
    font-weight: 600;
    color: #2ecc71;
}

.liis-label {
    color: #888;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 1px;
}
```

## Instructions

When applying LiiS design:
1. Remove clutter - only essential information
2. Use the brand colors defined above
3. Keep charts minimal - no unnecessary gridlines
4. Use st.metric() sparingly - prefer custom styled cards
5. Maintain consistent spacing (1rem, 1.5rem, 2rem)

## Update Colors

When brand colors are provided, update the hex values above and regenerate the CSS.
