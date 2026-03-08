# Census Visual Features — Dataset & Analysis

## Dataset Summary

- **Total images**: 754
- **Year range**: 1971–1991
- **Year breakdown**: 1971: 328, 1981: 354, 1991: 15
- **Top categories** (by count):
  - Bar Chart: 210
  - Pie Chart: 134
  - Line Chart: 59
  - Pyramid Chart: 58
  - Choropleth Map: 57
  - Line Map: 43
  - Illustration: 41
  - Symbol Map: 30
  - Pictogram: 22
  - Stacked Bar Chart: 13

## Normalization Rationale

Raw brightness values are confounded by scan quality (faded vs. crisp, colour vs. B&W).
A faded scan and a white-background illustration are indistinguishable to `mean_brightness`.

This pipeline instead computes **background-relative** metrics:

1. Estimate background brightness by sampling border pixels at the 85th percentile.
2. Express ink as a fraction of that background (0 = no ink, 1 = fully covered).
3. All remaining metrics are inherently scale-invariant (entropy, gradient orientation).

## Feature Metrics

| Feature | Description | Range |
|---|---|---|
| `bg_brightness` | Estimated paper/background brightness (metadata only) | 0–255 |
| `ink_density` | Mean fraction of ink relative to background | 0–1 |
| `contrast_range` | Dynamic range from background to darkest pixel | 0–1 |
| `edge_density` | Fraction of edge pixels via Canny | 0–1 |
| `visual_entropy` | Shannon entropy of pixel histogram | 0–log(256) |
| `orient_entropy` | Shannon entropy of gradient orientations | 0–log(36) |
| `aspect_ratio` | Width / height | >0 |

Metadata columns (not used as analysis features): `bg_brightness`, `width`, `height`.

## Output Plots

| File | Description |
|---|---|
| `plot1_gallery.png` | Random sample thumbnails grouped by category |
| `plot2_style_space.png` | Thumbnail scatter: orient_entropy × ink_density, coloured by category |
| `plot3_by_state.png` | Same axes, thumbnails coloured by state (top 8 states by image count) |
| `plot4_category_grid.png` | 3×3 grid: each panel shows one category against full-corpus background |
