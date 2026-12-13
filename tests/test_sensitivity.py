import unittest
from app.engine.sensitivity import analyze_portfolio_sensitivity


class TestSensitivityAnalyzer(unittest.TestCase):
    def test_sensitivity_ranking_and_guardrail_lock(self) -> None:
        skus = [
            {"sku_id": "A", "unit_cost": 100, "expected_unit_margin": 30, "vendor_risk_index": 0.1, "var_ratio": 0.1, "guardrail_zone": "GREEN", "min_qty": 2},
            {"sku_id": "B", "unit_cost": 100, "expected_unit_margin": 50, "vendor_risk_index": 0.5, "var_ratio": 0.5, "guardrail_zone": "RED", "min_qty": 1},
        ]
        res = analyze_portfolio_sensitivity(skus, budget=1000.0, allow_red=False)
        self.assertEqual(res["mandatory_floor_cost"], 300.0)
        self.assertEqual(res["discretionary_headroom"], 700.0)
        self.assertEqual(res["recommended_cap_expansion_sku"], "A")


if __name__ == "__main__":
    unittest.main()
