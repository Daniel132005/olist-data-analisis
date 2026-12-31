"""Simplified, editorial-style executive dashboard for Olist E-Commerce Analytics."""

from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MART_OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "orders_mart.parquet"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


st.set_page_config(
    page_title="Olist · Inteligencia Logística y CX",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

EDITORIAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,600;6..72,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #1A1D1A;
}

.stApp {
    background-color: #F7F6F2;
}

#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stSidebarCollapsedControl"] {
    visibility: hidden;
    display: none;
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 2.5rem;
    max-width: 1240px;
}

.eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #5C615B;
    margin-bottom: 0.4rem;
}

.hero-title {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 2.65rem;
    font-weight: 700;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #121512;
    margin: 0 0 0.6rem 0;
}

.hero-subtitle {
    font-size: 1rem;
    color: #4A4E49;
    max-width: 68ch;
    line-height: 1.5;
    margin-bottom: 1.4rem;
}

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E5E2DC;
    border-top: 2.5px solid #1A1D1A;
    border-radius: 10px;
    padding: 1.1rem 1.2rem;
}

.kpi-card.alert-top {
    border-top-color: #B4430B;
}

.kpi-card.green-top {
    border-top-color: #0E4B38;
}

.kpi-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #6B706A;
    margin-bottom: 0.4rem;
}

.kpi-value {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 2.15rem;
    font-weight: 700;
    color: #121512;
    font-variant-numeric: tabular-nums;
    line-height: 1.1;
}

.kpi-value.alert {
    color: #B4430B;
}

.kpi-pill {
    display: inline-block;
    margin-top: 0.55rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    padding: 0.18rem 0.55rem;
    border-radius: 999px;
}

.pill-green {
    color: #0E4B38;
    background: #E6F2ED;
}

.pill-terra {
    color: #9A3412;
    background: #FDECE6;
}

.kpi-note {
    margin-top: 0.55rem;
    font-size: 0.8rem;
    color: #5C615B;
}

.hallazgo-bar {
    background: #FFFFFF;
    border: 1px solid #E5E2DC;
    border-left: 3px solid #B4430B;
    border-radius: 8px;
    padding: 0.85rem 1.1rem;
    margin: 0.6rem 0 1.2rem 0;
    font-size: 0.92rem;
    color: #2D312C;
    line-height: 1.5;
}

.hallazgo-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 600;
    color: #B4430B;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-right: 0.6rem;
}

.case-card {
    background: #FFFFFF;
    border: 1px solid #E5E2DC;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.75rem;
}

.case-num {
    font-family: 'JetBrains Mono', monospace;
    color: #0E4B38;
    font-weight: 600;
    font-size: 0.78rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
</style>
"""
st.markdown(EDITORIAL_CSS, unsafe_allow_html=True)

PLOTLY_BASE = dict(
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(family="Plus Jakarta Sans, sans-serif", color="#2D312C", size=12),
    margin=dict(l=24, r=24, t=56, b=24),
    xaxis=dict(gridcolor="#EFECE6", zerolinecolor="#E5E2DC", showline=False),
    yaxis=dict(gridcolor="#EFECE6", zerolinecolor="#E5E2DC", showline=False),
)


CATEGORY_ES = {
    "health_beauty": "Salud y belleza",
    "watches_gifts": "Relojes y regalos",
    "bed_bath_table": "Cama, mesa y baño",
    "sports_leisure": "Deportes y ocio",
    "computers_accessories": "Informática y accesorios",
    "furniture_decor": "Muebles y decoración",
    "housewares": "Artículos del hogar",
    "auto": "Automotriz",
    "cool_stuff": "Novedades y regalos",
    "telephony": "Telefonía",
    "toys": "Juguetes",
    "garden_tools": "Jardinería y herramientas",
    "perfumery": "Perfumería",
    "baby": "Bebés",
    "electronics": "Electrónica",
    "stationery": "Papelería",
    "pet_shop": "Mascotas",
    "office_furniture": "Muebles de oficina",
    "fashion_bags_accessories": "Bolsos y accesorios",
    "consoles_games": "Consolas y videojuegos",
    "home_appliances": "Electrodomésticos",
    "luggage_accessories": "Equipaje y viajes",
}


STATE_NAMES = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AM": "Amazonas",
    "AP": "Amapá",
    "BA": "Bahía",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MG": "Minas Gerais",
    "MS": "Mato Grosso do Sul",
    "MT": "Mato Grosso",
    "PA": "Pará",
    "PB": "Paraíba",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "PR": "Paraná",
    "RJ": "Río de Janeiro",
    "RN": "Rio Grande do Norte",
    "RO": "Rondônia",
    "RR": "Roraima",
    "RS": "Rio Grande do Sul",
    "SC": "Santa Catarina",
    "SE": "Sergipe",
    "SP": "São Paulo",
    "TO": "Tocantins",
}


def translate_category(cat: str) -> str:
    """Translate English Olist category slug into clean Spanish label."""
    if cat in CATEGORY_ES:
        return CATEGORY_ES[cat]
    return cat.replace("_", " ").capitalize()


@st.cache_data(show_spinner="Cargando datos...")
def load_data(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    if not mart_path.exists():
        from src.build_mart import build_orders_mart
        return build_orders_mart()
    return pd.read_parquet(mart_path)


df = load_data()
df["category_es"] = df["primary_category"].map(translate_category)
df["state_name"] = df["customer_state"].map(lambda s: STATE_NAMES.get(s, s))

# Header
st.markdown('<div class="eyebrow">Olist E-Commerce · Inteligencia Logística y CX</div>', unsafe_allow_html=True)
st.markdown('<h1 class="hero-title">Impacto del retraso logístico<br>en la experiencia del cliente</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-subtitle">'
    "Análisis de 96,470 órdenes entregadas para identificar cómo la demora dispara las reseñas de 1 estrella "
    "y dónde actuar primero."
    "</p>",
    unsafe_allow_html=True,
)

# Clean top filter bar (simple, hard to break)
f1, f2, f3 = st.columns([1.2, 1.2, 0.8])
with f1:
    states_list = ["Todos los estados (27)"] + sorted(df["state_name"].dropna().unique().tolist())
    selected_state = st.selectbox("Estado", options=states_list, index=0)
with f2:
    top_raw_cats = [
        c for c in df["primary_category"].value_counts().head(15).index.tolist() if c != "unknown"
    ]
    cats_list = ["Todas las categorías"] + [translate_category(c) for c in top_raw_cats]
    selected_cat = st.selectbox("Categoría principal", options=cats_list, index=0)
with f3:
    years_list = ["Todo el período (2016–2018)", "2017", "2018"]
    selected_year = st.selectbox("Año de compra", options=years_list, index=0)

filtered = df.copy()
if selected_state != "Todos los estados (27)":
    filtered = filtered[filtered["state_name"] == selected_state]
if selected_cat != "Todas las categorías":
    filtered = filtered[filtered["category_es"] == selected_cat]
if selected_year != "Todo el período (2016–2018)":
    filtered = filtered[filtered["order_purchase_timestamp"].dt.year == int(selected_year)]

if filtered.empty:
    st.info("No hay órdenes para esa combinación puntual. Prueba seleccionando 'Todos' en alguno de los filtros.")
    st.stop()

# KPI Row
total_orders = len(filtered)
delayed_df = filtered[filtered["is_delayed"]]
ontime_df = filtered[~filtered["is_delayed"]]

delay_rate = (len(delayed_df) / total_orders) * 100
ontime_one_star = (ontime_df["review_score"].eq(1).mean() * 100) if len(ontime_df) else 0.0
delayed_one_star = (delayed_df["review_score"].eq(1).mean() * 100) if len(delayed_df) else 0.0
multiplier = (delayed_one_star / ontime_one_star) if ontime_one_star > 0 else 0.0
delayed_gmv = delayed_df["items_total_price"].sum()
median_days = filtered["actual_delivery_days"].median()
p90_days = filtered["actual_delivery_days"].quantile(0.90)

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(
        f"""
        <div class="kpi-card green-top">
            <div class="kpi-label">Órdenes Analizadas</div>
            <div class="kpi-value">{total_orders:,}</div>
            <span class="pill-green kpi-pill">100% entregadas y sanitizadas</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Órdenes con Retraso (&gt;0d)</div>
            <div class="kpi-value">{delay_rate:.2f}%</div>
            <div class="kpi-note">{len(delayed_df):,} órdenes fuera de fecha</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        f"""
        <div class="kpi-card alert-top">
            <div class="kpi-label">1★ en Órdenes Retrasadas</div>
            <div class="kpi-value alert">{delayed_one_star:.1f}%</div>
            <div class="kpi-note">{multiplier:.1f}x vs. a tiempo ({ontime_one_star:.1f}%)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Entrega P50 / P90</div>
            <div class="kpi-value">{median_days:.0f}d / {p90_days:.0f}d</div>
            <span class="pill-terra kpi-pill">GMV retrasado: R$ {delayed_gmv:,.0f}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "1. Impacto del retraso",
        "2. Geografía (dónde actuar)",
        "3. Categorías y tendencia",
        "4. Caso de estudio (7 partes)",
    ]
)

with tab1:
    st.markdown(
        '<div class="hallazgo-bar">'
        '<span class="hallazgo-tag">Hallazgo clave</span>'
        "El deterioro no es gradual: pasar de entrega a tiempo a solo <strong>1–3 días de retraso</strong> "
        "dispara las reseñas de 1 estrella, y a partir de los 4 días superan el <strong>50%</strong>."
        "</div>",
        unsafe_allow_html=True,
    )
    c_left, c_right = st.columns(2)

    with c_left:
        rev_df = filtered.dropna(subset=["review_score"]).copy()

        def _bucket(d: float) -> str:
            if d <= 0:
                return "A tiempo (<=0d)"
            if d <= 3:
                return "1-3 días tarde"
            if d <= 7:
                return "4-7 días tarde"
            return ">7 días tarde"

        order_map = ["A tiempo (<=0d)", "1-3 días tarde", "4-7 días tarde", ">7 días tarde"]
        rev_df["delay_bucket"] = rev_df["delay_days"].apply(_bucket)
        bucket_agg = (
            rev_df.groupby("delay_bucket", as_index=False)
            .agg(
                orders=("order_id", "count"),
                one_star_pct=("review_score", lambda s: (s == 1).mean() * 100),
            )
        )
        bucket_agg["delay_bucket"] = pd.Categorical(
            bucket_agg["delay_bucket"], categories=order_map, ordered=True
        )
        bucket_agg = bucket_agg.sort_values("delay_bucket")

        colors = ["#0E4B38", "#B45309", "#C2410C", "#B4430B"]
        fig_sev = go.Figure(
            go.Bar(
                x=bucket_agg["delay_bucket"],
                y=bucket_agg["one_star_pct"],
                text=bucket_agg["one_star_pct"].map(lambda v: f"{v:.1f}%"),
                textposition="outside",
                marker_color=colors[: len(bucket_agg)],
                customdata=bucket_agg["orders"],
                hovertemplate="<b>%{x}</b><br>1★: %{y:.1f}%<br>Órdenes: %{customdata:,}<extra></extra>",
            )
        )
        fig_sev.add_hline(
            y=50,
            line_dash="dash",
            line_color="#B4430B",
            annotation_text="Umbral crítico: 50%",
            annotation_position="top left",
            annotation_font_color="#B4430B",
        )
        fig_sev.update_layout(
            **PLOTLY_BASE,
            title="Tasa de reseñas de 1 estrella según severidad del retraso",
            yaxis_title="% Reseñas 1★",
            yaxis_range=[0, 82],
        )
        st.plotly_chart(fig_sev, width="stretch")

    with c_right:
        box_df = filtered.dropna(subset=["review_score"]).copy()
        box_df["review_label"] = box_df["review_score"].astype(int).astype(str) + "★"
        fig_box = px.box(
            box_df,
            x="review_label",
            y="actual_delivery_days",
            color="review_label",
            points=False,
            category_orders={"review_label": ["1★", "2★", "3★", "4★", "5★"]},
            color_discrete_sequence=["#B4430B", "#C2410C", "#D97706", "#64748B", "#0E4B38"],
            title="Días reales de entrega por puntaje de reseña (sin outliers extremos)",
            labels={"review_label": "Puntaje", "actual_delivery_days": "Días de entrega"},
        )
        fig_box.update_layout(**PLOTLY_BASE, showlegend=False, yaxis_range=[0, 55])
        st.plotly_chart(fig_box, width="stretch")

with tab2:
    st.markdown(
        '<div class="hallazgo-bar">'
        '<span class="hallazgo-tag">Prioridad geográfica</span>'
        "<strong>Río de Janeiro (RJ)</strong> y <strong>São Paulo (SP)</strong> concentran la mayor cantidad real de clientes afectados, "
        "mientras que el Nordeste (<strong>AL, MA, SE</strong>) sufre las tasas porcentuales más altas."
        "</div>",
        unsafe_allow_html=True,
    )
    state_agg = (
        filtered.groupby("customer_state", as_index=False)
        .agg(
            orders_count=("order_id", "count"),
            delayed_orders=("is_delayed", "sum"),
            delay_rate_pct=("is_delayed", lambda s: s.mean() * 100),
            gmv_brl=("items_total_price", "sum"),
        )
    )

    brazil_centroids = {
        "AC": (-9.02, -70.81), "AL": (-9.57, -36.78), "AM": (-3.42, -65.86),
        "AP": (1.41, -51.77), "BA": (-12.58, -41.70), "CE": (-5.50, -39.32),
        "DF": (-15.79, -47.88), "ES": (-19.18, -40.31), "GO": (-15.83, -49.84),
        "MA": (-4.96, -45.27), "MG": (-18.51, -44.56), "MS": (-20.77, -54.79),
        "MT": (-12.68, -56.92), "PA": (-3.79, -52.48), "PB": (-7.24, -36.78),
        "PE": (-8.81, -36.95), "PI": (-7.72, -42.73), "PR": (-25.25, -52.02),
        "RJ": (-22.91, -43.17), "RN": (-5.40, -36.95), "RO": (-11.51, -63.58),
        "RR": (2.74, -62.08), "RS": (-30.03, -51.23), "SC": (-27.24, -50.22),
        "SE": (-10.57, -37.39), "SP": (-23.55, -46.63), "TO": (-10.18, -48.33),
    }
    state_agg["state_name"] = state_agg["customer_state"].map(lambda s: STATE_NAMES.get(s, s))
    state_agg["lat"] = state_agg["customer_state"].map(lambda s: brazil_centroids.get(s, (None, None))[0])
    state_agg["lon"] = state_agg["customer_state"].map(lambda s: brazil_centroids.get(s, (None, None))[1])
    map_df = state_agg.dropna(subset=["lat", "lon"]).copy()

    g_left, g_right = st.columns([1.15, 1])
    with g_left:
        fig_map = px.scatter_geo(
            map_df,
            lat="lat",
            lon="lon",
            size="delayed_orders",
            color="delay_rate_pct",
            text="customer_state",
            size_max=30,
            color_continuous_scale=["#0E4B38", "#D97706", "#B4430B"],
            title="Mapa de Brasil · Tamaño: retrasos · Color: % retraso",
            custom_data=["orders_count", "delayed_orders", "delay_rate_pct", "gmv_brl", "state_name"],
        )
        fig_map.update_traces(
            textposition="middle center",
            textfont=dict(size=8, color="#FFFFFF", family="JetBrains Mono, monospace"),
            marker=dict(line=dict(width=1, color="#FFFFFF"), opacity=0.9, sizemin=8),
            hovertemplate=(
                "<b>%{customdata[4]} (%{text})</b><br>Órdenes totales: %{customdata[0]:,}<br>"
                "Órdenes retrasadas: %{customdata[1]:,}<br>Tasa de retraso: %{customdata[2]:.1f}%<br>"
                "GMV total: R$ %{customdata[3]:,.0f}<extra></extra>"
            ),
        )
        fig_map.update_geos(
            scope="south america",
            center=dict(lat=-14.2, lon=-53.0),
            projection_scale=1.55,
            showland=True,
            landcolor="#EFECE6",
            showcountries=True,
            countrycolor="#D6D2C9",
            showocean=True,
            oceancolor="#F7F6F2",
            bgcolor="#FFFFFF",
        )
        fig_map.update_layout(
            paper_bgcolor="#FFFFFF",
            font=dict(family="Plus Jakarta Sans, sans-serif", color="#2D312C", size=12),
            margin=dict(l=10, r=10, t=50, b=10),
            coloraxis_colorbar=dict(
                title="% Retraso<br>(Verde=Bajo, Rojo=Alto)",
                thickness=12,
                len=0.7,
            ),
            height=460,
        )
        st.plotly_chart(fig_map, width="stretch", config={"displayModeBar": False})

    with g_right:
        metric_view = st.radio(
            "Ordenar ranking por:",
            options=["Cantidad de órdenes retrasadas", "Porcentaje (%) de retraso"],
            horizontal=True,
        )
        if metric_view == "Cantidad de órdenes retrasadas":
            top_states = state_agg.sort_values("delayed_orders", ascending=False).head(8).sort_values("delayed_orders", ascending=True)
            max_delayed = float(top_states["delayed_orders"].max()) if not top_states.empty else 100.0
            fig_rank = px.bar(
                top_states,
                x="delayed_orders",
                y="state_name",
                orientation="h",
                text=top_states["delayed_orders"].map(lambda v: f"{int(v):,}"),
                color_discrete_sequence=["#D97706"],
                title="Top 8 estados por cantidad de órdenes retrasadas",
                labels={"delayed_orders": "Órdenes con retraso", "state_name": "Estado"},
            )
            rank_xaxis_max = max_delayed * 1.18
        else:
            top_states = (
                state_agg[state_agg["orders_count"] >= 100]
                .sort_values("delay_rate_pct", ascending=False)
                .head(8)
                .sort_values("delay_rate_pct", ascending=True)
            )
            max_rate = float(top_states["delay_rate_pct"].max()) if not top_states.empty else 25.0
            fig_rank = px.bar(
                top_states,
                x="delay_rate_pct",
                y="state_name",
                orientation="h",
                text=top_states["delay_rate_pct"].map(lambda v: f"{v:.1f}%"),
                color_discrete_sequence=["#B4430B"],
                title="Top 8 estados por % de retraso (mín. 100 órdenes)",
                labels={"delay_rate_pct": "% de retraso", "state_name": "Estado"},
            )
            rank_xaxis_max = max_rate * 1.18
        fig_rank.update_traces(textposition="outside", cliponaxis=False)
        fig_rank.update_layout(**PLOTLY_BASE, height=400, xaxis_range=[0, rank_xaxis_max])
        st.plotly_chart(fig_rank, width="stretch")

with tab3:
    t_left, t_right = st.columns(2)
    with t_left:
        cat_agg = (
            filtered[filtered["primary_category"] != "unknown"]
            .groupby("category_es", as_index=False)
            .agg(
                delayed_gmv=("items_total_price", lambda s: s[filtered.loc[s.index, "is_delayed"]].sum()),
            )
            .sort_values("delayed_gmv", ascending=False)
            .head(8)
            .sort_values("delayed_gmv", ascending=True)
        )
        max_gmv = float(cat_agg["delayed_gmv"].max()) if not cat_agg.empty else 100_000.0
        fig_cat = px.bar(
            cat_agg,
            x="delayed_gmv",
            y="category_es",
            orientation="h",
            text=cat_agg["delayed_gmv"].map(lambda v: f"R$ {v/1000:.1f}k"),
            color_discrete_sequence=["#B4430B"],
            title="Top 8 categorías por ingreso (GMV) expuesto a retrasos",
            labels={"delayed_gmv": "GMV retrasado (R$)", "category_es": "Categoría"},
        )
        fig_cat.update_traces(textposition="outside", cliponaxis=False)
        fig_cat.update_layout(**PLOTLY_BASE, xaxis_range=[0, max_gmv * 1.22])
        st.plotly_chart(fig_cat, width="stretch")

    with t_right:
        trend_df = (
            filtered[filtered["purchase_month"] >= "2017-01-01"]
            .groupby("purchase_month", as_index=False)
            .agg(
                orders_count=("order_id", "count"),
                delay_rate_pct=("is_delayed", lambda s: s.mean() * 100),
            )
            .sort_values("purchase_month")
        )
        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Bar(
                x=trend_df["purchase_month"],
                y=trend_df["orders_count"],
                name="Órdenes",
                marker_color="#D6E4DE",
                yaxis="y",
            )
        )
        fig_trend.add_trace(
            go.Scatter(
                x=trend_df["purchase_month"],
                y=trend_df["delay_rate_pct"],
                name="Tasa de retraso (%)",
                mode="lines+markers",
                line=dict(color="#B4430B", width=2.5),
                yaxis="y2",
            )
        )
        trend_layout = {
            **PLOTLY_BASE,
            "margin": dict(l=24, r=24, t=70, b=55),
            "yaxis": dict(title="Órdenes", gridcolor="#EFECE6"),
        }
        fig_trend.update_layout(
            **trend_layout,
            title="Evolución mensual: Volumen vs. Tasa de retraso (%)",
            yaxis2=dict(title="Retraso (%)", overlaying="y", side="right", showgrid=False, range=[0, 22]),
            legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="center", x=0.5),
        )
        st.plotly_chart(fig_trend, width="stretch")

with tab4:
    sections = [
        ("1. Contexto", "Olist conecta a miles de vendedores con compradores en Brasil; cuando la logística falla, el impacto recae sobre la reputación del marketplace."),
        ("2. Pregunta de negocio", "¿Cuánto impactan los retrasos de entrega en las reseñas de 1 estrella, y en qué estados y categorías conviene actuar primero?"),
        ("3. Datos", "96,470 órdenes entregadas reales (2016–2018) consolidadas desde los 9 CSV públicos de Olist en Kaggle, sanitizadas con DuckDB y validadas con pytest."),
        ("4. Análisis", "Se resolvieron relaciones 1:N con CTEs (items, pagos y deduplicación de reseñas), se calcularon días de retraso vs. fecha estimada, percentiles P50/P90 y exposición de GMV."),
        ("5. Hallazgos", "(1) Las reseñas de 1★ saltan de 6.6% a 53.8% (8.1x) cuando hay retraso. (2) RJ concentra el mayor impacto operativo (1,495 retrasos, 12.1%). (3) Health & Beauty, Watches & Gifts y Bed Bath Table concentran >R$ 264k en GMV retrasado."),
        ("6. Recomendación", "Priorizar acuerdos con transportistas en RJ y rutas hacia el Nordeste (AL/MA), y recalibrar la fecha estimada en categorías de alto GMV para evitar promesas incumplibles."),
        ("7. Aprendizajes", "Sin deduplicar tablas 1:N ni separar tasa vs. volumen, las conclusiones cambian por completo: un estado pequeño puede liderar en tasa de retraso mientras el mayor impacto real está en mercados de alto volumen como RJ."),
    ]
    for title, body in sections:
        st.markdown(
            f"""
            <div class="case-card">
                <div class="case-num">{title}</div>
                <div style="margin-top:0.35rem; color:#2D312C; line-height:1.5;">{body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown(
    '<div style="margin-top:1.5rem; padding-top:0.8rem; border-top:1px solid #E5E2DC; '
    'display:flex; justify-content:space-between; font-family:JetBrains Mono, monospace; '
    'font-size:0.74rem; color:#6B706A;">'
    '<span>Fuente: Olist Brazilian E-Commerce (Kaggle) · Datos reales 2016–2018</span>'
    '<span>Pipeline: DuckDB + pandas + pytest · 96,470 órdenes sanitizadas</span>'
    "</div>",
    unsafe_allow_html=True,
)
