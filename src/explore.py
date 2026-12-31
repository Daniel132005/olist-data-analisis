"""Quick CLI profiling of all Olist CSV files using DuckDB."""

from pathlib import Path
import duckdb

from src.db import RAW_DATA_DIR, get_connection


def profile_csvs(raw_dir: Path = RAW_DATA_DIR) -> None:
    """Print row count, schema, and null counts for every CSV in data/raw/."""
    csv_files = sorted(raw_dir.glob("*.csv"))
    if not csv_files:
        print(f"No CSV files found in {raw_dir}")
        return

    conn = get_connection()

    print("=== RESUMEN GENERAL DE TABLAS ===")
    summary_rows = []
    for csv_path in csv_files:
        path_str = str(csv_path)
        row_count = conn.execute(
            f"SELECT COUNT(*) FROM read_csv_auto('{path_str}')"
        ).fetchone()[0]
        cols = conn.execute(
            f"DESCRIBE SELECT * FROM read_csv_auto('{path_str}')"
        ).fetchall()
        summary_rows.append((csv_path.name, row_count, len(cols)))

    for name, rows, ncols in summary_rows:
        print(f"- {name:<42} | {rows:>9,} filas | {ncols:>2} columnas")

    print("\n=== DETALLE POR TABLA (COLUMNAS Y NULOS) ===")
    for csv_path in csv_files:
        path_str = str(csv_path)
        print(f"\n--- {csv_path.name} ---")
        cols = conn.execute(
            f"DESCRIBE SELECT * FROM read_csv_auto('{path_str}')"
        ).fetchall()

        null_exprs = ", ".join(
            f"COUNT(*) - COUNT(\"{col[0]}\") AS \"{col[0]}\"" for col in cols
        )
        null_counts = conn.execute(
            f"SELECT {null_exprs} FROM read_csv_auto('{path_str}')"
        ).fetchone()

        for col_info, nulls in zip(cols, null_counts):
            col_name, col_type = col_info[0], col_info[1]
            print(f"  {col_name:<35} {col_type:<12} nulos: {nulls:,}")


if __name__ == "__main__":
    profile_csvs()
