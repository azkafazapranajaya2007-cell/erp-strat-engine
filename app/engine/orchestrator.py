"""
Tier-5 Strategic Intelligence Layer — Unified Strategic Orchestrator.

Unifies all four Tier-5 engines into a single RBAC-governed closed-loop pipeline:
1. AdaptivePricingPolicyAgent (Module 4): Calibrates SKU floor prices & margins.
2. MultiObjectiveAllocationSolver (Module 1): Optimizes working capital allocation.
3. WhatIfDigitalTwinSimulator (Module 2): Stress-tests the resulting portfolio.
4. CryptographicAuditLedger (Module 3): Seals committed decisions in SHA-256 SQLite WAL.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional

from app.engine.audit_ledger import AuditBlock, CryptographicAuditLedger
from app.engine.digital_twin import (
    CrisisShockScenario,
    DigitalTwinReport,
    WhatIfDigitalTwinSimulator,
)
from app.engine.optimizer import (
    MultiObjectiveAllocationSolver,
    OptimizationResult,
    SKUOptimizationInput,
    SolverWeights,
)
from app.engine.pricing_agent import (
    AdaptivePricingPolicyAgent,
    PricingPolicyConfig,
    PricingPolicyReport,
)


class RBACAuthorizationError(PermissionError):
    """Raised when an OPERATOR attempts to commit state without CONTROLLER privilege."""


@dataclass
class StrategicCycleOutput:
    """Unified output payload of a full Tier-5 strategic cycle."""

    mode: str  # "SIMULATION_ONLY" | "COMMITTED_TO_LEDGER"
    actor_id: str
    actor_role: str
    pricing_report: PricingPolicyReport
    optimization_result: OptimizationResult
    stress_test_report: DigitalTwinReport
    audit_block: Optional[AuditBlock] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class Tier5StrategicOrchestrator:
    """End-to-end orchestrator coordinating Modules 1 through 4."""

    def __init__(
        self,
        ledger: CryptographicAuditLedger,
        solver_weights: Optional[SolverWeights] = None,
        pricing_config: Optional[PricingPolicyConfig] = None,
    ) -> None:
        self.ledger = ledger
        self.weights = solver_weights or SolverWeights()
        self.pricing_agent = AdaptivePricingPolicyAgent(config=pricing_config, ledger=ledger)
        self.solver = MultiObjectiveAllocationSolver(weights=self.weights)
        self.simulator = WhatIfDigitalTwinSimulator(weights=self.weights)

    def run_strategic_cycle(
        self,
        skus: List[SKUOptimizationInput],
        budget_ceiling: float,
        actor_id: str,
        actor_role: str,
        commit: bool = False,
        apply_adaptive_pricing: bool = True,
        stress_scenario: Optional[CrisisShockScenario] = None,
    ) -> StrategicCycleOutput:
        role_upper = actor_role.strip().upper()
        if role_upper not in {"OPERATOR", "CONTROLLER"}:
            raise ValueError(f"Unsupported RBAC role: {actor_role}")

        if commit and role_upper != "CONTROLLER":
            raise RBACAuthorizationError(
                "Only CONTROLLER role is authorized to commit Tier-5 decisions to the audit ledger."
            )

        # Ensure ledger integrity before making strategic decisions
        chain_status = self.ledger.verify_chain()
        if not chain_status.is_valid:
            raise RuntimeError(
                f"Audit ledger integrity check failed at seq={chain_status.corrupted_seq}: "
                f"{chain_status.failure_reason}"
            )

        # Step 1 (Module 4): Adaptive Pricing Policy evaluation
        pricing_report, calibrated_skus = self.pricing_agent.recommend_batch(
            skus=skus,
            apply_policy_to_skus=apply_adaptive_pricing,
        )

        # Step 2 (Module 1): Multi-Objective Working Capital Optimization
        opt_result = self.solver.solve(
            skus=calibrated_skus,
            budget_ceiling=budget_ceiling,
        )

        # Step 3 (Module 2): What-If Digital Twin Stress-Test
        scenario = stress_scenario or CrisisShockScenario(
            scenario_name="Standard 6M Supply & Volatility Stress",
            horizon_months=6,
            monthly_cost_shock_pct=0.025,
            monthly_vendor_risk_drift=0.02,
            monthly_var_escalation_pct=0.04,
            budget_haircut_pct=0.10,
        )
        twin_report = self.simulator.simulate(
            baseline_skus=calibrated_skus,
            baseline_budget_ceiling=budget_ceiling,
            scenario=scenario,
        )

        # Step 4 (Module 3): Cryptographic SHA-256 Ledger Seal (CONTROLLER commit only)
        audit_block: Optional[AuditBlock] = None
        if commit:
            audit_block = self.ledger.append_event(
                actor_id=actor_id,
                actor_role=role_upper,
                event_type="ALLOCATION_COMMITTED",
                payload={
                    "budget_ceiling": opt_result.budget_ceiling,
                    "allocated_capital": opt_result.total_allocated_capital,
                    "expected_margin": opt_result.total_expected_margin,
                    "survival_score": twin_report.survival_score,
                    "skus_repriced": pricing_report.skus_requiring_repricing,
                    "allocations": [
                        {"sku_id": a.sku_id, "qty": a.allocated_qty, "capital": a.allocated_capital}
                        for a in opt_result.allocations
                    ],
                },
            )

        return StrategicCycleOutput(
            mode="COMMITTED_TO_LEDGER" if commit else "SIMULATION_ONLY",
            actor_id=actor_id,
            actor_role=role_upper,
            pricing_report=pricing_report,
            optimization_result=opt_result,
            stress_test_report=twin_report,
            audit_block=audit_block,
        )
