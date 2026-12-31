# Olist E-Commerce Analytics — Caso de Estudio de Portafolio

[![Dashboard en vivo](https://img.shields.io/badge/Dashboard_en_vivo-olistanalyze.streamlit.app-0E4B38?style=for-the-badge&logo=streamlit)](https://olistanalyze.streamlit.app)

Análisis de datos end-to-end sobre el dataset público de **Olist (Brazilian E-Commerce)**, construido con un enfoque de ingeniería de software: SQL analítico con **DuckDB**, manipulación con **pandas**, pruebas automatizadas con **pytest** y visualización interactiva con **Plotly / Streamlit**.

---

## Estructura del Caso de Estudio

### 1. Contexto
Olist es un marketplace brasileño que conecta a miles de vendedores con compradores en todo el país. Cuando la entrega falla frente a la fecha prometida, la satisfacción del cliente y la reputación de la plataforma se ven directamente afectadas.

### 2. Pregunta de negocio
**¿Cuánto impactan los retrasos de entrega en las reseñas de 1 estrella, y en qué estados y categorías conviene actuar primero?**

### 3. Datos
- **Fuente:** [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) — **datos reales** anonimizados de órdenes entre 2016 y 2018.
- **Volumen original:** 9 tablas relacionales (99,441 órdenes, 112,650 ítems, 103,886 pagos, 99,224 reseñas).
- **Tabla analítica sanitizada:** `96,470` órdenes entregadas con fechas válidas y sin duplicados (`data/processed/orders_mart.parquet`).

### 4. Análisis
- **Sanitización y modelado (`sql/build_orders_mart.sql`):** Uso de CTEs en DuckDB para agregar `order_items` y `order_payments` a nivel `order_id`, deduplicar `order_reviews` con `ROW_NUMBER()`, imputar `'unknown'` en 610 productos sin categoría y filtrar órdenes entregadas (`order_status = 'delivered'`).
- **Métricas calculadas (`src/analysis.py`):** Días reales de entrega (`P50` y `P90`), días de retraso frente a la fecha estimada, tasa de reseñas de 1 estrella por severidad de retraso y GMV expuesto por estado y categoría.
- **Calidad de datos (`tests/`):** Suite en `pytest` validando unicidad de `order_id`, montos/tiempos no negativos y consistencia analítica.

### 5. Hallazgos
1. **El retraso multiplica por 8.1x las reseñas de 1 estrella:** Las órdenes entregadas a tiempo (93.34%) tienen solo **6.62%** de reseñas de 1 estrella (score promedio 4.29). En las órdenes retrasadas (6.66%), las reseñas de 1 estrella saltan a **53.77%** (score promedio 2.27), pasando de **25.11%** con 1–3 días de retraso a **69.83%** con más de 7 días.
2. **Tasa vs. Volumen en Geografía:** Estados del Nordeste lideran en tasa de retraso (**AL: 21.41%**, **MA: 17.43%**, **SE: 15.22%**), pero **Río de Janeiro (RJ)** es el foco prioritario de impacto real al combinar una tasa alta (**12.11%**) con un volumen masivo (**12,350 órdenes** y **1,495 retrasos**).
3. **Concentración de riesgo comercial:** Tres categorías concentran más de **R\$ 264,900** en GMV expuesto a retrasos: **Health & Beauty (R\$ 94.3k)**, **Watches & Gifts (R\$ 91.3k)** y **Bed, Bath & Table (R\$ 79.3k)**.

### 6. Recomendación
1. **Intervención logística focalizada en RJ:** Renegociar SLAs o diversificar transportistas en rutas hacia Río de Janeiro, donde reducir la tasa de retraso a la media nacional eliminaría cientos de reseñas de 1 estrella.
2. **Recalibración de promesas de entrega en rutas largas:** Ajustar el algoritmo de fecha estimada para envíos hacia el Nordeste (AL, MA, SE) y en las 3 categorías de mayor GMV expuesto, evitando prometer plazos que hoy superan el P90 real.

### 7. Aprendizajes
- **Cruzar tablas `1:N` sin CTEs distorsiona el negocio:** Agregar `order_items` y `order_payments` antes del `JOIN` fue indispensable para no inflar el GMV.
- **La mediana y el P90 superan al promedio:** En entregas con cola larga, el promedio oculta la experiencia real del peor 10% de clientes.
- **Próxima iteración:** Incorporar la tabla `olist_geolocation_dataset.csv` para medir la distancia exacta entre `seller` y `customer` como predictor de retrasos.

---

## Estructura del Proyecto

```text
├── .streamlit/         # Tema visual del dashboard
├── app/                # Dashboard interactivo (Streamlit + Plotly)
├── data/
│   ├── raw/            # CSVs originales de Kaggle (ignorados en Git)
│   └── processed/      # Tabla limpia Parquet (ignorada en Git)
├── sql/                # Consultas SQL analíticas (DuckDB)
├── src/                # Módulos Python (descarga, mart, análisis, db)
├── tests/              # Tests de calidad de datos y análisis (pytest)
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Cómo ejecutarlo localmente

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements-dev.txt

python -m src.download_data
python -m src.build_mart
pytest -v
streamlit run app/dashboard.py
```
