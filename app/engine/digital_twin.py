"""
Tier-5 Strategic Intelligence Layer — Module 2: What-If Digital Twin & Stress-Test Simulator.

Zero-mutation multi-month crisis simulator built on top of Module 1 (MultiObjectiveAllocationSolver).
Clones baseline SKU and working capital state in memory to stress-test:
- Raw material cost inflation shocks
- Vendor reliability degradation & lead-time risk drift
- Profit-at-Risk (VaR) volatility spikes
- Working capital budget haircuts from Tier 3 (finflow-ledger)
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional

from app.engine.optimizer import (
    GuardrailZone,
    MultiObjectiveAllocationSolver,
    OptimizationResult,
    SKUOptimizationInput,
    SolverWeights,
)


@dataclass(frozen=True)
class CrisisShockScenario:
    """Parameters defining a multi-month stress-test scenario."""

    scenario_name: str
    horizon_months: int = 6
    monthly_cost_shock_pct: float = 0.03        # e.g. +3% unit cost inflation per month
    monthly_vendor_risk_drift: float = 0.04     # e.g. +0.04 vendor risk index per month
    monthly_var_escalation_pct: float = 0.05    # e.g. +5% relative VaR growth per month
    budget_haircut_pct: float = 0.15            # e.g. -15% working capital ceiling shock
    red_zone_var_threshold: float = 0.65        # Auto-downgrade SKU to RED if VaR ratio >= threshold
    yellow_zone_var_threshold: float = 0.35     # Auto-downgrade SKU to YELLOW if VaR ratio >= threshold

    def validate(self) -> None:
        if not (1 <= self.horizon_months <= 36):
            raise ValueError("horizon_months must be between 1 and 36")
        if self.monthly_cost_shock_pct < -0.50:
            raise ValueError("monthly_cost_shock_pct cannot be less than -50%")
        if not (0.0 <= self.budget_haircut_pct < 1.0):
            raise ValueError("budget_haircut_pct must be in [0.0, 1.0)")
        if not (0.0 < self.yellow_zone_var_threshold < self.red_zone_var_threshold <= 1.0):
            raise ValueError("Invalid guardrail VaR thresholds")


@dataclass
class MonthlyTwinSnapshot:
    """Simulated portfolio state at month t."""

    month: int
    stressed_budget_ceiling: float
    solver_status: str
    allocated_capital: float
    unallocated_cash: float
    expected_margin: float
    risk_adjusted_utility: float
    green_sku_count: int
    yellow_sku_count: int
    red_sku_count: int
    breach_alerts: List[str] = field(default_factory=list)


@dataclass
class DigitalTwinReport:
    """Complete multi-month stress-test diagnostic report."""

    scenario_name: str
    horizon_months: int
    baseline_monthly_margin: float
    stressed_avg_monthly_margin: float
    cumulative_margin_erosion: float
    margin_erosion_pct: float
    first_infeasible_month: Optional[int]
    survival_score: float  # [0.0, 100.0] resilience index
    timeline: List[MonthlyTwinSnapshot] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


class WhatIfDigitalTwinSimulator:
    """
    Isolated Digital Twin engine that executes multi-month stress scenarios
    without mutating production Tier 1–4 state or SQLite files.
    """

    def __init__(self, weights: Optional[SolverWeights] = None) -> None:
        self.solver = MultiObjectiveAllocationSolver(weights=weights)

    @staticmethod
    def _derive_guardrail_zone(
        current_zone: GuardrailZone,
        new_var_ratio: float,
        new_margin: float,
        scenario: CrisisShockScenario,
    ) -> GuardrailZone:
        if new_margin <= 0 or new_var_ratio >= scenario.red_zone_var_threshold:
            return GuardrailZone.RED
        if new_var_ratio >= scenario.yellow_zone_var_threshold or current_zone == GuardrailZone.YELLOW:
            return GuardrailZone.YELLOW
        return GuardrailZone.GREEN

    def simulate(
        self,
        baseline_skus: List[SKUOptimizationInput],
        baseline_budget_ceiling: float,
        scenario: CrisisShockScenario,
    ) -> DigitalTwinReport:
        scenario.validate()

        # Baseline month-0 reference run (unshocked)
        baseline_run: OptimizationResult = self.solver.solve(baseline_skus, baseline_budget_ceiling)
        baseline_margin = baseline_run.total_expected_margin

        # Working copy of SKU states (frozen dataclasses replaced cleanly per step)
        current_skus = list(baseline_skus)
        stressed_budget = round(baseline_budget_ceiling * (1.0 - scenario.budget_haircut_pct), 2)

        timeline: List[MonthlyTwinSnapshot] = []
        first_infeasible: Optional[int] = None
        total_stressed_margin = 0.0

        for month in range(1, scenario.horizon_months + 1):
            next_skus: List[SKUOptimizationInput] = []
            alerts: List[str] = []

            for sku in current_skus:
                # Apply monthly compounding cost inflation while keeping selling price constant
                implied_selling_price = sku.unit_cost + sku.expected_unit_margin
                shocked_cost = round(sku.unit_cost * (1.0 + scenario.monthly_cost_shock_pct), 4)
                shocked_margin = round(implied_selling_price - shocked_cost, 4)

                shocked_vendor_risk = min(1.0, round(sku.vendor_risk_index + scenario.monthly_vendor_risk_drift, 4))
                shocked_var = min(1.0, round(sku.var_ratio * (1.0 + scenario.monthly_var_escalation_pct), 4))

                new_zone = self._derive_guardrail_zone(
                    sku.guardrail_zone, shocked_var, shocked_margin, scenario
                )

                if new_zone == GuardrailZone.RED and sku.guardrail_zone != GuardrailZone.RED:
                    alerts.append(f"Month {month}: {sku.sku_id} downgraded to RED guardrail")
                if shocked_margin <= 0:
                    alerts.append(f"Month {month}: {sku.sku_id} unit margin turned negative ({shocked_margin})")

                next_skus.append(
                    SKUOptimizationInput(
                        sku_id=sku.sku_id,
                        sku_name=sku.sku_name,
                        unit_cost=shocked_cost,
                        expected_unit_margin=shocked_margin,
                        vendor_risk_index=shocked_vendor_risk,
                        var_ratio=shocked_var,
                        guardrail_zone=new_zone,
                        min_qty=sku.min_qty,
                        max_qty=sku.max_qty,
                    )
                )

            current_skus = next_skus
            step_result = self.solver.solve(current_skus, stressed_budget)

            if step_result.status == "INFEASIBLE_BUDGET" and first_infeasible is None:
                first_infeasible = month
                alerts.append(f"CRITICAL: Working capital breach at Month {month}")

            total_stressed_margin += step_result.total_expected_margin

            green_cnt = sum(1 for s in current_skus if s.guardrail_zone == GuardrailZone.GREEN)
            yellow_cnt = sum(1 for s in current_skus if s.guardrail_zone == GuardrailZone.YELLOW)
            red_cnt = sum(1 for s in current_skus if s.guardrail_zone == GuardrailZone.RED)

            timeline.append(
                MonthlyTwinSnapshot(
                    month=month,
                    stressed_budget_ceiling=stressed_budget,
                    solver_status=step_result.status,
                    allocated_capital=step_result.total_allocated_capital,
                    unallocated_cash=step_result.unallocated_cash,
                    expected_margin=step_result.total_expected_margin,
                    risk_adjusted_utility=step_result.total_risk_adjusted_utility,
                    green_sku_count=green_cnt,
                    yellow_sku_count=yellow_cnt,
                    red_sku_count=red_cnt,
                    breach_alerts=alerts,
                )
            )

        avg_stressed_margin = total_stressed_margin / scenario.horizon_months
        cumulative_baseline = baseline_margin * scenario.horizon_months
        cumulative_erosion = max(0.0, cumulative_baseline - total_stressed_margin)
        erosion_pct = (cumulative_erosion / cumulative_baseline * 100.0) if cumulative_baseline > 0 else 0.0

        # Resilience score penalizes infeasible months and cumulative margin erosion
        feasible_months = sum(1 for snap in timeline if snap.solver_status != "INFEASIBLE_BUDGET")
        feasibility_ratio = feasible_months / scenario.horizon_months
        margin_retention_ratio = max(0.0, 1.0 - (erosion_pct / 100.0))
        survival_score = round((0.6 * feasibility_ratio + 0.4 * margin_retention_ratio) * 100.0, 2)

        return DigitalTwinReport(
            scenario_name=scenario.scenario_name,
            horizon_months=scenario.horizon_months,
            baseline_monthly_margin=round(baseline_margin, 2),
            stressed_avg_monthly_margin=round(avg_stressed_margin, 2),
            cumulative_margin_erosion=round(cumulative_erosion, 2),
            margin_erosion_pct=round(erosion_pct, 2),
            first_infeasible_month=first_infeasible,
            survival_score=survival_score,
            timeline=timeline,
        )
