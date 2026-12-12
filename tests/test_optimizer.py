"""Unit tests for Tier-5 Module 1: Multi-Objective Optimization Solver."""

import unittest
from app.engine.optimizer import (
    GuardrailZone,
    MultiObjectiveAllocationSolver,
    SKUOptimizationInput,
    SolverWeights,
)


class TestTier5MultiObjectiveOptimizer(unittest.TestCase):
    def setUp(self) -> None:
        self.sample_skus = [
            SKUOptimizationInput(
                sku_id="SKU-A",
                sku_name="High-Margin Stable Component",
                unit_cost=100.0,
                expected_unit_margin=40.0,   # 40% nominal margin
                vendor_risk_index=0.10,      # Low vendor variance
                var_ratio=0.15,              # Low Profit-at-Risk
                guardrail_zone=GuardrailZone.GREEN,
                min_qty=2,
                max_qty=10,
            ),
            SKUOptimizationInput(
                sku_id="SKU-B",
                sku_name="High-Margin High-Risk Component",
                unit_cost=100.0,
                expected_unit_margin=45.0,   # Higher nominal margin (45%),
                vendor_risk_index=0.85,      # but severe vendor variance
                var_ratio=0.75,              # and high Profit-at-Risk
                guardrail_zone=GuardrailZone.YELLOW,
                min_qty=1,
                max_qty=10,
            ),
            SKUOptimizationInput(
                sku_id="SKU-C",
                sku_name="Distressed RED-Zone SKU",
                unit_cost=50.0,
                expected_unit_margin=25.0,
                vendor_risk_index=0.20,
                var_ratio=0.20,
                guardrail_zone=GuardrailZone.RED,
                min_qty=2,
                max_qty=10,
            ),
        ]

    def test_risk_adjusted_ranking_prefers_stable_sku_over_nominal_high_margin(self) -> None:
        solver = MultiObjectiveAllocationSolver(
            SolverWeights(vendor_risk_weight=0.5, var_risk_weight=0.5, allow_red_zone_expansion=False)
        )
        # Mandatory floor: SKU-A (2*100=200) + SKU-B (1*100=100) + SKU-C (2*50=100) = 400
        # Remaining budget = 1000 - 400 = 600 -> should go to SKU-A (+6 units -> total 8)
        result = solver.solve(self.sample_skus, budget_ceiling=1000.0)

        self.assertEqual(result.status, "OPTIMAL")
        self.assertEqual(result.total_allocated_capital, 1000.0)
        self.assertEqual(result.unallocated_cash, 0.0)

        by_id = {d.sku_id: d for d in result.allocations}
        self.assertEqual(by_id["SKU-A"].allocated_qty, 8)
        self.assertEqual(by_id["SKU-B"].allocated_qty, 1)
        self.assertEqual(by_id["SKU-C"].allocated_qty, 2)
        self.assertEqual(by_id["SKU-C"].binding_constraint, "GUARDRAIL_RED_LOCKED")

    def test_controller_override_unlocks_red_zone_sku(self) -> None:
        solver = MultiObjectiveAllocationSolver(
            SolverWeights(vendor_risk_weight=0.4, var_risk_weight=0.5, allow_red_zone_expansion=True)
        )
        result = solver.solve(self.sample_skus, budget_ceiling=1000.0)
        by_id = {d.sku_id: d for d in result.allocations}

        # With RED zone unlocked, SKU-C has highest utility per dollar (25*(1-0.08)*(1-0.1)/50 = 0.414)
        self.assertEqual(by_id["SKU-C"].allocated_qty, 10)
        self.assertEqual(by_id["SKU-C"].binding_constraint, "MAX_QTY_BOUND")

    def test_infeasible_budget_when_below_mandatory_minimums(self) -> None:
        solver = MultiObjectiveAllocationSolver()
        # Mandatory floor is 400.0; passing 350.0 must cleanly report INFEASIBLE_BUDGET
        result = solver.solve(self.sample_skus, budget_ceiling=350.0)

        self.assertEqual(result.status, "INFEASIBLE_BUDGET")
        self.assertEqual(result.total_allocated_capital, 0.0)
        self.assertEqual(result.allocations, [])

    def test_negative_margin_sku_receives_no_discretionary_capital(self) -> None:
        loss_sku = SKUOptimizationInput(
            sku_id="SKU-LOSS",
            sku_name="Loss Leader",
            unit_cost=100.0,
            expected_unit_margin=-5.0,
            vendor_risk_index=0.0,
            var_ratio=0.0,
            guardrail_zone=GuardrailZone.GREEN,
            min_qty=0,
            max_qty=50,
        )
        solver = MultiObjectiveAllocationSolver()
        result = solver.solve([loss_sku], budget_ceiling=500.0)

        self.assertEqual(result.allocations[0].allocated_qty, 0)
        self.assertEqual(result.allocations[0].binding_constraint, "NEGATIVE_OR_ZERO_UTILITY")
        self.assertEqual(result.unallocated_cash, 500.0)

    def test_input_validation_rejects_out_of_range_telemetry(self) -> None:
        bad_sku = SKUOptimizationInput(
            sku_id="SKU-BAD",
            sku_name="Invalid Telemetry",
            unit_cost=100.0,
            expected_unit_margin=10.0,
            vendor_risk_index=1.5,  # Invalid > 1.0
            var_ratio=0.1,
            guardrail_zone=GuardrailZone.GREEN,
        )
        solver = MultiObjectiveAllocationSolver()
        with self.assertRaises(ValueError):
            solver.solve([bad_sku], budget_ceiling=500.0)


if __name__ == "__main__":
    unittest.main()
