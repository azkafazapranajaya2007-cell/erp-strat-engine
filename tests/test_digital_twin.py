"""Unit tests for Tier-5 Module 2: What-If Digital Twin & Stress-Test Simulator."""

import unittest
from app.engine.digital_twin import CrisisShockScenario, WhatIfDigitalTwinSimulator
from app.engine.optimizer import GuardrailZone, SKUOptimizationInput


class TestTier5DigitalTwinSimulator(unittest.TestCase):
    def setUp(self) -> None:
        self.baseline_skus = [
            SKUOptimizationInput(
                sku_id="SKU-CORE",
                sku_name="Primary Assembly Kit",
                unit_cost=100.0,
                expected_unit_margin=40.0,
                vendor_risk_index=0.10,
                var_ratio=0.20,
                guardrail_zone=GuardrailZone.GREEN,
                min_qty=2,
                max_qty=10,
            ),
            SKUOptimizationInput(
                sku_id="SKU-AUX",
                sku_name="Secondary Sensor Module",
                unit_cost=50.0,
                expected_unit_margin=20.0,
                vendor_risk_index=0.15,
                var_ratio=0.25,
                guardrail_zone=GuardrailZone.GREEN,
                min_qty=2,
                max_qty=10,
            ),
        ]

    def test_simulation_does_not_mutate_baseline_inputs(self) -> None:
        simulator = WhatIfDigitalTwinSimulator()
        scenario = CrisisShockScenario(
            scenario_name="Supply Chain Inflation Shock",
            horizon_months=4,
            monthly_cost_shock_pct=0.05,
            budget_haircut_pct=0.10,
        )
        report = simulator.simulate(self.baseline_skus, baseline_budget_ceiling=1000.0, scenario=scenario)

        self.assertEqual(len(report.timeline), 4)
        # Verify original baseline objects remain completely untouched
        self.assertEqual(self.baseline_skus[0].unit_cost, 100.0)
        self.assertEqual(self.baseline_skus[0].guardrail_zone, GuardrailZone.GREEN)

    def test_severe_cost_inflation_triggers_red_downgrade_and_budget_breach(self) -> None:
        simulator = WhatIfDigitalTwinSimulator()
        extreme_scenario = CrisisShockScenario(
            scenario_name="Hyperinflation & Liquidity Crunch",
            horizon_months=6,
            monthly_cost_shock_pct=0.15,
            monthly_var_escalation_pct=0.25,
            budget_haircut_pct=0.65,  # Cuts budget from 1000 -> 350, right above initial 300 floor
        )
        report = simulator.simulate(self.baseline_skus, baseline_budget_ceiling=1000.0, scenario=extreme_scenario)

        # Because unit costs rise 15%/month, mandatory floor (2*cost1 + 2*cost2) breaches 350 quickly
        self.assertIsNotNone(report.first_infeasible_month)
        self.assertLess(report.survival_score, 60.0)
        self.assertGreater(report.cumulative_margin_erosion, 0.0)


if __name__ == "__main__":
    unittest.main()
