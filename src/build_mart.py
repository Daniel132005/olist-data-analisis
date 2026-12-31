"""Build the sanitized order-level analytical mart in data/processed/orders_mart.parquet."""

from pathlib import Path
import pandas as pd

from src.db import PROCESSED_DATA_DIR, PROJECT_ROOT, RAW_DATA_DIR, get_connection


SQL_FILE = PROJECT_ROOT / "sql" / "build_orders_mart.sql"
MART_OUTPUT_PATH = PROCESSED_DATA_DIR / "orders_mart.parquet"


def build_orders_mart(
    raw_dir: Path = RAW_DATA_DIR,
    output_path: Path = MART_OUTPUT_PATH,
) -> pd.DataFrame:
    """Execute SQL sanitization pipeline with DuckDB and export to Parquet."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    query = SQL_FILE.read_text(encoding="utf-8").replace("__RAW_DIR__", str(raw_dir))

    conn = get_connection()
    df = conn.execute(query).df()
    df.to_parquet(output_path, index=False)
    return df


if __name__ == "__main__":
    mart_df = build_orders_mart()
    delayed_pct = mart_df["is_delayed"].mean() * 100
    avg_score = mart_df["review_score"].mean()
    print(f"Saved {len(mart_df):,} clean delivered orders to {MART_OUTPUT_PATH}")
    print(f"Delayed orders: {delayed_pct:.2f}% | Avg review score: {avg_score:.2f}")
