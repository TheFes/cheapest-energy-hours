from datetime import datetime, timezone

import pytest

from .conftest import call_macro, make_price_data

UTC = timezone.utc
DAY = datetime(2024, 1, 2, 0, 0, tzinfo=UTC)
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)


def test_high_percentile_returns_cutoff_in_configured_window():
    data = make_price_data(DAY, 60, list(range(24)))

    result = call_macro(
        now=NOW,
        price_data=data,
        start="04:00",
        end="14:00",
        hours=1,
        price_factor=2,
        mode="percentile_high",
        percentile=0.2,
    )

    assert result == 24


def test_low_percentile_returns_cutoff_in_configured_window():
    data = make_price_data(DAY, 60, list(range(24)))

    result = call_macro(
        now=NOW,
        price_data=data,
        start="04:00",
        end="14:00",
        hours=1,
        mode="percentile_low",
        percentile=0.2,
    )

    assert result == 5


@pytest.mark.parametrize("mode", ["percentile_high", "percentile_low"])
def test_percentile_ignores_hours_when_window_is_shorter(mode):
    data = make_price_data(DAY, 60, list(range(24)))

    result = call_macro(
        now=NOW,
        price_data=data,
        start="12:00",
        end="13:00",
        hours=3,
        mode=mode,
    )

    assert result == 12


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

    assert result["percentile_high"] == 12
    assert result["percentile_low"] == 5


def test_percentile_mode_requires_fraction_between_zero_and_one():
    data = make_price_data(DAY, 60, list(range(24)))

    result = call_macro(
        now=NOW,
        price_data=data,
        hours=1,
        mode="percentile_high",
        percentile=1.1,
    )

    assert "Numeric input between 0 and 1 expected for percentile" in result
