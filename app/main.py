"""
Tier-5 Strategic Intelligence Layer — FastAPI Control Plane (`erp-strat-engine` v1.0.0).

Exposes RBAC-governed REST endpoints for:
- Adaptive floor pricing, working capital allocation & Digital Twin stress-testing
- SHA-256 hash-chained audit ledger inspection & tamper verification
"""

from __future__ import annotations

import os
from typing import Dict, List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.engine.audit_ledger import CryptographicAuditLedger
from app.engine.digital_twin import CrisisShockScenario
from app.engine.optimizer import GuardrailZone, SKUOptimizationInput, SolverWeights
from app.engine.orchestrator import RBACAuthorizationError, Tier5StrategicOrchestrator
from app.engine.pricing_agent import PricingPolicyConfig


API_KEY_REGISTRY: Dict[str, Dict[str, str]] = {
    "op-demo-2026": {"actor_id": "op-demo-2026", "role": "OPERATOR"},
    "ctrl-exec-2026": {"actor_id": "ctrl-exec-2026", "role": "CONTROLLER"},
}

DB_PATH = os.getenv("TIER5_DB_PATH", "data/tier5_audit.db")
ledger = CryptographicAuditLedger(db_path=DB_PATH)

app = FastAPI(
    title="ERP Strat Engine — Tier-5 Strategic Intelligence Layer",
    version="1.0.0",
    description="Autonomous multi-objective capital allocation, Digital Twin stress-testing, SHA-256 audit ledger, and adaptive pricing agent.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def authenticate_actor(x_api_key: Optional[str] = Header(default=None, alias="X-API-Key")) -> Dict[str, str]:
    if not x_api_key or x_api_key not in API_KEY_REGISTRY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key header.",
        )
    return API_KEY_REGISTRY[x_api_key]


class SKUInputPayload(BaseModel):
    sku_id: str
    sku_name: str
    unit_cost: float = Field(gt=0)
    expected_unit_margin: float
    vendor_risk_index: float = Field(ge=0.0, le=1.0)
    var_ratio: float = Field(ge=0.0, le=1.0)
    guardrail_zone: GuardrailZone = GuardrailZone.GREEN
    min_qty: int = Field(default=0, ge=0)
    max_qty: int = Field(default=1000, ge=0)


class WeightsPayload(BaseModel):
    vendor_risk_weight: float = Field(default=0.40, ge=0.0, le=1.0)
    var_risk_weight: float = Field(default=0.50, ge=0.0, le=1.0)
    allow_red_zone_expansion: bool = False


class ScenarioPayload(BaseModel):
    scenario_name: str = "Standard 6M Supply & Volatility Stress"
    horizon_months: int = Field(default=6, ge=1, le=36)
    monthly_cost_shock_pct: float = Field(default=0.025, gt=-0.5)
    monthly_vendor_risk_drift: float = Field(default=0.02, ge=0.0, le=1.0)
    monthly_var_escalation_pct: float = Field(default=0.04, ge=0.0, le=2.0)
    budget_haircut_pct: float = Field(default=0.10, ge=0.0, lt=1.0)


class StrategicCycleRequest(BaseModel):
    budget_ceiling: float = Field(ge=0.0)
    skus: List[SKUInputPayload]
    commit: bool = False
    apply_adaptive_pricing: bool = True
    weights: Optional[WeightsPayload] = None
    stress_scenario: Optional[ScenarioPayload] = None


@app.get("/health")
def health_check() -> Dict[str, object]:
    chain = ledger.verify_chain()
    return {
        "status": "healthy" if chain.is_valid else "degraded_ledger_integrity",
        "service": "erp-strat-engine",
        "version": "1.0.0",
        "ledger_valid": chain.is_valid,
        "ledger_blocks": chain.total_blocks,
        "head_hash": chain.head_hash,
    }


@app.post("/api/v1/tier5/strategic-cycle")
def execute_strategic_cycle(
    req: StrategicCycleRequest,
    actor: Dict[str, str] = Depends(authenticate_actor),
) -> Dict:
    try:
        domain_skus = [
            SKUOptimizationInput(
                sku_id=s.sku_id,
                sku_name=s.sku_name,
                unit_cost=s.unit_cost,
                expected_unit_margin=s.expected_unit_margin,
                vendor_risk_index=s.vendor_risk_index,
                var_ratio=s.var_ratio,
                guardrail_zone=s.guardrail_zone,
                min_qty=s.min_qty,
                max_qty=s.max_qty,
            )
            for s in req.skus
        ]

        weights = (
            SolverWeights(
                vendor_risk_weight=req.weights.vendor_risk_weight,
                var_risk_weight=req.weights.var_risk_weight,
                allow_red_zone_expansion=req.weights.allow_red_zone_expansion,
            )
            if req.weights
            else SolverWeights()
        )

        scenario = (
            CrisisShockScenario(
                scenario_name=req.stress_scenario.scenario_name,
                horizon_months=req.stress_scenario.horizon_months,
                monthly_cost_shock_pct=req.stress_scenario.monthly_cost_shock_pct,
                monthly_vendor_risk_drift=req.stress_scenario.monthly_vendor_risk_drift,
                monthly_var_escalation_pct=req.stress_scenario.monthly_var_escalation_pct,
                budget_haircut_pct=req.stress_scenario.budget_haircut_pct,
            )
            if req.stress_scenario
            else None
        )

        orchestrator = Tier5StrategicOrchestrator(
            ledger=ledger,
            solver_weights=weights,
            pricing_config=PricingPolicyConfig(),
        )
        result = orchestrator.run_strategic_cycle(
            skus=domain_skus,
            budget_ceiling=req.budget_ceiling,
            actor_id=actor["actor_id"],
            actor_role=actor["role"],
            commit=req.commit,
            apply_adaptive_pricing=req.apply_adaptive_pricing,
            stress_scenario=scenario,
        )
        return result.to_dict()

    except RBACAuthorizationError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@app.get("/api/v1/tier5/ledger/blocks")
def list_audit_blocks(
    limit: int = 25,
    actor: Dict[str, str] = Depends(authenticate_actor),
) -> Dict:
    blocks = ledger.get_blocks(limit=limit)
    verification = ledger.verify_chain()
    return {
        "requested_by": actor["role"],
        "verification": verification.to_dict(),
        "blocks": [b.to_dict() for b in blocks],
    }


@app.get("/api/v1/tier5/ledger/verify")
def verify_audit_chain(actor: Dict[str, str] = Depends(authenticate_actor)) -> Dict:
    return ledger.verify_chain().to_dict()
