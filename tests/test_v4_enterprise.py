import unittest
from app.engine.pareto_frontier import compute_pareto_frontier
from app.engine.plant_router import route_allocations_to_plants


class TestV4EnterpriseModules(unittest.TestCase):
    def test_pareto_frontier_monotonic_risk_reduction(self) -> None:
        skus = [
            {"sku_id": "A", "unit_cost": 100, "expected_unit_margin": 40, "vendor_risk_index": 0.4, "var_ratio": 0.4, "guardrail_zone": "YELLOW", "min_qty": 1, "max_qty": 10},
            {"sku_id": "B", "unit_cost": 80, "expected_unit_margin": 22, "vendor_risk_index": 0.05, "var_ratio": 0.05, "guardrail_zone": "GREEN", "min_qty": 1, "max_qty": 10},
        ]
        res = compute_pareto_frontier(skus, budget=1000.0, steps=6)
        pts = res["frontier_points"]
        self.assertEqual(len(pts), 6)
        self.assertGreaterEqual(pts[0]["calibrated_margin_usd"], pts[-1]["calibrated_margin_usd"])

    def test_multi_plant_routing_respects_capacity_and_freight(self) -> None:
        allocs = [
            {"sku_id": "SKU-1", "allocated_qty": 20, "risk_adjusted_margin": 600.0},
            {"sku_id": "SKU-2", "allocated_qty": 10, "risk_adjusted_margin": 250.0},
        ]
        res = route_allocations_to_plants(allocs)
        self.assertEqual(res["total_units_routed"], 30)
        self.assertGreater(res["total_freight_cost_usd"], 0)
        self.assertEqual(res["plant_dispatch_plan"][0]["plant_id"], "JKT-NORTH")
        self.assertEqual(res["plant_dispatch_plan"][0]["used_units"], 16)


if __name__ == "__main__":
    unittest.main()
