from datetime import datetime, timezone
from typing import Any, Dict


def generate_board_brief(
    sensitivity: Dict[str, Any],
    anomalies: Dict[str, Any],
    cashflow: Dict[str, Any],
) -> Dict[str, Any]:
    """Synthesize cross-engine telemetry into an executive governance brief."""
    ts = datetime.now(timezone.utc).isoformat()
    crit = ", ".join(anomalies.get("critical_skus", [])) or "None"
    rec_sku = sensitivity.get("recommended_cap_expansion_sku") or "N/A"

    memo_md = (
        f"# ERP Strat Engine v3.0.0 — Executive Board Brief\n"
        f"- **Generated (UTC):** {ts}\n"
        f"- **Discretionary Capital Headroom:** ${sensitivity.get('discretionary_headroom', 0):,.2f}\n"
        f"- **Top Capital Expansion Candidate:** `{rec_sku}`\n"
        f"- **Active Risk Anomalies:** {anomalies.get('anomaly_count', 0)} (Critical: `{crit}`)\n"
        f"- **{cashflow.get('horizon_months', 12)}-Month NPV:** ${cashflow.get('npv_usd', 0):,.2f} "
        f"(ROWC: {cashflow.get('rowc_pct', 0)}% | Payback: M{cashflow.get('payback_month') or 'N/A'})\n"
    )
    return {
        "generated_at_utc": ts,
        "version": "3.0.0",
        "headline": f"Expand {rec_sku} while isolating critical risk on {crit}",
        "markdown_memo": memo_md,
        "telemetry": {
            "sensitivity": sensitivity,
            "anomalies": anomalies,
            "cashflow": cashflow,
        },
    }
