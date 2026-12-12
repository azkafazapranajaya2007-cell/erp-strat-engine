#!/usr/bin/env python3
"""
Zero-dependency CLI Demo for `erp-strat-engine` v1.0.0.
Demonstrates end-to-end Tier-5 closed-loop orchestration across Modules 1–4.
"""

import os
import sys

# Ensure repo root is importable when executed directly
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from app.engine.audit_ledger import CryptographicAuditLedger
from app.engine.digital_twin import CrisisShockScenario
from app.engine.optimizer import GuardrailZone, SKUOptimizationInput
from app.engine.orchestrator import Tier5StrategicOrchestrator


def main() -> None:
    ledger = CryptographicAuditLedger(db_path=":memory:")
    orchestrator = Tier5StrategicOrchestrator(ledger=ledger)

    portfolio_skus = [
        SKUOptimizationInput(
            sku_id="SKU-IND-101",
            sku_name="Industrial PLC Logic Module",
            unit_cost=120.0,
            expected_unit_margin=18.0,  # 15% margin -> below adaptive floor
            vendor_risk_index=0.15,
            var_ratio=0.22,
            guardrail_zone=GuardrailZone.YELLOW,
            min_qty=2,
            max_qty=15,
        ),
        SKUOptimizationInput(
            sku_id="SKU-SNS-204",
            sku_name="Optical Proximity Array",
            unit_cost=60.0,
            expected_unit_margin=30.0,   # 50% margin -> healthy GREEN SKU
            vendor_risk_index=0.08,
            var_ratio=0.12,
            guardrail_zone=GuardrailZone.GREEN,
            min_qty=3,
            max_qty=20,
        ),
        SKUOptimizationInput(
            sku_id="SKU-PWR-309",
            sku_name="High-Load Servo Driver",
            unit_cost=150.0,
            expected_unit_margin=45.0,
            vendor_risk_index=0.65,
            var_ratio=0.72,
            guardrail_zone=GuardrailZone.RED,
            min_qty=1,
            max_qty=10,
        ),
    ]

    stress_scenario = CrisisShockScenario(
        scenario_name="Q1-Q2 Raw Material & Logistics Squeeze",
        horizon_months=6,
        monthly_cost_shock_pct=0.03,
        monthly_vendor_risk_drift=0.025,
        monthly_var_escalation_pct=0.05,
        budget_haircut_pct=0.12,
    )

    print("=" * 72)
    print("ERP STRAT ENGINE v1.0.0 — TIER-5 STRATEGIC INTELLIGENCE DEMO")
    print("=" * 72)

    output = orchestrator.run_strategic_cycle(
        skus=portfolio_skus,
        budget_ceiling=1800.0,
        actor_id="ctrl-exec-2026",
        actor_role="CONTROLLER",
        commit=True,
        apply_adaptive_pricing=True,
        stress_scenario=stress_scenario,
    )

    print(f"\n[1] ADAPTIVE PRICING POLICY (Strictness: {output.pricing_report.controller_strictness_score})")
    for rec in output.pricing_report.recommendations:
        print(
            f"  - {rec.sku_id}: Cost=${rec.unit_cost:.2f} | Current=${rec.current_implied_price:.2f} "
            f"-> Effective=${rec.effective_price:.2f} ({rec.action_required})"
        )

    opt = output.optimization_result
    print(f"\n[2] MULTI-OBJECTIVE CAPITAL ALLOCATION (Status: {opt.status})")
    print(
        f"  Budget: ${opt.budget_ceiling:.2f} | Allocated: ${opt.total_allocated_capital:.2f} "
        f"({opt.budget_utilization_pct}%) | Expected Margin: ${opt.total_expected_margin:.2f}"
    )
    for alloc in opt.allocations:
        print(
            f"  - {alloc.sku_id} [{alloc.guardrail_zone}]: Qty={alloc.allocated_qty} | "
            f"Capital=${alloc.allocated_capital:.2f} | U/$={alloc.risk_adjusted_utility_per_dollar:.4f} "
            f"({alloc.binding_constraint})"
        )

    twin = output.stress_test_report
    print(f"\n[3] DIGITAL TWIN 6-MONTH STRESS TEST ({twin.scenario_name})")
    print(
        f"  Survival Score: {twin.survival_score}/100 | Avg Stressed Margin: ${twin.stressed_avg_monthly_margin:.2f} "
        f"| Margin Erosion: {twin.margin_erosion_pct}% | First Breach Month: {twin.first_infeasible_month}"
    )

    block = output.audit_block
    verification = ledger.verify_chain()
    print(f"\n[4] CRYPTOGRAPHIC AUDIT LEDGER SEAL (Valid: {verification.is_valid})")
    if block:
        print(f"  Block #{block.seq} | Role: {block.actor_role} | Event: {block.event_type}")
        print(f"  Prev Hash : {block.prev_hash[:24]}...")
        print(f"  Entry Hash: {block.entry_hash}")
    print("=" * 72)


if __name__ == "__main__":
    main()
