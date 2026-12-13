import unittest
from app.engine.anomaly_detector import detect_sku_anomalies
from app.engine.cashflow_forecaster import forecast_cashflow_horizon
from app.engine.executive_brief import generate_board_brief
from app.engine.sensitivity import analyze_portfolio_sensitivity


class TestV3CognitiveEngines(unittest.TestCase):
    def setUp(self) -> None:
        self.skus = [
            {"sku_id": "SKU-1", "sku_name": "Sensor", "unit_cost": 60, "expected_unit_margin": 30, "vendor_risk_index": 0.08, "var_ratio": 0.12, "guardrail_zone": "GREEN", "min_qty": 2},
            {"sku_id": "SKU-2", "sku_name": "Servo", "unit_cost": 150, "expected_unit_margin": 45, "vendor_risk_index": 0.72, "var_ratio": 0.75, "guardrail_zone": "RED", "min_qty": 1},
        ]

    def test_anomaly_detector_flags_critical_sku(self) -> None:
        res = detect_sku_anomalies(self.skus)
        self.assertGreaterEqual(res["anomaly_count"], 1)
        self.assertIn("SKU-2", res["critical_skus"])

    def test_cashflow_forecaster_12m_npv_and_payback(self) -> None:
        cf = forecast_cashflow_horizon(deployed_capital=1500.0, monthly_margin=600.0, horizon_months=12)
        self.assertEqual(cf["horizon_months"], 12)
        self.assertEqual(cf["payback_month"], 3)
        self.assertGreater(cf["npv_usd"], 0)
        self.assertGreater(cf["rowc_pct"], 100)

    def test_executive_board_brief_synthesis(self) -> None:
        sens = analyze_portfolio_sensitivity(self.skus, budget=2000.0)
        anom = detect_sku_anomalies(self.skus)
        cf = forecast_cashflow_horizon(deployed_capital=1500.0, monthly_margin=600.0, horizon_months=12)
        brief = generate_board_brief(sens, anom, cf)
        self.assertEqual(brief["version"], "3.0.0")
        self.assertIn("Executive Board Brief", brief["markdown_memo"])


if __name__ == "__main__":
    unittest.main()
