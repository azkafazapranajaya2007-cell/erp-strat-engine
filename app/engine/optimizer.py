"""
Tier-5 Strategic Intelligence Layer — Module 1: Multi-Objective Optimization Solver.

Zero-dependency deterministic solver for cross-SKU working capital allocation.
Integrates:
- Tier 1 (procure-match): Vendor variance & reliability risk index.
- Tier 2 (margin-pulse): Expected unit margin, Profit-at-Risk (VaR), and guardrail zone.
- Tier 3 (finflow-ledger): Authorized working capital budget ceiling.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
import math
from typing import Dict, List, Optional


class GuardrailZone(str, Enum):
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    RED = "RED"


@dataclass(frozen=True)
class SKUOptimizationInput:
    """Input telemetry for a single SKU aggregated from Tier 1–3."""

    sku_id: str
    sku_name: str
    unit_cost: float
    expected_unit_margin: float
    vendor_risk_index: float  # Normalized [0.0, 1.0] from Tier 1 procure-match
    var_ratio: float          # Profit-at-Risk / Nominal Margin [0.0, 1.0] from Tier 2
    guardrail_zone: GuardrailZone
    min_qty: int = 0
    max_qty: int = 1000

    def validate(self) -> None:
        if self.unit_cost <= 0:
            raise ValueError(f"[{self.sku_id}] unit_cost must be positive, got {self.unit_cost}")
        if not (0.0 <= self.vendor_risk_index <= 1.0):
            raise ValueError(
                f"[{self.sku_id}] vendor_risk_index must be in [0.0, 1.0], got {self.vendor_risk_index}"
            )
        if not (0.0 <= self.var_ratio <= 1.0):
            raise ValueError(
                f"[{self.sku_id}] var_ratio must be in [0.0, 1.0], got {self.var_ratio}"
            )
        if self.min_qty < 0 or self.max_qty < self.min_qty:
            raise ValueError(
                f"[{self.sku_id}] invalid quantity bounds: min={self.min_qty}, max={self.max_qty}"
            )


@dataclass(frozen=True)
class SolverWeights:
    """Risk-aversion policy parameters configurable by CONTROLLER."""

    vendor_risk_weight: float = 0.40
    var_risk_weight: float = 0.50
    allow_red_zone_expansion: bool = False

    def validate(self) -> None:
        if not (0.0 <= self.vendor_risk_weight <= 1.0):
            raise ValueError("vendor_risk_weight must be in [0.0, 1.0]")
        if not (0.0 <= self.var_risk_weight <= 1.0):
            raise ValueError("var_risk_weight must be in [0.0, 1.0]")


@dataclass
class SKUAllocationDecision:
    """Allocation output and diagnostic breakdown for a single SKU."""

    sku_id: str
    sku_name: str
    guardrail_zone: str
    allocated_qty: int
    allocated_capital: float
    expected_total_margin: float
    risk_adjusted_utility_per_dollar: float
    risk_adjusted_total_utility: float
    binding_constraint: str


@dataclass
class OptimizationResult:
    """Portfolio-level optimization result."""

    status: str  # "OPTIMAL" | "FEASIBLE_PARTIAL" | "INFEASIBLE_BUDGET"
    budget_ceiling: float
    total_allocated_capital: float
    unallocated_cash: float
    budget_utilization_pct: float
    total_expected_margin: float
    total_risk_adjusted_utility: float
    weights: Dict[str, float | bool]
    allocations: List[SKUAllocationDecision] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


class MultiObjectiveAllocationSolver:
    """
    Bounded Multi-Objective Marginal-Utility Solver.

    Solves discrete integer capital allocation across SKUs by:
    1. Enforcing mandatory minimum operational commitments (min_qty).
    2. Locking RED-zone SKUs to min_qty unless explicitly overridden by CONTROLLER.
    3. Ranking remaining marginal capacity by Risk-Adjusted Utility per Dollar (U_i).
    4. Greedily allocating discrete integer units until budget ceiling or max_qty bounds bind.
    """

    def __init__(self, weights: Optional[SolverWeights] = None) -> None:
        self.weights = weights or SolverWeights()
        self.weights.validate()

    def compute_unit_utility(self, sku: SKUOptimizationInput) -> float:
        """
        Compute risk-adjusted utility per dollar of working capital:
        U_i = (E[Margin_i] * (1 - w_r * R_vendor) * (1 - w_v * VaR_ratio)) / UnitCost_i
        """
        if sku.expected_unit_margin <= 0:
            return 0.0

        vendor_factor = 1.0 - (self.weights.vendor_risk_weight * sku.vendor_risk_index)
        var_factor = 1.0 - (self.weights.var_risk_weight * sku.var_ratio)
        risk_adjusted_margin = sku.expected_unit_margin * max(0.0, vendor_factor) * max(0.0, var_factor)
        return risk_adjusted_margin / sku.unit_cost

    def solve(
        self,
        skus: List[SKUOptimizationInput],
        budget_ceiling: float,
    ) -> OptimizationResult:
        if budget_ceiling < 0:
            raise ValueError(f"budget_ceiling cannot be negative, got {budget_ceiling}")

        for sku in skus:
            sku.validate()

        if not skus:
            return OptimizationResult(
                status="OPTIMAL",
                budget_ceiling=round(budget_ceiling, 2),
                total_allocated_capital=0.0,
                unallocated_cash=round(budget_ceiling, 2),
                budget_utilization_pct=0.0,
                total_expected_margin=0.0,
                total_risk_adjusted_utility=0.0,
                weights=asdict(self.weights),
                allocations=[],
            )

        # Step 1: Check mandatory minimum floor commitments
        mandatory_cost = sum(sku.min_qty * sku.unit_cost for sku in skus)
        if mandatory_cost > budget_ceiling + 1e-9:
            return OptimizationResult(
                status="INFEASIBLE_BUDGET",
                budget_ceiling=round(budget_ceiling, 2),
                total_allocated_capital=0.0,
                unallocated_cash=round(budget_ceiling, 2),
                budget_utilization_pct=0.0,
                total_expected_margin=0.0,
                total_risk_adjusted_utility=0.0,
                weights=asdict(self.weights),
                allocations=[],
            )

        allocated_qtys: Dict[str, int] = {sku.sku_id: sku.min_qty for sku in skus}
        remaining_budget = budget_ceiling - mandatory_cost

        # Step 2: Score and rank eligible SKUs by marginal risk-adjusted utility per dollar
        scored_skus = []
        for sku in skus:
            u_per_dollar = self.compute_unit_utility(sku)
            scored_skus.append((u_per_dollar, sku))

        # Deterministic tie-breaking: highest utility per dollar, then lowest unit cost, then sku_id
        scored_skus.sort(key=lambda item: (-item[0], item[1].unit_cost, item[1].sku_id))

        # Step 3: Allocate discretionary working capital in discrete integer units
        for u_per_dollar, sku in scored_skus:
            if u_per_dollar <= 0.0:
                continue
            if sku.guardrail_zone == GuardrailZone.RED and not self.weights.allow_red_zone_expansion:
                continue

            headroom_qty = sku.max_qty - allocated_qtys[sku.sku_id]
            if headroom_qty <= 0:
                continue

            affordable_qty = int(math.floor((remaining_budget + 1e-9) / sku.unit_cost))
            add_qty = min(headroom_qty, affordable_qty)
            if add_qty > 0:
                allocated_qtys[sku.sku_id] += add_qty
                remaining_budget -= add_qty * sku.unit_cost

        # Step 4: Compile decision diagnostics & portfolio metrics
        decisions: List[SKUAllocationDecision] = []
        total_capital = 0.0
        total_margin = 0.0
        total_utility = 0.0

        # Preserve original input order for clean tabular rendering
        for sku in skus:
            qty = allocated_qtys[sku.sku_id]
            cap = qty * sku.unit_cost
            margin = qty * sku.expected_unit_margin
            u_per_dollar = self.compute_unit_utility(sku)
            u_total = cap * u_per_dollar

            if sku.guardrail_zone == GuardrailZone.RED and not self.weights.allow_red_zone_expansion:
                constraint = "GUARDRAIL_RED_LOCKED"
            elif u_per_dollar <= 0.0:
                constraint = "NEGATIVE_OR_ZERO_UTILITY"
            elif qty == sku.max_qty:
                constraint = "MAX_QTY_BOUND"
            elif remaining_budget < sku.unit_cost:
                constraint = "BUDGET_CEILING"
            else:
                constraint = "MIN_QTY_ONLY"

            total_capital += cap
            total_margin += margin
            total_utility += u_total

            decisions.append(
                SKUAllocationDecision(
                    sku_id=sku.sku_id,
                    sku_name=sku.sku_name,
                    guardrail_zone=sku.guardrail_zone.value,
                    allocated_qty=qty,
                    allocated_capital=round(cap, 2),
                    expected_total_margin=round(margin, 2),
                    risk_adjusted_utility_per_dollar=round(u_per_dollar, 6),
                    risk_adjusted_total_utility=round(u_total, 4),
                    binding_constraint=constraint,
                )
            )

        utilization = (total_capital / budget_ceiling * 100.0) if budget_ceiling > 0 else 0.0
        status = "OPTIMAL" if remaining_budget < min(s.unit_cost for s in skus) else "FEASIBLE_PARTIAL"

        return OptimizationResult(
            status=status,
            budget_ceiling=round(budget_ceiling, 2),
            total_allocated_capital=round(total_capital, 2),
            unallocated_cash=round(max(0.0, remaining_budget), 2),
            budget_utilization_pct=round(utilization, 2),
            total_expected_margin=round(total_margin, 2),
            total_risk_adjusted_utility=round(total_utility, 4),
            weights=asdict(self.weights),
            allocations=decisions,
        )


def exact_bounded_knapsack_dp(
    items: list,
    remaining_budget: float,
    step: float = 1.0,
) -> list[int]:
    """Exact Bounded-Knapsack Dynamic Programming helper for tight capital ceilings."""
    n = len(items)
    if n == 0 or remaining_budget <= 0:
        return [0] * n
    cap = int(remaining_budget // step)
    dp = [-1e18] * (cap + 1)
    dp[0] = 0.0
    choice = [[0] * (cap + 1) for _ in range(n)]

    for idx, (max_extra, unit_cost, unit_val) in enumerate(items):
        if max_extra <= 0 or unit_val <= 0:
            continue
        w_unit = max(1, int(round(unit_cost / step)))
        new_dp = dp[:]
        for w in range(cap + 1):
            if dp[w] < -1e17:
                continue
            for q in range(1, max_extra + 1):
                nw = w + q * w_unit
                if nw > cap:
                    break
                val = dp[w] + q * unit_val
                if val > new_dp[nw]:
                    new_dp[nw] = val
                    choice[idx][nw] = q
        dp = new_dp

    best_w = max(range(cap + 1), key=lambda w: dp[w])
    alloc = [0] * n
    cur_w = best_w
    for idx in range(n - 1, -1, -1):
        q = choice[idx][cur_w]
        alloc[idx] = q
        if q > 0:
            cur_w -= q * max(1, int(round(items[idx][1] / step)))
    return alloc
