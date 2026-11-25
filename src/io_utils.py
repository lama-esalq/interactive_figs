# src/io_utils.py
import pandas as pd
from src.config import CSV_PATH, NA_TOKENS, COL_LAT, COL_LON, MULTIVALUE_COLS
import colorsys
import numpy as np

## Check NA
def _is_na_token(x) -> bool:
    if pd.isna(x):
        return True
    return str(x).strip().lower() in NA_TOKENS

## Converte '-0,95' -> -0.95; NA/inválido -> NaN
def _to_float_ptbr(value):
    if pd.isna(value):
        return float("nan")
    s = str(value).strip()
    if not s or s.lower() in NA_TOKENS:
        return float("nan")
    
    # Se tiver vírgula E ponto, assume que ponto é separador de milhar
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return float("nan")

## Carrega o CSV tratando NA e convertendo lat/lon
def load_data(path=CSV_PATH) -> pd.DataFrame:
    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        na_values=[],
        sep=",",
        engine="python",
        on_bad_lines="warn",
        encoding='utf-8',
    )
    # Normaliza vazios/NA
    df = df.map(lambda v: pd.NA if _is_na_token(v) else str(v).strip())

    # Converte lat/lon
    for col in (COL_LAT, COL_LON):
        if col in df.columns:
            df[col] = df[col].apply(_to_float_ptbr)

    return df

## Filtra para conter apenas coordenadas reais
def filter_valid_coords(df: pd.DataFrame) -> pd.DataFrame:
    from src.config import COL_LAT, COL_LON
    mask = df[COL_LAT].between(-90, 90) & df[COL_LON].between(-180, 180)
    return df.loc[mask].copy()

## Divide colunas que possuem mais de um valor em lista
def split_multivalue(value) -> list[str]:
    if pd.isna(value):
        return []
    parts = [p.strip() for p in str(value).split(";")]
    return [p for p in parts if p and p.lower() not in NA_TOKENS]

## Plot: Coloca "-" para aparecer no hover quando NA
def format_cell_for_hover(v) -> str:
    if pd.isna(v):
        return "—"
    return str(v)

## Plot: Definição automatica das cores (em paleta de arco-iris)
def rainbow_colors(n: int, s: float = 0.70, l: float = 0.50) -> list[str]: #s = saturação (0..1), l = luminosidade (0..1)
    if n <= 0:
        return []
    cores = []
    for i in range(n):
        h = i / n # 0..1 (um círculo completo)
        r, g, b = colorsys.hls_to_rgb(h, l, s) 
        cores.append("#{:02x}{:02x}{:02x}".format(
            round(r * 255), round(g * 255), round(b * 255)
        ))
    return cores

## Plot: Formatar titulo como anotacao
def make_title_annotation(text):
    return dict(
        text=text,
        x=0.5,
        y=1.02,
        xref="paper",
        yref="paper",
        xanchor="center",
        yanchor="bottom",
        showarrow=False,
        font=dict(size=17, color="#333333")
    )

## Plot: Formatar legenda/texto como anotacao
def make_footer_annotations(lines, start_y=-0.005, line_height=-0.04):
    annotations = []
    for i, line in enumerate(lines):
        if isinstance(line, tuple):
            text, color = line
        else:
            text, color = line, "#333333"
        annotations.append(dict(
            text=text,
            xref="paper", yref="paper",
            x=0.001,
            y=start_y + i * line_height,
            xanchor="left",
            yanchor="top",
            showarrow=False,
            font=dict(size=12, color=color, family="Arial, sans-serif"),
        ))
    return annotations

## Mapa: Espalhar pontos com mesma coordenada
def aplicar_jitter(df, lat_col, lon_col, raio_graus=0.001, seed=42):
    # 1 pixel no zoom z ≈ 360 / (256 * 2^z) graus
    #raio_graus = 3 * 360 / (256 * 2**zoom_inicial)

    rng = np.random.default_rng(seed)
    df = df.copy()

    grupos = df.groupby([lat_col, lon_col])

    for (lat, lon), idx in grupos.groups.items():
        n = len(idx)
        if n <= 1:
            continue  # ponto unico nao desloca

        # Distribui em circulo (angulos igualmente espaçados) com raio aleatorio dentro do disco (para evitar anel perfeito)
        angulos = np.linspace(0, 2 * np.pi, n, endpoint=False)
        angulos += rng.uniform(0, 2 * np.pi)  # rotação aleatoria
        raio_efetivo = raio_graus * (1 + np.log10(max(n, 1))) # proporcional pela quantidade de pontos
        raios = raio_efetivo * np.sqrt(rng.uniform(0.3, 1.0, size=n))

        # Correcao de latitude: Para o Brasil (lat ~ -15°), cosseno ~0.97 (quase 1)
        cos_lat = np.cos(np.radians(lat)) or 1.0

        dlat = raios * np.sin(angulos)
        dlon = raios * np.cos(angulos) / cos_lat

        df.loc[idx, lat_col] = lat + dlat
        df.loc[idx, lon_col] = lon + dlon

    return df
