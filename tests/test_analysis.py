"""Tests for analytical queries in src/analysis.py."""

from src.analysis import (
    get_category_exposure,
    get_delay_impact_summary,
    get_delay_severity_buckets,
    get_monthly_trend,
    get_state_performance,
)


def test_delay_impact_summary_has_two_groups() -> None:
    """Delay impact summary should compare on-time vs delayed orders."""
    df = get_delay_impact_summary()
    assert len(df) == 2
    assert set(df["delivery_status"]) == {"A tiempo", "Con retraso"}


def test_delay_severity_buckets_ordered_and_monotonic() -> None:
    """1-star review rate should increase with delay severity."""
    df = get_delay_severity_buckets()
    assert len(df) == 4
    assert df["one_star_pct"].is_monotonic_increasing


def test_state_and_category_and_trend_non_empty() -> None:
    """State, category, and monthly trend tables should return rows."""
    assert not get_state_performance().empty
    assert not get_category_exposure().empty
    assert not get_monthly_trend().empty
