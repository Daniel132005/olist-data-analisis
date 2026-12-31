"""Data quality tests for the sanitized Olist orders mart."""

import pandas as pd
import pytest

from src.build_mart import MART_OUTPUT_PATH, build_orders_mart


@pytest.fixture(scope="module")
def orders_mart() -> pd.DataFrame:
    """Build or load the orders mart once per test module."""
    return build_orders_mart()


def test_mart_not_empty_and_parquet_created(orders_mart: pd.DataFrame) -> None:
    """Mart should contain >90k delivered orders and persist to Parquet."""
    assert MART_OUTPUT_PATH.exists()
    assert len(orders_mart) > 90_000


def test_order_id_is_unique(orders_mart: pd.DataFrame) -> None:
    """Joins must not duplicate order_id rows."""
    assert orders_mart["order_id"].is_unique


def test_no_negative_amounts_or_delivery_days(orders_mart: pd.DataFrame) -> None:
    """Prices, freight, payments, and delivery days must be non-negative."""
    assert (orders_mart["items_total_price"] >= 0).all()
    assert (orders_mart["freight_total_value"] >= 0).all()
    assert (orders_mart["payment_total_value"] >= 0).all()
    assert (orders_mart["actual_delivery_days"] >= 0).all()


def test_review_score_range_and_category_not_null(orders_mart: pd.DataFrame) -> None:
    """Review scores must be 1-5 when present, and primary_category never null."""
    valid_scores = orders_mart["review_score"].dropna()
    assert valid_scores.between(1, 5).all()
    assert orders_mart["primary_category"].notna().all()
