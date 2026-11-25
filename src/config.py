# src/config.py
from pathlib import Path

## Caminhos 
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "output"
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

CSV_PATH = DATA_DIR / "merge_bd_tombo_261124.csv"
OUT_FILE = "mapa_lmusp_261124.html"

## Colunas-chave (nomes exatos do CSV)
COL_ID        = "CatalogNumber"
COL_FAMILY    = "Family"
COL_GENUS     = "Genus"
COL_SPECIES   = "SpecificEpithet"
COL_LAT       = "DecimalLatitude"
COL_LON       = "DecimalLongitude"
COL_ORDER     = "Order"

# Colunas usadas no hover (ordem importa)
HOVER_COLS = [
    "CatalogNumber",
    "Order",
    "Family",
    "Genus",
    "microCTScanned",
    "ngsDataType",
    "PCRGene",
    "Karyotyped",
]

# Legenda das colunas
HOVER_LABELS = {
    "CatalogNumber": "Voucher",
    "Order": "Order",
    "Family": "Family",
    "Genus": "Genus",
    "microCTScanned": "CT Scanned",
    "ngsDataType": "NGS",
    "PCRGene": "Gene (Sanger)",
    "Karyotyped": "Karyotyped",
}

# Colunas multivaloradas (separadas por ';')
MULTIVALUE_COLS = ["ngsDataType", "PCRGene", "Preparations", "ngsExtractedData"]

##  Filtros interativos que queremos no mapa 
FILTER_COLS = [
    "Family",
    "Genus",
    "ngsDataType",
    "Karyotyped",
    "microCTScanned",
    "SangerData",
]

## Estilo do mapa
PALETTE = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
    "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf",
    "#aec7e8", "#ffbb78", "#98df8a", "#ff9896", "#c5b0d5",
]

MAP_STYLE  = "carto-positron" #"carto-positron" ou "carto-darkmatter" ou "white-bg" ou "open-street-map" 

NA_TOKENS = {"", "na", "nan", "none", "null", "-", "n/a", "nd", "unknown", "não", "no data"}

## Texto/legenda no mapa
FOOTER_TEXT = ["Interactive map showing LMUSP specimens organized by different types of information. Use the button in the top-left corner", \
              "to select the type of information used to color and filter the specimens. The legend on the right indicates the colors by which the specimens", \
              "are represented. Note that the specimens are displayed with transparency; therefore, individuals sharing the same coordinates overlap, ", \
              "resulting in corresponding changes in intensity and color. However, these can be viewed in detail by zooming in. In the legend, ", \
              "click a category name once to exclude it from the plot, or click it twice to display only that category."]
