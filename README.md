# LMUSP Interactive figures
A set of Python scripts to generate interactive maps and bar plots (in progress) from a CSV file containing voucher and metadata information. It was used to produce a map published alongside the LMUSP collection paper.

## What it does
- Reads a CSV with specimen records (e.g., CatalogNumber, taxonomy, collection locality, coordinates) and produces an interactive Plotly map with sampling points.
- Points are colored by Family, Order, NGS data, and Sanger-sequenced genes through a dropdown filter.
- Hover tooltips show formatted metadata for each record, with multivalued fields (e.g. NGS data type) parsed and displayed cleanly.
- Overlapping points at identical coordinates are handled with a small deterministic jitter (visible when zooming in), so individual specimens remain distinguishable and hoverable.
- The map is exported as a standalone HTML file, ready to share or embed.

## Input format
The main input is a semicolon- or comma-separated CSV with at least:
- "CatalogNumber" — unique specimen identifier
- "DecimalLatitude", "DecimalLongitude" — coordinates
- "Family", "Order" — taxonomic classification
- "ngsDataType", "PCRGene" — optional multivalued fields (;-separated)

Encoding is auto-detected (UTF-8, UTF-8-BOM, CP1252, Latin-1), and the separator is auto-detected as well, so files exported from Excel in different locales may work without manual conversion.

## Notes
- Tested with plotly v7; some symbol rendering behavior in Scattermap still depends on the bundled plotly.js version.
- The map HTML version works well, and the map is displayed without issues in the Mozilla Firefox browser.
- The "config.py" holds user-editable settings such as the footer text, column names, and palette.
- Map hovers show the topmost point when points overlap exactly — which is mitigated by the jitter, but could not be eliminated for very dense clusters.
