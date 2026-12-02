"""Regression tests for bugs found in the macro review of December 2026."""
from datetime import datetime, timedelta, timezone

import pytest

from .conftest import call_macro, make_price_data

UTC = timezone.utc
DAY = datetime(2024, 1, 2, 0, 0, tzinfo=UTC)
NOW = datetime(2024, 1, 2, 12, 0, tzinfo=UTC)


def hourly(prices, start=DAY):
    return make_price_data(start, 60, prices)


def quarter(prices, start=DAY):
    return make_price_data(start, 15, prices)


class TestPriceValues:
    """Prices which are none or a string crashed the template."""

    def test_none_price_is_skipped(self):
        prices = [0.3] * 5 + [0.1] + [0.3] * 17 + [None]
        assert call_macro(now=NOW, price_data=hourly(prices)) == DAY + timedelta(hours=5)

    def test_none_price_with_price_factor(self):
        prices = [0.3] * 5 + [0.1] + [0.3] * 17 + [None]
        result = call_macro(now=NOW, price_data=hourly(prices), price_factor=2, mode="min")
        assert result == pytest.approx(0.2)

    def test_numeric_strings(self):
        rows = [{"start": r["start"], "value": str(r["value"])} for r in hourly([0.3] * 5 + [0.1] + [0.3] * 18)]
        assert call_macro(now=NOW, price_data=rows, price_factor=1.21, mode="min") == pytest.approx(0.121)

    def test_all_prices_missing(self):
        result = call_macro(now=NOW, price_data=hourly([None] * 24))
        assert isinstance(result, str) and result.startswith("1 error: ")


class TestSplitModes:
    """weighted_average, estimated_costs and extreme_now returned nothing with split=true."""

    prices = [0.3, 0.1] * 24

    @pytest.mark.parametrize(("mode", "expected"), [("weighted_average", 0.1), ("average", 0.1)])
    def test_weighted_average(self, mode, expected):
        assert call_macro(now=NOW, price_data=hourly(self.prices), hours=2, split=True, mode=mode) == pytest.approx(expected)

    def test_estimated_costs(self):
        result = call_macro(now=NOW, price_data=hourly(self.prices), hours=2, split=True, mode="estimated_costs", kwh=2)
        assert result == pytest.approx(0.2)

    def test_estimated_costs_without_kwh(self):
        assert call_macro(now=NOW, price_data=hourly(self.prices), hours=2, split=True, mode="estimated_costs") == "unknown"

    @pytest.mark.parametrize(("now", "expected"), [(NOW, False), (NOW + timedelta(hours=1), True)])
    def test_extreme_now(self, now, expected):
        result = call_macro(now=now, price_data=hourly(self.prices), hours=2, split=True, mode="extreme_now")
        assert result is expected


class TestExtremeNow:
    def test_highest_without_current_price(self):
        """lowest=false compared none with a number when now is before the data."""
        data = hourly([0.3] * 11, start=DAY + timedelta(hours=13))
        assert call_macro(now=NOW, price_data=data, start="13:00", mode="extreme_now", lowest=False) is False

    @pytest.mark.parametrize(("lowest", "now_price", "expected"), [(True, 0.1, True), (True, 0.2, False), (False, 0.5, True), (False, 0.4, False)])
    def test_current_price(self, lowest, now_price, expected):
        prices = [0.3] * 12 + [now_price] + [0.3] * 11
        prices[3], prices[20] = 0.1, 0.5
        assert call_macro(now=NOW, price_data=hourly(prices), mode="extreme_now", lowest=lowest) is expected


class TestWeightPoints:
    def test_invalid_combination_is_reported(self):
        """The check compared the keys with the list itself, so it never reported anything."""
        result = call_macro(now=NOW, price_data=quarter([0.2] * 96), hours=2, no_weight_points=3, weight=[1] * 6)
        assert result == "1 error: Invalid combination of source data points per hour '4' and number of weight points '3'"

    def test_finer_weights_are_still_allowed(self):
        """10 minute weights on 15 minute prices are handled on a common grid."""
        result = call_macro(now=NOW, price_data=quarter([0.2] * 96), no_weight_points=6, weight=[1] * 6)
        assert result == DAY

    def test_coarser_weight_points_without_weight(self):
        """no_weight_points=2 on 15 minute prices selected only half of the hours."""
        prices = [0.3] * 96
        prices[8:16] = [0.1] * 8  # 02:00 - 04:00
        result = call_macro(now=NOW, price_data=quarter(prices), hours=2, no_weight_points=2, mode="all")
        assert result["start"] == "2024-01-02T02:00:00+00:00"
        assert result["end"] == "2024-01-02T04:00:00+00:00"
        assert len(result["list"]) == 8
        assert result["average"] == pytest.approx(0.1)


class TestIncludeToday:
    def test_start_time_tomorrow(self):
        """start='16:00' with include_today=false was moved back to today."""
        result = call_macro(now=NOW, price_data=hourly([0.3] * 48), start="16:00", include_today=False, include_tomorrow=True, mode="all")
        assert result["start"] == "2024-01-03T16:00:00+00:00"

    @pytest.mark.parametrize("now", [NOW, DAY + timedelta(hours=1)])
    def test_period_over_midnight_unchanged(self, now):
        prices = [0.3] * 48
        prices[27] = 0.1  # 03:00 tomorrow
        data = hourly(prices, start=DAY - timedelta(days=1) if now.hour < 12 else DAY)
        for include_tomorrow in (False, True):
            result = call_macro(now=now, price_data=data, start="22:00", end="08:00", include_tomorrow=include_tomorrow)
            expected = (DAY if now.hour < 12 else DAY + timedelta(days=1)) + timedelta(hours=3)
            assert result == expected


def test_debug_default_source_settings():
    result = call_macro(now=NOW, price_data=hourly([0.3] * 24), debug=True)
    assert "source_settings" not in result["non_default_user_input"]
