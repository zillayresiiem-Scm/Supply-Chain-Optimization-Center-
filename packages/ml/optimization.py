"""
Inventory optimization module.

Covers: EOQ, safety stock, reorder point, lead-time demand calculations.
"""
from __future__ import annotations

import math
from typing import Optional


def economic_order_quantity(
    annual_demand: float,
    ordering_cost: float,
    holding_cost_per_unit: float,
) -> float:
    """
    Wilson EOQ formula.

    Args:
        annual_demand: Units demanded per year.
        ordering_cost: Cost per purchase order placed ($/order).
        holding_cost_per_unit: Annual holding cost per unit ($/unit/year).

    Returns:
        Optimal order quantity.
    """
    if annual_demand <= 0 or ordering_cost <= 0 or holding_cost_per_unit <= 0:
        return 0.0
    return round(math.sqrt((2 * annual_demand * ordering_cost) / holding_cost_per_unit), 2)


def safety_stock(
    average_daily_demand: float,
    demand_std_dev: float,
    lead_time_days: float,
    lead_time_std_dev: float = 0.0,
    service_level_z: float = 1.65,  # 95% service level
) -> float:
    """
    Safety stock considering demand and lead-time variability.

    Formula: SS = Z * sqrt(LT * σ_d² + d² * σ_LT²)

    Args:
        average_daily_demand: Mean daily demand.
        demand_std_dev: Standard deviation of daily demand.
        lead_time_days: Average lead time in days.
        lead_time_std_dev: Standard deviation of lead time.
        service_level_z: Z-score for desired service level (default 1.65 = 95%).

    Returns:
        Safety stock quantity.
    """
    variance = (
        lead_time_days * demand_std_dev**2
        + average_daily_demand**2 * lead_time_std_dev**2
    )
    return round(service_level_z * math.sqrt(max(0.0, variance)), 2)


def reorder_point(
    average_daily_demand: float,
    lead_time_days: float,
    safety_stock_qty: float = 0.0,
) -> float:
    """
    Reorder point = (average demand during lead time) + safety stock.

    Args:
        average_daily_demand: Mean daily demand.
        lead_time_days: Average lead time in days.
        safety_stock_qty: Safety stock quantity.

    Returns:
        Reorder point quantity.
    """
    return round(average_daily_demand * lead_time_days + safety_stock_qty, 2)


def days_of_supply(
    quantity_on_hand: float,
    average_daily_demand: float,
) -> Optional[float]:
    """
    Calculate days of supply remaining.

    Args:
        quantity_on_hand: Current inventory level.
        average_daily_demand: Mean daily demand.

    Returns:
        Days of supply, or None if demand is zero.
    """
    if average_daily_demand <= 0:
        return None
    return round(quantity_on_hand / average_daily_demand, 1)


def inventory_turnover(
    cost_of_goods_sold: float,
    average_inventory_value: float,
) -> Optional[float]:
    """
    Inventory turnover ratio.

    Args:
        cost_of_goods_sold: Annual COGS.
        average_inventory_value: Average inventory value over the period.

    Returns:
        Turnover ratio, or None if inventory is zero.
    """
    if average_inventory_value <= 0:
        return None
    return round(cost_of_goods_sold / average_inventory_value, 2)


def total_cost_of_ownership(
    unit_cost: float,
    quantity: float,
    ordering_cost: float,
    annual_demand: float,
    holding_rate: float = 0.25,
) -> dict:
    """
    Compute total cost of ownership breakdown.

    Args:
        unit_cost: Cost per unit.
        quantity: Order quantity.
        ordering_cost: Cost to place one order.
        annual_demand: Annual demand units.
        holding_rate: Annual holding cost as fraction of unit cost (default 25%).

    Returns:
        Dict with purchase_cost, ordering_cost_annual, holding_cost_annual, total.
    """
    holding_cost_per_unit = unit_cost * holding_rate
    purchase_cost = unit_cost * annual_demand
    annual_ordering = (annual_demand / quantity) * ordering_cost if quantity > 0 else 0
    annual_holding = (quantity / 2) * holding_cost_per_unit
    total = purchase_cost + annual_ordering + annual_holding
    return {
        "purchase_cost_annual": round(purchase_cost, 2),
        "ordering_cost_annual": round(annual_ordering, 2),
        "holding_cost_annual": round(annual_holding, 2),
        "total_annual_cost": round(total, 2),
    }


def abc_classification(items: list[dict]) -> list[dict]:
    """
    Classify items into A/B/C categories based on annual spend.

    Args:
        items: List of dicts with keys: item_id, annual_spend.

    Returns:
        Items with added 'abc_class' key (A=top 80%, B=next 15%, C=bottom 5%).
    """
    if not items:
        return []
    sorted_items = sorted(items, key=lambda x: x["annual_spend"], reverse=True)
    total = sum(i["annual_spend"] for i in sorted_items)
    if total == 0:
        for item in sorted_items:
            item["abc_class"] = "C"
        return sorted_items
    cumulative = 0.0
    for item in sorted_items:
        cumulative += item["annual_spend"]
        pct = cumulative / total
        if pct <= 0.80:
            item["abc_class"] = "A"
        elif pct <= 0.95:
            item["abc_class"] = "B"
        else:
            item["abc_class"] = "C"
    return sorted_items
