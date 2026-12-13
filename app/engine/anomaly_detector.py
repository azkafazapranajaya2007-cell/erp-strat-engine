import math
from typing import Any, Dict, List


def detect_sku_anomalies(skus: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Detect statistical risk drift & margin compression anomalies across SKUs."""
    if not skus:
        return {"anomaly_count": 0, "critical_skus": [], "alerts": []}

    risks = [float(s.get("vendor_risk_index", 0.15)) for s in skus]
    vars_ = [float(s.get("var_ratio", 0.20)) for s in skus]
    mean_r = sum(risks) / len(risks)
    std_r = math.sqrt(sum((r - mean_r) ** 2 for r in risks) / len(risks)) or 0.05

    alerts = []
    critical_skus = []

    for s in skus:
        sid = s["sku_id"]
        v_risk = float(s.get("vendor_risk_index", 0.15))
        var_r = float(s.get("var_ratio", 0.20))
        cost = float(s["unit_cost"])
        margin = float(s["expected_unit_margin"])
        margin_pct = (margin / cost * 100.0) if cost > 0 else 0.0

        z_risk = (v_risk - mean_r) / std_r
        composite_severity = round((v_risk * 0.55 + var_r * 0.45) * 100.0, 1)

        if composite_severity >= 55.0 or z_risk >= 1.25:
            severity = "CRITICAL"
            action = "TRIGGER_DUAL_SOURCING_AND_CAP_MAX_QTY"
            critical_skus.append(sid)
        elif composite_severity >= 32.0 or margin_pct < 18.0:
            severity = "WARNING"
            action = "ENFORCE_FLOOR_PRICE_HIKE_AND_BUFFER"
        else:
            severity = "HEALTHY"
            action = "MAINTAIN_AUTONOMOUS_FLOW"

        alerts.append({
            "sku_id": sid,
            "sku_name": s.get("sku_name", sid),
            "severity": severity,
            "composite_risk_score": composite_severity,
            "vendor_z_score": round(z_risk, 2),
            "margin_pct": round(margin_pct, 2),
            "recommended_mitigation": action,
        })

    alerts.sort(key=lambda x: x["composite_risk_score"], reverse=True)
    return {
        "anomaly_count": sum(1 for a in alerts if a["severity"] != "HEALTHY"),
        "critical_skus": critical_skus,
        "alerts": alerts,
    }
