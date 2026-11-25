# src/plots/mapa.py

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
pio.renderers.default = "nteract"
# testei: "notebook_connected", "vscode", "nteract" parece que os pontos estao la, mas nao da pra ver mapa e nem pontos

from src.config import (
    COL_LAT, COL_LON, COL_ID, COL_FAMILY, COL_GENUS, COL_SPECIES, COL_ORDER,
    HOVER_COLS, HOVER_LABELS, FILTER_COLS,
    PALETTE, MAP_STYLE, OUTPUT_DIR, FOOTER_TEXT, OUT_FILE
    )
from src.io_utils import (
    load_data, filter_valid_coords, split_multivalue, format_cell_for_hover,rainbow_colors,make_title_annotation,make_footer_annotations,aplicar_jitter
    )


### Preparação dos dados
def prepare(df: pd.DataFrame) -> pd.DataFrame:
    ## Filtra coordenadas validas e formata colunas para hover
    d = filter_valid_coords(df).copy()

    ## Hover: formata tudo como string, listas -> 'a, b'
    for col in HOVER_COLS:
        if col not in d.columns:
            d[col] = pd.NA
        if col in ("ngsDataType", "PCRGene"):
            d[col] = d[col].apply(
                lambda v: "; ".join(split_multivalue(v)) or "—"
            )
        else:
            d[col] = d[col].apply(format_cell_for_hover)

    ## Normaliza Family/Genus
    d[COL_ORDER] = d[COL_ORDER].fillna("Desconhecida")
    d[COL_FAMILY] = d[COL_FAMILY].fillna("Desconhecida")
    d[COL_GENUS]  = d[COL_GENUS].fillna("Desconhecido")

    return d


###  Hover template
def _hover_template() -> str:
    lines = [
        f"<b>{HOVER_LABELS.get(c, c)}</b>: %{{customdata[{i}]}}"
        for i, c in enumerate(HOVER_COLS)
    ]
    return "<br>".join(lines) + "<extra></extra>"


### Construção da figura com filtros
def build_map(df: pd.DataFrame) -> go.Figure:
    d = prepare(df)
    fig = go.Figure()
    d_plot = aplicar_jitter(d, COL_LAT, COL_LON, raio_graus=0.002, seed=42)

    ## Traces por ordem
    ordens = sorted(d[COL_ORDER].unique())
    ord_colors = rainbow_colors(len(ordens))
    color_ord = dict(zip(ordens, ord_colors))

    order_trace_idx = {}
    for ord in ordens:
        sub = d_plot[d_plot[COL_ORDER] == ord]
        idx = len(fig.data)
        order_trace_idx[ord] = idx

        fig.add_trace(go.Scattermap(
            lat=sub[COL_LAT],
            lon=sub[COL_LON],
            mode="markers",
            marker=dict(size=12, color=color_ord[ord], symbol="circle", opacity=0.60),
            name=ord,
            legendgroup=f"ord_{ord}",
            customdata=sub[HOVER_COLS].values,
            hovertemplate=_hover_template(),
            visible=True,
            meta={"type": "order", "order": ord},
        ))

    ## Traces por família
    families = sorted(d[COL_FAMILY].unique())
    fam_colors = rainbow_colors(len(families))
    color_fam = dict(zip(families, fam_colors))

    family_trace_idx = {}
    for fam in families:
        sub = d_plot[d_plot[COL_FAMILY] == fam]
        idx = len(fig.data)
        family_trace_idx[fam] = idx

        fig.add_trace(go.Scattermap(
            lat=sub[COL_LAT],
            lon=sub[COL_LON],
            mode="markers",
            marker=dict(size=12, color=color_fam[fam], symbol="circle",opacity=0.60),
            name=fam,
            legendgroup=f"fam_{fam}",
            customdata=sub[HOVER_COLS].values,
            hovertemplate=_hover_template(),
            visible=False,
            meta={"type": "family", "family": fam},
        ))

    ## Traces por NGS (explode multivalorado)
    ngs_values = sorted({v for lst in d["ngsDataType"].apply(split_multivalue) for v in lst})
    color_ngs = {ng: PALETTE[i % len(PALETTE)] for i, ng in enumerate(ngs_values)}

    ngs_trace_idx = {}
    for ngs in ngs_values:
        mask = d_plot["ngsDataType"].apply(lambda v: ngs in split_multivalue(v))
        sub = d_plot[mask]
        if sub.empty:
            continue
        idx = len(fig.data)
        ngs_trace_idx[ngs] = idx

        fig.add_trace(go.Scattermap(
            lat=sub[COL_LAT],
            lon=sub[COL_LON],
            mode="markers",
            marker=dict(size=12, color=color_ngs[ngs], symbol="circle", opacity=0.60),
            name=f"NGS: {ngs}",
            legendgroup=f"ngs_{ngs}",
            customdata=sub[HOVER_COLS].values,
            hovertemplate=_hover_template(),
            visible=False,
            meta={"type": "ngs", "ngs": ngs},
        ))

    ## Traces por Gene (explode multivalorado)
    gene_values = sorted({v for lst in d["PCRGene"].apply(split_multivalue) for v in lst})
    color_gen = {gn: PALETTE[i % len(PALETTE)] for i, gn in enumerate(gene_values)}

    gene_trace_idx = {}
    for gene in gene_values:
        mask = d_plot["PCRGene"].apply(lambda v: gene in split_multivalue(v))
        sub = d_plot[mask]
        if sub.empty:
            continue
        idx = len(fig.data)
        gene_trace_idx[gene] = idx

        fig.add_trace(go.Scattermap(
            lat=sub[COL_LAT],
            lon=sub[COL_LON],
            mode="markers",
            marker=dict(size=12, color=color_gen[gene], symbol="circle", opacity=0.60),
            name=f"Gene: {gene}",
            legendgroup=f"gene_{gene}",
            customdata=sub[HOVER_COLS].values,
            hovertemplate=_hover_template(),
            visible=False,
            meta={"type": "gene", "gene": gene},
        ))

    #n_family_traces = len(family_trace_idx)
    #n_order_traces = len(order_trace_idx)
    #n_ngs_traces = len(ngs_trace_idx)
    #n_gene_traces = len(gene_trace_idx)
    total_traces = len(fig.data)

    ## Menu de filtros, botoes, legenda, titulo
    def _visibility(active: str) -> list[bool]:
        vis = [False] * total_traces
        for ord, idx in order_trace_idx.items():
            vis[idx] = (active in ("all", "order"))        
        for fam, idx in family_trace_idx.items():
            vis[idx] = (active in ("all", "family"))
        for ngs, idx in ngs_trace_idx.items():
            vis[idx] = (active in ("all", "ngs"))
        for gene, idx in gene_trace_idx.items():
            vis[idx] = (active in ("all", "gene"))
        return vis
    
    footer_ann = make_footer_annotations(FOOTER_TEXT)

    buttons = [
        dict(
            label="Order",
            method="update",
            args=[{"visible": _visibility("order")},
                  {"annotations": [make_title_annotation("LMUSP Specimens identified by Order")] + footer_ann}]
        ),
        dict(
            label="Family",
            method="update",
            args=[{"visible": _visibility("family")},
                  {"annotations": [make_title_annotation("LMUSP Specimens identified by Family")] + footer_ann}]
        ),
        dict(
            label="NGS data",
            method="update",
            args=[{"visible": _visibility("ngs")},
                  {"annotations": [make_title_annotation("LMUSP Specimens with NGS data")] + footer_ann}]
        ),
        dict(
            label="Gene sequenced (Sanger)",
            method="update",
            args=[{"visible": _visibility("gene")},
                  {"annotations": [make_title_annotation("LMUSP Specimens with Gene sequenced (Sanger)")] + footer_ann}]
        ),
    ]

    updatemenus = [
        dict(
            type="dropdown",
            direction="down",
            x=0.0, y=1.0, xanchor="left", yanchor="top",
            showactive=True,
            buttons=buttons,
            bgcolor="#ffffff",
            bordercolor="#cccccc",
            borderwidth=1,
            font=dict(
                family="Arial, sans-serif",
                size=12,
                color="#333333"
            ),
            pad={"r": 10, "t": 5, "b": 5, "l": 10}
        )
    ]

    ## Layout
    lat_min, lat_max = float(d[COL_LAT].min()), float(d[COL_LAT].max())
    lon_min, lon_max = float(d[COL_LON].min()), float(d[COL_LON].max())

    center_lat = (lat_min + lat_max) / 2
    center_lon = (lon_min + lon_max) / 2

    n_families = len(families)
    legend_height = max(720, 40 + n_families * 20)

    fig.update_layout(
        autosize=False,
        map=dict(
            style=MAP_STYLE,
            center=dict(lat=center_lat, lon=center_lon),
            zoom=3,
        ),
        height=legend_height,
        width=1200,
        margin=dict(l=200, r=200, t=80, b=120),
        annotations=[make_title_annotation("LMUSP Specimens")] + footer_ann,
        legend=dict(
            orientation="v",
            yanchor="top", y=1.0,
            xanchor="left", x=1.01,
            bgcolor="#ffffff",
            bordercolor="#cccccc",
            borderwidth=1,
            font=dict(
                family="Arial, sans-serif",
                size=12,
                color="#333333"
            ),
            entrywidth=1,
            entrywidthmode="fraction",
            tracegroupgap=0.1,
            itemsizing="constant",
        ),
        updatemenus=updatemenus,
    )

    return fig


### Salvar
def save_map(fig: go.Figure, filename: str = OUT_FILE):
    out = OUTPUT_DIR / filename
    fig.write_html(
        out,
        include_plotlyjs="cdn",
        full_html=True,
        config={
            "displaylogo": True,
            "scrollZoom": True,
            "toImageButtonOptions": {"format": "png", "scale": 2},
        },
    )
    print(f"[ok] mapa salvo em: {out}")
    return out

def main():
    df = load_data()
    ## Feedback
    print(f"[info] {len(df)} linhas carregadas; "
          f"{df[COL_LAT].notna().sum()} com latitude preenchida")

    fig = build_map(df)
    save_map(fig)


if __name__ == "__main__":
    main()
