from datetime import datetime, timezone

from .conftest import call_macro, make_price_data

UTC = timezone.utc
DAY = datetime(2024, 1, 2, 0, 0, tzinfo=UTC)
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)


def test_top_percentile_returns_cutoff_in_configured_window():
    data = make_price_data(DAY, 60, list(range(24)))

    result = call_macro(
        now=NOW,
        price_data=data,
        start="04:00",
        end="14:00",
        hours=1,
        price_factor=2,
        mode="top",
        percentile=0.2,
    )

    assert result == 24


def test_bottom_percentile_returns_cutoff_in_configured_window():
    data = make_price_data(DAY, 60, list(range(24)))

    result = call_macro(
        now=NOW,
        price_data=data,
        start="04:00",
        end="14:00",
        hours=1,
        mode="bottom",
        percentile=0.2,
    )

    assert result == 5


def test_all_mode_includes_percentile_cutoffs_by_default():
    data = make_price_data(DAY, 60, list(range(24)))

    result = call_macro(
        now=NOW,
        price_data=data,
        start="04:00",
        end="14:00",
        hours=1,
        mode="all",
    )

    assert result["top"] == 12
    assert result["bottom"] == 5


def test_percentile_mode_requires_fraction_between_zero_and_one():
    data = make_price_data(DAY, 60, list(range(24)))

    result = call_macro(
        now=NOW,
        price_data=data,
        hours=1,
        mode="top",
        percentile=1.1,
    )

    assert "Numeric input between 0 and 1 expected for percentile" in result
