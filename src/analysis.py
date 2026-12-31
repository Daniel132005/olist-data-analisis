"""Analytical queries and aggregations for the Olist E-Commerce case study."""

from pathlib import Path
import pandas as pd

from src.build_mart import MART_OUTPUT_PATH
from src.db import get_connection


def load_mart(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Load the sanitized orders mart from Parquet."""
    return pd.read_parquet(mart_path)


def get_delay_impact_summary(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Compare on-time vs delayed orders across review scores and delivery times."""
    conn = get_connection()
    return conn.execute(
        f"""
        SELECT
            CASE WHEN is_delayed THEN 'Con retraso' ELSE 'A tiempo' END AS delivery_status,
            COUNT(*) AS orders_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS orders_pct,
            ROUND(AVG(review_score), 2) AS avg_review_score,
            ROUND(AVG(CASE WHEN review_score = 1 THEN 100.0 ELSE 0.0 END), 2) AS one_star_pct,
            ROUND(AVG(CASE WHEN review_score <= 2 THEN 100.0 ELSE 0.0 END), 2) AS low_score_pct,
            MEDIAN(actual_delivery_days) AS median_delivery_days,
            QUANTILE_CONT(actual_delivery_days, 0.90) AS p90_delivery_days,
            ROUND(SUM(items_total_price), 2) AS gmv_brl
        FROM read_parquet('{mart_path}')
        WHERE review_score IS NOT NULL
        GROUP BY is_delayed
        ORDER BY is_delayed
        """
    ).df()


def get_delay_severity_buckets(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Break down 1-star review rate by delay severity bucket."""
    conn = get_connection()
    return conn.execute(
        f"""
        WITH bucketed AS (
            SELECT
                CASE
                    WHEN delay_days <= 0 THEN 'A tiempo (<=0d)'
                    WHEN delay_days BETWEEN 1 AND 3 THEN '1-3 dias tarde'
                    WHEN delay_days BETWEEN 4 AND 7 THEN '4-7 dias tarde'
                    ELSE '>7 dias tarde'
                END AS delay_bucket,
                CASE
                    WHEN delay_days <= 0 THEN 1
                    WHEN delay_days BETWEEN 1 AND 3 THEN 2
                    WHEN delay_days BETWEEN 4 AND 7 THEN 3
                    ELSE 4
                END AS bucket_order,
                review_score
            FROM read_parquet('{mart_path}')
            WHERE review_score IS NOT NULL
        )
        SELECT
            delay_bucket,
            COUNT(*) AS orders_count,
            ROUND(AVG(review_score), 2) AS avg_review_score,
            ROUND(AVG(CASE WHEN review_score = 1 THEN 100.0 ELSE 0.0 END), 2) AS one_star_pct
        FROM bucketed
        GROUP BY delay_bucket, bucket_order
        ORDER BY bucket_order
        """
    ).df()


def get_state_performance(
    mart_path: Path = MART_OUTPUT_PATH, min_orders: int = 300
) -> pd.DataFrame:
    """Aggregate delay rate, delivery P50/P90, GMV, and low-score rate by state."""
    conn = get_connection()
    return conn.execute(
        f"""
        SELECT
            customer_state,
            COUNT(*) AS orders_count,
            SUM(CASE WHEN is_delayed THEN 1 ELSE 0 END) AS delayed_orders,
            ROUND(AVG(CASE WHEN is_delayed THEN 100.0 ELSE 0.0 END), 2) AS delay_rate_pct,
            MEDIAN(actual_delivery_days) AS median_delivery_days,
            ROUND(QUANTILE_CONT(actual_delivery_days, 0.90), 1) AS p90_delivery_days,
            ROUND(AVG(review_score), 2) AS avg_review_score,
            ROUND(AVG(CASE WHEN review_score <= 2 THEN 100.0 ELSE 0.0 END), 2) AS low_score_pct,
            ROUND(SUM(items_total_price), 2) AS gmv_brl
        FROM read_parquet('{mart_path}')
        GROUP BY customer_state
        HAVING COUNT(*) >= {min_orders}
        ORDER BY delay_rate_pct DESC
        """
    ).df()


def get_category_exposure(
    mart_path: Path = MART_OUTPUT_PATH, top_n: int = 12
) -> pd.DataFrame:
    """Rank top product categories by delayed GMV exposure."""
    conn = get_connection()
    return conn.execute(
        f"""
        SELECT
            primary_category,
            COUNT(*) AS orders_count,
            ROUND(SUM(items_total_price), 2) AS total_gmv_brl,
            ROUND(SUM(CASE WHEN is_delayed THEN items_total_price ELSE 0.0 END), 2) AS delayed_gmv_brl,
            ROUND(AVG(CASE WHEN is_delayed THEN 100.0 ELSE 0.0 END), 2) AS delay_rate_pct,
            ROUND(AVG(CASE WHEN review_score <= 2 THEN 100.0 ELSE 0.0 END), 2) AS low_score_pct
        FROM read_parquet('{mart_path}')
        GROUP BY primary_category
        HAVING COUNT(*) >= 200
        ORDER BY delayed_gmv_brl DESC
        LIMIT {top_n}
        """
    ).df()


def get_monthly_trend(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Compute monthly order volume, delay rate, and average review score."""
    conn = get_connection()
    return conn.execute(
        f"""
        SELECT
            purchase_month,
            COUNT(*) AS orders_count,
            ROUND(AVG(CASE WHEN is_delayed THEN 100.0 ELSE 0.0 END), 2) AS delay_rate_pct,
            ROUND(AVG(review_score), 2) AS avg_review_score,
            ROUND(SUM(items_total_price), 2) AS gmv_brl
        FROM read_parquet('{mart_path}')
        WHERE purchase_month >= TIMESTAMP '2017-01-01'
        GROUP BY purchase_month
        ORDER BY purchase_month
        """
    ).df()


if __name__ == "__main__":
    print("=== IMPACTO DEL RETRASO ===")
    print(get_delay_impact_summary().to_string(index=False))
    print("\n=== SEVERIDAD DEL RETRASO ===")
    print(get_delay_severity_buckets().to_string(index=False))
    print("\n=== TOP ESTADOS POR TASA DE RETRASO (>=300 ordenes) ===")
    print(get_state_performance().head(10).to_string(index=False))
    print("\n=== TOP CATEGORIAS POR GMV EXPUESTO A RETRASOS ===")
    print(get_category_exposure(top_n=8).to_string(index=False))
