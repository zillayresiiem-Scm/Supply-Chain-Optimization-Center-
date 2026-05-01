"""Unit tests for the optimization module."""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from packages.ml.optimization import (
    economic_order_quantity,
    safety_stock,
    reorder_point,
    days_of_supply,
    inventory_turnover,
    total_cost_of_ownership,
    abc_classification,
)


class TestEOQ:
    def test_basic(self):
        result = economic_order_quantity(1000, 50, 2.0)
        assert result == pytest.approx(223.61, abs=0.1)

    def test_zero_demand_returns_zero(self):
        assert economic_order_quantity(0, 50, 2.0) == 0.0

    def test_zero_ordering_cost_returns_zero(self):
        assert economic_order_quantity(1000, 0, 2.0) == 0.0

    def test_zero_holding_cost_returns_zero(self):
        assert economic_order_quantity(1000, 50, 0) == 0.0


class TestSafetyStock:
    def test_no_variability(self):
        result = safety_stock(10, 0, 7, 0)
        assert result == 0.0

    def test_demand_variability_only(self):
        result = safety_stock(10, 3, 7, 0, 1.65)
        expected = 1.65 * (7**0.5 * 3)
        assert result == pytest.approx(expected, abs=0.1)

    def test_both_variabilities(self):
        result = safety_stock(10, 3, 7, 2, 1.65)
        assert result > 0


class TestReorderPoint:
    def test_no_safety_stock(self):
        result = reorder_point(5, 10, 0)
        assert result == 50.0

    def test_with_safety_stock(self):
        result = reorder_point(5, 10, 20)
        assert result == 70.0


class TestDaysOfSupply:
    def test_normal(self):
        assert days_of_supply(100, 10) == 10.0

    def test_zero_demand_returns_none(self):
        assert days_of_supply(100, 0) is None

    def test_zero_stock(self):
        assert days_of_supply(0, 10) == 0.0


class TestInventoryTurnover:
    def test_basic(self):
        assert inventory_turnover(120000, 10000) == 12.0

    def test_zero_inventory(self):
        assert inventory_turnover(120000, 0) is None


class TestTotalCostOfOwnership:
    def test_basic(self):
        result = total_cost_of_ownership(10, 100, 50, 1200, 0.25)
        assert result["purchase_cost_annual"] == 12000.0
        assert result["total_annual_cost"] > result["purchase_cost_annual"]

    def test_keys_present(self):
        result = total_cost_of_ownership(10, 100, 50, 1200)
        assert "purchase_cost_annual" in result
        assert "ordering_cost_annual" in result
        assert "holding_cost_annual" in result
        assert "total_annual_cost" in result


class TestABCClassification:
    def test_empty(self):
        assert abc_classification([]) == []

    def test_classification(self):
        items = [
            {"item_id": 1, "annual_spend": 80000},
            {"item_id": 2, "annual_spend": 10000},
            {"item_id": 3, "annual_spend": 5000},
            {"item_id": 4, "annual_spend": 3000},
            {"item_id": 5, "annual_spend": 2000},
        ]
        result = abc_classification(items)
        classes = {r["item_id"]: r["abc_class"] for r in result}
        assert classes[1] == "A"
        assert classes[5] == "C"

    def test_zero_spend(self):
        items = [{"item_id": i, "annual_spend": 0} for i in range(5)]
        result = abc_classification(items)
        assert all(r["abc_class"] == "C" for r in result)
