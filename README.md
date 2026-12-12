# ERP Strategic Intelligence Engine (`erp-strat-engine`)

**Live Interactive Demo:** [https://azkafazapranajaya2007-cell.github.io/erp-strat-engine/](https://azkafazapranajaya2007-cell.github.io/erp-strat-engine/)

[![Architecture diagram of azkafazapranajaya2007-cell/erp-strat-engine](https://gitdiagram.com/azkafazapranajaya2007-cell/erp-strat-engine/diagram.png)](https://gitdiagram.com/azkafazapranajaya2007-cell/erp-strat-engine?utm_source=readme&utm_medium=picture)

**Tier-5 Strategic Intelligence & Autonomous Optimization Layer (`v1.0.0`)** operating above the closed-loop 4-tier ERP ecosystem (`procure-match` -> `margin-pulse` -> `finflow-ledger` -> `erp-command-center`) via zero-dependency multi-objective optimization, isolated Digital Twin stress-testing, SHA-256 cryptographic audit chaining, and adaptive floor-price governance.

## Architecture Overview

    +-----------------------------------------------------------------------+
    |                    TIER 1–4 TELEMETRY & CONTROL PLANE                 |
    |  procure-match (Vendor Risk) | margin-pulse (VaR) | finflow-ledger    |
    +-----------------------------------+-----------------------------------+
                                        |
                                        v
    +-----------------------------------------------------------------------+
    |             TIER-5 STRATEGIC ORCHESTRATOR (app/engine/)               |
    |                                                                       |
    |  [1] Adaptive Pricing Agent  --->  Calibrates SKU Floor Prices        |
    |               |                                                       |
    |               v                                                       |
    |  [2] Multi-Objective Solver  --->  Bounded Marginal-Utility Capital   |
    |               |                    Allocation (GREEN / YELLOW / RED)  |
    |               v                                                       |
    |  [3] What-If Digital Twin    --->  Multi-Month Crisis Stress-Test     |
    |               |                    (Zero-Mutation State Snapshot)     |
    |               v                                                       |
    |  [4] SHA-256 Audit Ledger    --->  Tamper-Evident SQLite WAL Seal     |
    +-----------------------------------+-----------------------------------+
                                        |
                                        v
    +-----------------------------------------------------------------------+
    |  FastAPI Control Plane (/api/v1/tier5/*) & RBAC Governance            |
    |  OPERATOR (Simulation Only)  vs  CONTROLLER (Cryptographic Commit)    |
    +-----------------------------------------------------------------------+

## Core Engineering & Strategic Capabilities (`v1.0.0`)

1. **Multi-Objective Capital Allocation Solver (`app/engine/optimizer.py`)**:
  - Zero-dependency bounded marginal-utility integer solver optimizing cross-SKU working capital allocation under `finflow-ledger` budget ceilings.
  - Penalizes nominal margins by `procure-match` vendor variance risk and `margin-pulse` Profit-at-Risk (VaR), while locking `RED`-zone SKUs unless explicitly overridden by `CONTROLLER`.
2. **What-If Digital Twin & Crisis Stress-Test Simulator (`app/engine/digital_twin.py`)**:
  - Executes isolated multi-month stress scenarios (compounding raw material cost inflation, vendor reliability drift, VaR escalation, and working capital haircuts) on deep-copied state snapshots without mutating production telemetry.
  - Computes portfolio `survival_score`, cumulative margin erosion, and exact liquidity breach horizons (`first_infeasible_month`).
3. **Cryptographic Hash-Chained Audit Ledger (`app/engine/audit_ledger.py`)**:
  - Append-only, tamper-evident SHA-256 hash chain (`prev_hash -> entry_hash`) backed by thread-safe SQLite WAL mode (`PRAGMA journal_mode=WAL`, `threading.RLock()`).
  - End-to-end cryptographic verification (`verify_chain()`) halts strategic execution immediately if historical blocks or RBAC records are altered.
4. **Adaptive Pricing Policy Agent (`app/engine/pricing_agent.py`)**:
  - Computes dynamic, risk-adjusted SKU floor prices (`RAISE_TO_FLOOR`, `CAPPED_STEP_HIKE`, `HOLD_ABOVE_FLOOR`) incorporating a `strictness_score` learned directly from historical `CONTROLLER` approval/rejection patterns in the SHA-256 ledger.

## Verification & Module Coverage

Verified via `python3 -m unittest discover -s tests -v` (zero external runtime dependencies required for core engines):

| Test Suite | Target Module | Verification Scope | Status |
| :--- | :--- | :--- | :--- |
| `tests/test_optimizer.py` | `app/engine/optimizer.py` | Risk-adjusted ranking, `RED` guardrail lock, `CONTROLLER` override, infeasible budget handling | `5 / 5 OK` |
| `tests/test_digital_twin.py` | `app/engine/digital_twin.py` | Zero-mutation isolation, multi-month inflation shock, guardrail downgrades & breach detection | `2 / 2 OK` |
| `tests/test_audit_ledger.py` | `app/engine/audit_ledger.py` | Genesis-to-head SHA-256 linking, SQLite payload tampering & sequence deletion detection | `3 / 3 OK` |
| `tests/test_pricing_and_orchestrator.py` | `pricing_agent.py` & `orchestrator.py` | Ledger-driven strictness learning, RBAC commit enforcement, end-to-end closed-loop seal | `4 / 4 OK` |

## Quickstart

### 1. Zero-Dependency Engine Verification & CLI Demo

    python3 -m unittest discover -s tests -v
    python3 scripts/run_cli_demo.py

### 2. Optional REST API Server (FastAPI)

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn app.main:app --host 0.0.0.0 --port 8005

### 3. RBAC Authentication Headers (`X-API-Key`)
- `op-demo-2026` (`OPERATOR`): Authorized to run pricing simulations, capital optimization, and Digital Twin stress tests (`commit: false`).
- `ctrl-exec-2026` (`CONTROLLER`): Full clearance to commit strategic decisions and seal SHA-256 blocks into the audit ledger (`commit: true`).
