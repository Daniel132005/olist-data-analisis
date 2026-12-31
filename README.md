# Olist E-Commerce Analytics — Caso de Estudio de Portafolio

Análisis de datos end-to-end sobre el dataset público de **Olist (Brazilian E-Commerce)**, construido con un enfoque de ingeniería de software: SQL analítico con **DuckDB**, manipulación con **pandas**, pruebas automatizadas con **pytest** y visualización interactiva con **Plotly / Streamlit**.

---

## Estructura del Caso de Estudio

### 1. Contexto
> *(Por completar tras explorar los datos)*  
> Breve descripción del escenario del marketplace Olist y el problema operativo/comercial en 1–2 líneas.

### 2. Pregunta de negocio
> *(Por definir con precisión, ej. "¿Qué factor explica en mayor medida las reseñas de 1 estrella: los retrasos logísticos o la categoría de producto, y en qué estados conviene actuar primero?")*

### 3. Datos
- **Fuente:** [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) — **datos reales** anonimizados de órdenes entre 2016 y 2018.
- **Tablas principales:** `orders`, `order_items`, `order_payments`, `order_reviews`, `customers`, `sellers`, `products`, `geolocation`.
- **Volumen:** ~100,000 órdenes.

### 4. Análisis
> *(Pasos aplicados: limpieza, joins relacionales en DuckDB, ingeniería de variables como días de retraso, segmentación por estado/categoría).*

### 5. Hallazgos
> *(Máximo 3 puntos clave respaldados por métricas y gráficos).*
1. ...
2. ...
3. ...

### 6. Recomendación
> *(Acciones concretas propuestas a partir de los resultados).*

### 7. Aprendizajes
> *(Reflexión sobre qué cambió el análisis, limitaciones de los datos y qué mejorarías en una siguiente iteración).*

---

## Estructura del Proyecto

```text
├── app/                # Dashboard interactivo (Streamlit + Plotly)
├── data/
│   ├── raw/            # CSVs originales de Kaggle (ignorados en Git)
│   └── processed/      # Tablas limpias / Parquet (ignorados en Git)
├── sql/                # Consultas SQL analíticas (DuckDB)
├── src/                # Módulos Python reutilizables (carga, limpieza, métricas)
├── tests/              # Tests de calidad de datos y lógica (pytest)
├── requirements.txt
└── README.md
```

## Cómo ejecutarlo localmente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```
