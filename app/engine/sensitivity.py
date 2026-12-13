from typing import Any, Dict, List


def analyze_portfolio_sensitivity(
    skus: List[Dict[str, Any]],
    budget: float,
    weight: float = 0.50,
    allow_red: bool = False,
) -> Dict[str, Any]:
    """Compute shadow-price expansion candidates and maximum shock tolerance."""
    floor_cost = sum(float(s.get("min_qty", 1)) * float(s["unit_cost"]) for s in skus)
    headroom = max(0.0, budget - floor_cost)

    candidates = []
    for s in skus:
        zone = str(s.get("guardrail_zone", "GREEN"))
        cost = float(s["unit_cost"])
        margin = float(s["expected_unit_margin"])
        v_risk = float(s.get("vendor_risk_index", 0.15))
        var_r = float(s.get("var_ratio", 0.20))

        if zone == "RED" and not allow_red:
            adj_utility = 0.0
            status = "LOCKED_BY_GUARDRAIL"
        elif margin <= 0 or cost <= 0:
            adj_utility = 0.0
            status = "NEGATIVE_MARGIN"
        else:
            adj_utility = (
                margin * max(0.0, 1.0 - weight * v_risk) * max(0.0, 1.0 - weight * var_r)
            ) / cost
            status = "ELIGIBLE_EXPANSION"

        max_shock_before_loss = (margin / cost) * 100.0 if cost > 0 else 0.0
        candidates.append({
            "sku_id": s["sku_id"],
            "sku_name": s.get("sku_name", s["sku_id"]),
            "guardrail_zone": zone,
            "risk_adjusted_utility": round(adj_utility, 5),
            "unit_inflation_tolerance_pct": round(max_shock_before_loss, 2),
            "status": status,
        })

    candidates.sort(key=lambda x: x["risk_adjusted_utility"], reverse=True)
    top_expansion = next((c for c in candidates if c["status"] == "ELIGIBLE_EXPANSION"), None)

    return {
        "budget_ceiling": round(budget, 2),
        "mandatory_floor_cost": round(floor_cost, 2),
        "discretionary_headroom": round(headroom, 2),
        "recommended_cap_expansion_sku": top_expansion["sku_id"] if top_expansion else None,
        "sku_sensitivity_ranking": candidates,
    }
