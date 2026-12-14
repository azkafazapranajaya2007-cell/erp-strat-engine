from typing import Any, Dict, List


def compute_pareto_frontier(
    skus: List[Dict[str, Any]],
    budget: float,
    allow_red: bool = False,
    steps: int = 11,
) -> Dict[str, Any]:
    """Generate a Risk-vs-Return Pareto frontier across risk aversion weights [0.0 .. 1.0]."""
    points = []
    for i in range(steps):
        w = round(i / max(1, steps - 1), 2)
        ranked = []
        floor_cost = 0.0
        for s in skus:
            cost = float(s["unit_cost"])
            margin = float(s["expected_unit_margin"])
            v_risk = float(s.get("vendor_risk_index", 0.15))
            var_r = float(s.get("var_ratio", 0.20))
            zone = str(s.get("guardrail_zone", "GREEN"))
            min_q = int(s.get("min_qty", 1))
            max_q = int(s.get("max_qty", 20))
            floor_cost += min_q * cost
            adj_m = margin * max(0.0, 1.0 - w * v_risk) * max(0.0, 1.0 - w * var_r)
            locked = (zone == "RED" and not allow_red) or adj_m <= 0
            ranked.append({
                "cost": cost,
                "margin": margin,
                "adj_m": adj_m,
                "v_risk": v_risk,
                "var_r": var_r,
                "min_q": min_q,
                "max_q": min_q if locked else max_q,
                "ratio": (adj_m / cost) if (cost > 0 and not locked) else -1.0,
            })

        rem = max(0.0, budget - floor_cost)
        ranked.sort(key=lambda x: x["ratio"], reverse=True)

        tot_cap = 0.0
        tot_adj_margin = 0.0
        weighted_risk_sum = 0.0

        for item in ranked:
            qty = item["min_q"]
            if item["ratio"] > 0 and rem >= item["cost"]:
                add = min(item["max_q"] - qty, int(rem // item["cost"]))
                qty += add
                rem -= add * item["cost"]
            cap = qty * item["cost"]
            tot_cap += cap
            tot_adj_margin += qty * item["adj_m"]
            weighted_risk_sum += cap * ((item["v_risk"] + item["var_r"]) / 2.0)

        avg_risk_pct = round((weighted_risk_sum / tot_cap * 100.0), 2) if tot_cap > 0 else 0.0
        points.append({
            "risk_weight": w,
            "portfolio_risk_pct": avg_risk_pct,
            "calibrated_margin_usd": round(tot_adj_margin, 2),
            "deployed_capital_usd": round(tot_cap, 2),
        })

    return {
        "budget_ceiling": round(budget, 2),
        "frontier_points": points,
    }
