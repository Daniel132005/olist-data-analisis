"""Interactive executive dashboard for Olist E-Commerce Analytics."""

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.build_mart import MART_OUTPUT_PATH, build_orders_mart


st.set_page_config(
    page_title="Olist Logistics & CX Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
    background: radial-gradient(circle at 12% 0%, #151E32 0%, #0B0F17 48%);
    color: #E2E8F0;
}

/* Hide default Streamlit chrome */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}

.hero-eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #F59E0B;
    margin-bottom: 0.35rem;
}

.hero-title {
    font-size: 2.25rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.15;
    color: #F8FAFC;
    margin: 0 0 0.5rem 0;
}

.hero-subtitle {
    font-size: 1.02rem;
    color: #94A3B8;
    max-width: 78ch;
    line-height: 1.55;
    margin-bottom: 1.5rem;
}

.kpi-card {
    background: linear-gradient(145deg, rgba(18, 24, 38, 0.95), rgba(15, 23, 42, 0.75));
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 14px;
    padding: 1.15rem 1.25rem;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
}

.kpi-label {
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94A3B8;
    margin-bottom: 0.35rem;
}

.kpi-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.85rem;
    font-weight: 700;
    color: #F8FAFC;
    font-variant-numeric: tabular-nums;
    line-height: 1.15;
}

.kpi-delta-alert {
    display: inline-block;
    margin-top: 0.45rem;
    font-size: 0.78rem;
    font-weight: 600;
    color: #FB7185;
    background: rgba(244, 63, 94, 0.12);
    border: 1px solid rgba(244, 63, 94, 0.25);
    padding: 0.15rem 0.5rem;
    border-radius: 999px;
}

.kpi-delta-ok {
    display: inline-block;
    margin-top: 0.45rem;
    font-size: 0.78rem;
    font-weight: 600;
    color: #34D399;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.25);
    padding: 0.15rem 0.5rem;
    border-radius: 999px;
}

.kpi-delta-amber {
    display: inline-block;
    margin-top: 0.45rem;
    font-size: 0.78rem;
    font-weight: 600;
    color: #FBBF24;
    background: rgba(245, 158, 11, 0.12);
    border: 1px solid rgba(245, 158, 11, 0.25);
    padding: 0.15rem 0.5rem;
    border-radius: 999px;
}

.insight-box {
    background: rgba(245, 158, 11, 0.08);
    border-left: 3px solid #F59E0B;
    border-radius: 0 10px 10px 0;
    padding: 0.9rem 1.1rem;
    margin: 0.75rem 0 1.25rem 0;
    font-size: 0.94rem;
    color: #E2E8F0;
}

.case-card {
    background: rgba(18, 24, 38, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.85rem;
}

.case-num {
    font-family: 'JetBrains Mono', monospace;
    color: #F59E0B;
    font-weight: 700;
    font-size: 0.82rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Plus Jakarta Sans, sans-serif", color="#CBD5E1", size=12),
    margin=dict(l=20, r=20, t=52, b=20),
    xaxis=dict(gridcolor="rgba(148, 163, 184, 0.10)", zerolinecolor="rgba(148, 163, 184, 0.15)"),
    yaxis=dict(gridcolor="rgba(148, 163, 184, 0.10)", zerolinecolor="rgba(148, 163, 184, 0.15)"),
)


@st.cache_data(show_spinner="Cargando tabla analítica...")
def load_data(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    if not mart_path.exists():
        return build_orders_mart()
    return pd.read_parquet(mart_path)


df = load_data()

# Sidebar filters
with st.sidebar:
    st.markdown("### Filtros del análisis")
    all_states = sorted(df["customer_state"].dropna().unique().tolist())
    selected_states = st.multiselect(
        "Estados (UF)",
        options=all_states,
        default=[],
        placeholder="Todos los estados (27)",
    )

    min_date = df["order_purchase_timestamp"].min().date()
    max_date = df["order_purchase_timestamp"].max().date()
    date_range = st.date_input(
        "Rango de fechas de compra",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    top_cats = df["primary_category"].value_counts().head(20).index.tolist()
    selected_cats = st.multiselect(
        "Categorías principales",
        options=top_cats,
        default=[],
        placeholder="Todas las categorías",
    )

    st.divider()
    st.caption(
        "Fuente: Olist Brazilian E-Commerce (Kaggle) · Datos reales 2016–2018 · "
        "Pipeline DuckDB + pandas + pytest"
    )

# Apply filters
filtered = df.copy()
if selected_states:
    filtered = filtered[filtered["customer_state"].isin(selected_states)]
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_d, end_d = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]) + pd.Timedelta(days=1)
    filtered = filtered[
        (filtered["order_purchase_timestamp"] >= start_d)
        & (filtered["order_purchase_timestamp"] < end_d)
    ]
if selected_cats:
    filtered = filtered[filtered["primary_category"].isin(selected_cats)]

if filtered.empty:
    st.warning("No hay órdenes que coincidan con los filtros seleccionados.")
    st.stop()

# Hero Header
st.markdown('<div class="hero-eyebrow">Olist E-Commerce · Caso de Estudio de Portafolio</div>', unsafe_allow_html=True)
st.markdown('<h1 class="hero-title">Impacto Logístico en la Satisfacción del Cliente</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-subtitle">'
    "Análisis de 96,470 órdenes entregadas para identificar cómo los retrasos destruyen el puntaje de reseñas, "
    "qué estados concentran el cuello de botella real y qué categorías tienen mayor ingreso expuesto."
    "</p>",
    unsafe_allow_html=True,
)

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

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Órdenes Analizadas</div>
            <div class="kpi-value">{total_orders:,}</div>
            <span class="kpi-delta-ok">100% entregadas y sanitizadas</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Tasa de Retraso</div>
            <div class="kpi-value">{delay_rate:.2f}%</div>
            <span class="kpi-delta-amber">{len(delayed_df):,} órdenes fuera de plazo</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">1★ en Órdenes Retrasadas</div>
            <div class="kpi-value">{delayed_one_star:.1f}%</div>
            <span class="kpi-delta-alert">{multiplier:.1f}x vs. a tiempo ({ontime_one_star:.1f}%)</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Entrega P50 / P90</div>
            <div class="kpi-value">{median_days:.0f}d / {p90_days:.0f}d</div>
            <span class="kpi-delta-amber">GMV retrasado: R$ {delayed_gmv:,.0f}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "1. Impacto del Retraso",
        "2. Geografía (Dónde Actuar)",
        "3. Categorías y Tendencia",
        "4. Caso de Estudio (7 Partes)",
    ]
)

with tab1:
    st.markdown(
        '<div class="insight-box">'
        "<strong>Hallazgo clave:</strong> El deterioro de la experiencia no es gradual: pasar de entrega a tiempo "
        "a solo <strong>1–3 días de retraso</strong> dispara las reseñas de 1 estrella, y a partir de los 4 días superan el 50%."
        "</div>",
        unsafe_allow_html=True,
    )
    col_a, col_b = st.columns(2)

    with col_a:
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
                avg_score=("review_score", "mean"),
            )
        )
        bucket_agg["delay_bucket"] = pd.Categorical(
            bucket_agg["delay_bucket"], categories=order_map, ordered=True
        )
        bucket_agg = bucket_agg.sort_values("delay_bucket")

        fig_sev = px.bar(
            bucket_agg,
            x="delay_bucket",
            y="one_star_pct",
            text=bucket_agg["one_star_pct"].map(lambda v: f"{v:.1f}%"),
            color="one_star_pct",
            color_continuous_scale=["#10B981", "#F59E0B", "#F43F5E"],
            title="Tasa de reseñas de 1 estrella según severidad del retraso",
            labels={"delay_bucket": "Severidad", "one_star_pct": "% Reseñas 1★"},
            custom_data=["orders", "avg_score"],
        )
        fig_sev.update_traces(
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>1★: %{y:.2f}%<br>Órdenes: %{customdata[0]:,}<br>Score prom: %{customdata[1]:.2f}<extra></extra>",
        )
        fig_sev.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False, yaxis_range=[0, 82])
        st.plotly_chart(fig_sev, use_container_width=True)

    with col_b:
        box_df = filtered.dropna(subset=["review_score"]).copy()
        box_df["review_label"] = box_df["review_score"].astype(int).astype(str) + "★"
        fig_box = px.box(
            box_df,
            x="review_label",
            y="actual_delivery_days",
            color="review_label",
            category_orders={"review_label": ["1★", "2★", "3★", "4★", "5★"]},
            color_discrete_sequence=["#F43F5E", "#FB7185", "#F59E0B", "#38BDF8", "#10B981"],
            title="Distribución de días reales de entrega por puntaje de reseña",
            labels={"review_label": "Puntaje", "actual_delivery_days": "Días de entrega"},
        )
        fig_box.update_layout(**PLOTLY_LAYOUT, showlegend=False, yaxis_range=[0, 60])
        st.plotly_chart(fig_box, use_container_width=True)

with tab2:
    st.markdown(
        '<div class="insight-box">'
        "<strong>Tasa vs. Volumen:</strong> Estados del Nordeste (AL, MA, SE) lideran en % de retraso, pero "
        "<strong>Río de Janeiro (RJ)</strong> es la prioridad #1 de impacto por combinar alta tasa (~12.1%) con volumen masivo (>12k órdenes)."
        "</div>",
        unsafe_allow_html=True,
    )
    state_agg = (
        filtered.groupby("customer_state", as_index=False)
        .agg(
            orders_count=("order_id", "count"),
            delayed_orders=("is_delayed", "sum"),
            delay_rate_pct=("is_delayed", lambda s: s.mean() * 100),
            p50_days=("actual_delivery_days", "median"),
            p90_days=("actual_delivery_days", lambda s: s.quantile(0.90)),
            gmv_brl=("items_total_price", "sum"),
        )
    )
    state_meaningful = state_agg[state_agg["orders_count"] >= 50].sort_values("delay_rate_pct", ascending=False)

    col_c, col_d = st.columns([1.25, 1])
    with col_c:
        fig_quad = px.scatter(
            state_meaningful,
            x="orders_count",
            y="delay_rate_pct",
            size="gmv_brl",
            color="delay_rate_pct",
            text="customer_state",
            log_x=True,
            color_continuous_scale=["#10B981", "#F59E0B", "#F43F5E"],
            title="Matriz de prioridad: Volumen de órdenes (log) vs. Tasa de retraso (%)",
            labels={
                "orders_count": "Volumen de órdenes (escala log)",
                "delay_rate_pct": "Tasa de retraso (%)",
            },
            custom_data=["delayed_orders", "p50_days", "p90_days", "gmv_brl"],
        )
        fig_quad.update_traces(
            textposition="top center",
            hovertemplate=(
                "<b>Estado: %{text}</b><br>Órdenes: %{x:,}<br>Retraso: %{y:.2f}%<br>"
                "Órdenes retrasadas: %{customdata[0]:,}<br>P50 / P90: %{customdata[1]:.0f}d / %{customdata[2]:.0f}d<br>"
                "GMV: R$ %{customdata[3]:,.0f}<extra></extra>"
            ),
        )
        fig_quad.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False)
        st.plotly_chart(fig_quad, use_container_width=True)

    with col_d:
        top10_states = state_meaningful.head(10).sort_values("delay_rate_pct", ascending=True)
        fig_states = px.bar(
            top10_states,
            x="delay_rate_pct",
            y="customer_state",
            orientation="h",
            text=top10_states["delay_rate_pct"].map(lambda v: f"{v:.1f}%"),
            color="delay_rate_pct",
            color_continuous_scale=["#F59E0B", "#F43F5E"],
            title="Top 10 estados con mayor tasa de retraso",
            labels={"delay_rate_pct": "Tasa de retraso (%)", "customer_state": "Estado"},
        )
        fig_states.update_traces(textposition="outside")
        fig_states.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False, xaxis_range=[0, 26])
        st.plotly_chart(fig_states, use_container_width=True)

with tab3:
    col_e, col_f = st.columns(2)
    with col_e:
        cat_agg = (
            filtered.groupby("primary_category", as_index=False)
            .agg(
                orders_count=("order_id", "count"),
                delayed_gmv=("items_total_price", lambda s: s[filtered.loc[s.index, "is_delayed"]].sum()),
                delay_rate_pct=("is_delayed", lambda s: s.mean() * 100),
            )
            .sort_values("delayed_gmv", ascending=False)
            .head(10)
            .sort_values("delayed_gmv", ascending=True)
        )
        fig_cat = px.bar(
            cat_agg,
            x="delayed_gmv",
            y="primary_category",
            orientation="h",
            text=cat_agg["delayed_gmv"].map(lambda v: f"R$ {v/1000:.1f}k"),
            color="delay_rate_pct",
            color_continuous_scale=["#38BDF8", "#F59E0B", "#F43F5E"],
            title="Top 10 categorías por ingreso (GMV) expuesto a retrasos",
            labels={"delayed_gmv": "GMV retrasado (R$)", "primary_category": "Categoría"},
        )
        fig_cat.update_traces(textposition="outside")
        fig_cat.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False)
        st.plotly_chart(fig_cat, use_container_width=True)

    with col_f:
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
                marker_color="rgba(56, 189, 248, 0.35)",
                yaxis="y",
            )
        )
        fig_trend.add_trace(
            go.Scatter(
                x=trend_df["purchase_month"],
                y=trend_df["delay_rate_pct"],
                name="Tasa de retraso (%)",
                mode="lines+markers",
                line=dict(color="#F43F5E", width=3),
                yaxis="y2",
            )
        )
        fig_trend.update_layout(
            **PLOTLY_LAYOUT,
            title="Evolución mensual: Volumen de órdenes vs. Tasa de retraso (%)",
            yaxis=dict(title="Órdenes", gridcolor="rgba(148, 163, 184, 0.10)"),
            yaxis2=dict(
                title="Retraso (%)",
                overlaying="y",
                side="right",
                showgrid=False,
            ),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig_trend, use_container_width=True)

with tab4:
    sections = [
        ("1. Contexto", "Olist conecta a miles de vendedores con compradores en Brasil; cuando la logística falla, el impacto recae sobre la reputación del marketplace."),
        ("2. Pregunta de negocio", "¿Cuánto impactan los retrasos de entrega en las reseñas de 1 estrella, y en qué estados y categorías conviene actuar primero?"),
        ("3. Datos", "96,470 órdenes entregadas reales (2016–2018) consolidadas desde los 9 CSV públicos de Olist en Kaggle, sanitizadas con DuckDB y validadas con pytest."),
        ("4. Análisis", "Se resolvieron relaciones 1:N con CTEs (items, pagos y deduplicación de reseñas), se calcularon días de retraso vs. fecha estimada, percentiles P50/P90 y exposición de GMV."),
        ("5. Hallazgos", "(1) Las reseñas de 1★ saltan de 6.6% a 53.8% (8.1x) cuando hay retraso. (2) RJ concentra el mayor impacto operativo (1,495 retrasos, 12.1%). (3) Health & Beauty, Watches & Gifts y Bed Bath Table concentran >R$ 264k en GMV retrasado."),
        ("6. Recomendación", "Priorizar acuerdos con transportistas en RJ y rutas hacia el Nordeste (AL/MA), y recalibrar la fecha estimada en categorías de alto GMV para evitar promesas incumplibles."),
        ("7. Aprendizajes", "Sin deduplicar tablas 1:N ni separar tasa vs. volumen, las conclusiones cambian por completo. Próxima iteración: incorporar distancia vendedor-cliente vía geolocalización."),
    ]
    for title, body in sections:
        st.markdown(
            f"""
            <div class="case-card">
                <div class="case-num">{title}</div>
                <div style="margin-top:0.35rem; color:#CBD5E1; line-height:1.5;">{body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
