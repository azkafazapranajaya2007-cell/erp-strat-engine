from typing import Any, Dict, List

DEFAULT_PLANTS = [
    {"plant_id": "JKT-NORTH", "name": "Jakarta North Hub", "capacity_units": 16, "freight_per_unit_usd": 1.25, "demand_share": 0.50},
    {"plant_id": "CKR-PLANT", "name": "Cikarang Industrial Plant", "capacity_units": 14, "freight_per_unit_usd": 2.40, "demand_share": 0.30},
    {"plant_id": "SUB-PORT", "name": "Surabaya East Port", "capacity_units": 12, "freight_per_unit_usd": 4.80, "demand_share": 0.20},
]


def route_allocations_to_plants(
    allocations: List[Dict[str, Any]],
    plants: List[Dict[str, Any]] | None = None,
) -> Dict[str, Any]:
    """Route solved SKU quantities across regional plants minimizing freight & respecting capacity."""
    hubs = [dict(p, used_units=0, routed_skus=[], freight_cost_usd=0.0, net_margin_usd=0.0) for p in (plants or DEFAULT_PLANTS)]
    hubs.sort(key=lambda h: h["freight_per_unit_usd"])

    total_routed = 0
    total_freight = 0.0

    for item in allocations:
        qty = int(item.get("allocated_qty", 0))
        if qty <= 0:
            continue
        unit_margin = (float(item.get("risk_adjusted_margin", 0.0)) / qty) if qty > 0 else 0.0
        rem_qty = qty

        for h in hubs:
            if rem_qty <= 0:
                break
            avail = max(0, int(h["capacity_units"]) - h["used_units"])
            if avail <= 0:
                continue
            assigned = min(rem_qty, avail)
            freight = assigned * float(h["freight_per_unit_usd"])
            net_m = assigned * unit_margin - freight

            h["used_units"] += assigned
            h["freight_cost_usd"] = round(h["freight_cost_usd"] + freight, 2)
            h["net_margin_usd"] = round(h["net_margin_usd"] + net_m, 2)
            h["routed_skus"].append({"sku_id": item["sku_id"], "qty": assigned})

            rem_qty -= assigned
            total_routed += assigned
            total_freight += freight

    return {
        "total_units_routed": total_routed,
        "total_freight_cost_usd": round(total_freight, 2),
        "plant_dispatch_plan": hubs,
    }
