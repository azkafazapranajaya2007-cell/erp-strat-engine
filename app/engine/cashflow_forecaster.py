from typing import Any, Dict, List


def forecast_cashflow_horizon(
    deployed_capital: float,
    monthly_margin: float,
    horizon_months: int = 12,
    inflation_shock_pct: float = 2.5,
    discount_rate_annual: float = 0.08,
) -> Dict[str, Any]:
    """Project multi-period working capital cashflow, NPV, and ROWC."""
    monthly_disc = (1.0 + discount_rate_annual) ** (1.0 / 12.0) - 1.0
    inf_rate = inflation_shock_pct / 100.0

    schedule: List[Dict[str, Any]] = []
    cumulative_cf = -deployed_capital
    npv = -deployed_capital
    payback_month = None

    for m in range(1, horizon_months + 1):
        erosion_factor = max(0.25, (1.0 - inf_rate) ** (m - 1))
        net_inflow = round(monthly_margin * erosion_factor, 2)
        cumulative_cf = round(cumulative_cf + net_inflow, 2)
        discounted = net_inflow / ((1.0 + monthly_disc) ** m)
        npv += discounted

        if payback_month is None and cumulative_cf >= 0:
            payback_month = m

        schedule.append({
            "month": m,
            "net_inflow_usd": net_inflow,
            "cumulative_cashflow_usd": cumulative_cf,
            "discounted_pv_usd": round(discounted, 2),
        })

    total_net_profit = round(sum(x["net_inflow_usd"] for x in schedule), 2)
    rowc_pct = round((total_net_profit / deployed_capital * 100.0), 2) if deployed_capital > 0 else 0.0

    return {
        "horizon_months": horizon_months,
        "initial_capital_usd": round(deployed_capital, 2),
        "total_projected_inflow_usd": total_net_profit,
        "npv_usd": round(npv, 2),
        "rowc_pct": rowc_pct,
        "payback_month": payback_month,
        "schedule": schedule,
    }
