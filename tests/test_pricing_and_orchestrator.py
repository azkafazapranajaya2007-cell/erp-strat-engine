"""Unit & integration tests for Tier-5 Module 4 and Unified Strategic Orchestrator."""

import os
import sqlite3
import tempfile
import unittest

from app.engine.audit_ledger import CryptographicAuditLedger
from app.engine.optimizer import GuardrailZone, SKUOptimizationInput
from app.engine.orchestrator import RBACAuthorizationError, Tier5StrategicOrchestrator
from app.engine.pricing_agent import AdaptivePricingPolicyAgent, PricingPolicyConfig


class TestTier5PricingAndOrchestrator(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "tier5_orch.db")
        self.ledger = CryptographicAuditLedger(db_path=self.db_path)

        self.skus = [
            SKUOptimizationInput(
                sku_id="SKU-01",
                sku_name="Precision Controller Board",
                unit_cost=100.0,
                expected_unit_margin=10.0,  # Only 10% margin -> below 25% target floor
                vendor_risk_index=0.20,
                var_ratio=0.30,
                guardrail_zone=GuardrailZone.YELLOW,
                min_qty=1,
                max_qty=10,
            ),
            SKUOptimizationInput(
                sku_id="SKU-02",
                sku_name="Industrial Sensor Harness",
                unit_cost=50.0,
                expected_unit_margin=25.0,   # 50% margin -> already well above floor
                vendor_risk_index=0.05,
                var_ratio=0.10,
                guardrail_zone=GuardrailZone.GREEN,
                min_qty=2,
                max_qty=12,
            ),
        ]

    def tearDown(self) -> None:
        self.ledger.close()
        self.tmp_dir.cleanup()

    def test_pricing_agent_learns_controller_strictness_from_ledger(self) -> None:
        # Seed ledger with 2 rejections out of 2 governance events -> strictness = 1.0
        self.ledger.append_event("ctrl-exec-2026", "CONTROLLER", "ALLOCATION_REJECTED", {"reason": "high var"})
        self.ledger.append_event("ctrl-exec-2026", "CONTROLLER", "FLOOR_PRICE_REJECTED", {"reason": "thin margin"})

        agent = AdaptivePricingPolicyAgent(config=PricingPolicyConfig(), ledger=self.ledger)
        report, updated_skus = agent.recommend_batch(self.skus, apply_policy_to_skus=True)

        self.assertEqual(report.controller_strictness_score, 1.0)
        self.assertEqual(report.historical_decisions_analyzed, 2)
        self.assertEqual(report.skus_requiring_repricing, 1)

        # SKU-01 should be repriced upward (capped at +15% of 110 = 126.5)
        self.assertEqual(report.recommendations[0].action_required, "CAPPED_STEP_HIKE")
        self.assertEqual(updated_skus[0].expected_unit_margin, 26.5)
        # SKU-02 already has 50% margin -> HOLD_ABOVE_FLOOR
        self.assertEqual(report.recommendations[1].action_required, "HOLD_ABOVE_FLOOR")

    def test_operator_can_simulate_but_cannot_commit_to_ledger(self) -> None:
        orch = Tier5StrategicOrchestrator(ledger=self.ledger)

        sim_out = orch.run_strategic_cycle(
            skus=self.skus,
            budget_ceiling=800.0,
            actor_id="op-demo-2026",
            actor_role="OPERATOR",
            commit=False,
        )
        self.assertEqual(sim_out.mode, "SIMULATION_ONLY")
        self.assertIsNone(sim_out.audit_block)
        self.assertEqual(self.ledger.verify_chain().total_blocks, 0)

        with self.assertRaises(RBACAuthorizationError):
            orch.run_strategic_cycle(
                skus=self.skus,
                budget_ceiling=800.0,
                actor_id="op-demo-2026",
                actor_role="OPERATOR",
                commit=True,
            )

    def test_controller_end_to_end_commit_seals_sha256_block(self) -> None:
        orch = Tier5StrategicOrchestrator(ledger=self.ledger)

        commit_out = orch.run_strategic_cycle(
            skus=self.skus,
            budget_ceiling=800.0,
            actor_id="ctrl-exec-2026",
            actor_role="CONTROLLER",
            commit=True,
        )
        self.assertEqual(commit_out.mode, "COMMITTED_TO_LEDGER")
        self.assertIsNotNone(commit_out.audit_block)
        self.assertEqual(commit_out.audit_block.seq, 1)

        verification = self.ledger.verify_chain()
        self.assertTrue(verification.is_valid)
        self.assertEqual(verification.total_blocks, 1)

    def test_orchestrator_halts_if_ledger_was_tampered(self) -> None:
        orch = Tier5StrategicOrchestrator(ledger=self.ledger)
        orch.run_strategic_cycle(
            skus=self.skus,
            budget_ceiling=800.0,
            actor_id="ctrl-exec-2026",
            actor_role="CONTROLLER",
            commit=True,
        )

        # Corrupt SQLite audit table directly
        conn = sqlite3.connect(self.db_path)
        conn.execute("UPDATE tier5_audit_chain SET actor_role = 'HACKER' WHERE seq = 1;")
        conn.commit()
        conn.close()

        with self.assertRaises(RuntimeError):
            orch.run_strategic_cycle(
                skus=self.skus,
                budget_ceiling=800.0,
                actor_id="ctrl-exec-2026",
                actor_role="CONTROLLER",
                commit=False,
            )


if __name__ == "__main__":
    unittest.main()
