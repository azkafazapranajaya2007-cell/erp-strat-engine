"""
Tier-5 Strategic Intelligence Layer — Module 4: Adaptive Pricing Policy Agent.

Zero-dependency adaptive floor-price recommender that synthesizes:
- Unit cost & target baseline margin
- Tier 1 vendor risk index & Tier 2 Profit-at-Risk (VaR) volatility
- Historical CONTROLLER approval/rejection patterns read from Module 3 (CryptographicAuditLedger)
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional

from app.engine.audit_ledger import CryptographicAuditLedger
from app.engine.optimizer import GuardrailZone, SKUOptimizationInput


@dataclass(frozen=True)
class PricingPolicyConfig:
    """Hyperparameters governing adaptive floor-price buffer calculation."""

    target_base_margin_pct: float = 0.25   # 25% baseline markup over unit cost
    var_buffer_alpha: float = 0.20         # Additional margin buffer per unit VaR ratio
    vendor_buffer_beta: float = 0.12       # Additional margin buffer per unit vendor risk
    controller_strictness_gamma: float = 0.10  # Buffer driven by historical CONTROLLER rejections
    max_step_increase_pct: float = 0.15    # Cap single-cycle price hike to +15%

    def validate(self) -> None:
        if self.target_base_margin_pct < 0:
            raise ValueError("target_base_margin_pct cannot be negative")
        if self.max_step_increase_pct <= 0 or self.max_step_increase_pct > 1.0:
            raise ValueError("max_step_increase_pct must be in (0.0, 1.0]")


@dataclass(frozen=True)
class SKUPricingRecommendation:
    """Floor price recommendation and rationale for a single SKU."""

    sku_id: str
    sku_name: str
    unit_cost: float
    current_implied_price: float
    uncapped_floor_price: float
    recommended_floor_price: float
    effective_price: float
    implied_margin_after_policy: float
    risk_buffer_pct: float
    action_required: str  # "RAISE_TO_FLOOR" | "HOLD_ABOVE_FLOOR" | "CAPPED_STEP_HIKE"


@dataclass
class PricingPolicyReport:
    """Batch pricing policy evaluation across SKUs."""

    controller_strictness_score: float
    historical_decisions_analyzed: int
    skus_requiring_repricing: int
    recommendations: List[SKUPricingRecommendation]

    def to_dict(self) -> Dict:
        return asdict(self)


class AdaptivePricingPolicyAgent:
    """
    Learns risk posture from verified CONTROLLER decisions in the SHA-256 audit ledger
    and computes dynamic floor prices per SKU.
    """

    def __init__(
        self,
        config: Optional[PricingPolicyConfig] = None,
        ledger: Optional[CryptographicAuditLedger] = None,
    ) -> None:
        self.config = config or PricingPolicyConfig()
        self.config.validate()
        self.ledger = ledger

    def infer_controller_strictness(self, lookback_blocks: int = 100) -> tuple[float, int]:
        """
        Inspect verified audit blocks for CONTROLLER governance outcomes.
        Higher rejection / tightening ratio increases strictness score in [0.0, 1.0].
        """
        if self.ledger is None:
            return 0.5, 0

        blocks = self.ledger.get_blocks(limit=lookback_blocks)
        governance_events = [
            b for b in blocks
            if b.actor_role == "CONTROLLER"
            and b.event_type in {
                "ALLOCATION_COMMITTED",
                "ALLOCATION_REJECTED",
                "FLOOR_PRICE_APPROVED",
                "FLOOR_PRICE_REJECTED",
                "GUARDRAIL_OVERRIDE_DENIED",
            }
        ]

        if not governance_events:
            return 0.5, 0

        strict_signals = sum(
            1 for b in governance_events
            if "REJECTED" in b.event_type
            or "DENIED" in b.event_type
            or bool(b.payload.get("tighten_policy", False))
        )
        strictness = round(strict_signals / len(governance_events), 4)
        return strictness, len(governance_events)

    def evaluate_sku(
        self,
        sku: SKUOptimizationInput,
        strictness_score: float,
    ) -> SKUPricingRecommendation:
        sku.validate()
        current_price = round(sku.unit_cost + sku.expected_unit_margin, 4)

        risk_buffer_pct = (
            self.config.var_buffer_alpha * sku.var_ratio
            + self.config.vendor_buffer_beta * sku.vendor_risk_index
            + self.config.controller_strictness_gamma * strictness_score
        )
        if sku.guardrail_zone == GuardrailZone.RED:
            risk_buffer_pct += 0.05  # Extra 5% defensive buffer for RED-zone SKUs

        total_markup = self.config.target_base_margin_pct + risk_buffer_pct
        uncapped_floor = round(sku.unit_cost * (1.0 + total_markup), 4)

        max_allowed_price = round(current_price * (1.0 + self.config.max_step_increase_pct), 4)
        recommended_floor = min(uncapped_floor, max_allowed_price) if current_price > 0 else uncapped_floor

        if current_price >= uncapped_floor:
            effective_price = current_price
            action = "HOLD_ABOVE_FLOOR"
        elif uncapped_floor > max_allowed_price and current_price > 0:
            effective_price = max_allowed_price
            action = "CAPPED_STEP_HIKE"
        else:
            effective_price = recommended_floor
            action = "RAISE_TO_FLOOR"

        new_margin = round(effective_price - sku.unit_cost, 4)

        return SKUPricingRecommendation(
            sku_id=sku.sku_id,
            sku_name=sku.sku_name,
            unit_cost=sku.unit_cost,
            current_implied_price=current_price,
            uncapped_floor_price=uncapped_floor,
            recommended_floor_price=round(recommended_floor, 4),
            effective_price=effective_price,
            implied_margin_after_policy=new_margin,
            risk_buffer_pct=round(risk_buffer_pct * 100.0, 2),
            action_required=action,
        )

    def recommend_batch(
        self,
        skus: List[SKUOptimizationInput],
        apply_policy_to_skus: bool = True,
    ) -> tuple[PricingPolicyReport, List[SKUOptimizationInput]]:
        strictness, analyzed_count = self.infer_controller_strictness()
        recommendations: List[SKUPricingRecommendation] = []
        updated_skus: List[SKUOptimizationInput] = []

        for sku in skus:
            rec = self.evaluate_sku(sku, strictness)
            recommendations.append(rec)

            if apply_policy_to_skus and rec.action_required != "HOLD_ABOVE_FLOOR":
                updated_skus.append(
                    SKUOptimizationInput(
                        sku_id=sku.sku_id,
                        sku_name=sku.sku_name,
                        unit_cost=sku.unit_cost,
                        expected_unit_margin=rec.implied_margin_after_policy,
                        vendor_risk_index=sku.vendor_risk_index,
                        var_ratio=sku.var_ratio,
                        guardrail_zone=sku.guardrail_zone,
                        min_qty=sku.min_qty,
                        max_qty=sku.max_qty,
                    )
                )
            else:
                updated_skus.append(sku)

        repricing_count = sum(1 for r in recommendations if r.action_required != "HOLD_ABOVE_FLOOR")
        report = PricingPolicyReport(
            controller_strictness_score=strictness,
            historical_decisions_analyzed=analyzed_count,
            skus_requiring_repricing=repricing_count,
            recommendations=recommendations,
        )
        return report, updated_skus
