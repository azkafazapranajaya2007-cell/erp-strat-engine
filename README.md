# ERP Strategic Intelligence Engine (`erp-strat-engine`)

**Live Interactive Cockpit:** [https://azkafazapranajaya2007-cell.github.io/erp-strat-engine/](https://azkafazapranajaya2007-cell.github.io/erp-strat-engine/)

[![Architecture diagram of azkafazapranajaya2007-cell/erp-strat-engine](https://gitdiagram.com/azkafazapranajaya2007-cell/erp-strat-engine/diagram.png)](https://gitdiagram.com/azkafazapranajaya2007-cell/erp-strat-engine?utm_source=readme&utm_medium=picture)

**Tier-5 Autonomous Strategic Intelligence & Polyglot Control Tower (`v2.0.0`)** operating above the closed-loop 4-tier ERP ecosystem (`procure-match` -> `margin-pulse` -> `finflow-ledger` -> `erp-command-center`) via zero-dependency multi-objective optimization, 100x Monte Carlo Digital Twin stress-testing, two-way SQLite SHA-256 audit chaining, Go Edge telemetry ingestion, and adaptive floor-price governance.

## Architecture Overview

    +-----------------------------------------------------------------------+
    |               TIER 1–4 TELEMETRY & GO EDGE GATEWAY (:8090)            |
    |  procure-match | margin-pulse | finflow-ledger | edge/gateway.go (Go) |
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
    |  [3] What-If Digital Twin    --->  6M Stress + 100x Monte Carlo Radar |
    |               |                    (Zero-Mutation State Snapshot)     |
    |               v                                                       |
    |  [4] SHA-256 Audit Ledger    --->  Tamper-Evident SQLite + Triggers   |
    +-----------------------------------+-----------------------------------+
                                        |
                                        v
    +-----------------------------------------------------------------------+
    |  Zero-Dependency Control Tower (app/server.py :8080) & Cockpit UI     |
    |  2-Way SQLite Sync <-> erp-command-center | Ctrl+K | Multi-Currency   |
    +-----------------------------------------------------------------------+

## Core Engineering & Polyglot Capabilities (`v2.0.0`)

1. **Multi-Objective Capital Allocation Solver (`app/engine/optimizer.py`)**:
   - Zero-dependency bounded marginal-utility integer solver optimizing cross-SKU working capital allocation under `finflow-ledger` budget ceilings.
   - Penalizes nominal margins by `procure-match` vendor variance risk and `margin-pulse` Profit-at-Risk (VaR), while locking `RED`-zone SKUs unless explicitly overridden by `CONTROLLER`.
2. **What-If Digital Twin & 100x Monte Carlo Stress Radar (`app/engine/digital_twin.py` & `docs/assets/app.js`)**:
   - Executes isolated 6-month stress scenarios (compounding raw material cost inflation, vendor reliability drift, VaR escalation, and crisis budget haircuts) alongside 100-run stochastic Monte Carlo confidence intervals (`P10`, `P50`, `P90`).
3. **Two-Way Cryptographic Audit Ledger & SQL Warehouse (`app/engine/audit_ledger.py` & `sql/schema_and_analytics.sql`)**:
   - Append-only, tamper-evident SHA-256 hash chain (`prev_hash -> entry_hash`) with bidirectional SQLite warehouse synchronization, enforced at the database layer by `BEFORE UPDATE` / `BEFORE DELETE` immutability triggers and BI analytical views (`v_sku_risk_exposure`).
4. **Adaptive Pricing Policy Agent (`app/engine/pricing_agent.py`)**:
   - Computes dynamic, risk-adjusted SKU floor prices (`RAISE_TO_FLOOR`, `CAPPED_STEP_HIKE`, `HOLD_ABOVE_FLOOR`) incorporating a `strictness_score` learned directly from historical `CONTROLLER` approval patterns in the SHA-256 ledger.
5. **Polyglot Edge & Command-Center Live Bridge (`edge/gateway.go` & `app/server.py`)**:
   - **Go Industrial Telemetry Cluster (`edge/gateway.go`)**: Multi-node concurrent worker collecting industrial inflation and vendor drift signals on port `:8090`.
   - **Zero-Dependency Bridge Server (`app/server.py`)**: Serves the executive cockpit on `:8080`, synchronizes sealed blocks with SQLite (`data/erp_warehouse.db`), and dispatches live strategic posture events to `erp-command-center`.

## Verification & Polyglot Coverage

Verified via `./scripts/ops_doctor.sh` and `python3 -m unittest discover -s tests -v`:

| Verification Suite | Target Module | Verification Scope | Status |
| :--- | :--- | :--- | :--- |
| `tests/test_optimizer.py` | `app/engine/optimizer.py` | Risk-adjusted ranking, `RED` guardrail lock, `CONTROLLER` override, infeasible budget handling | `5 / 5 OK` |
| `tests/test_digital_twin.py` | `app/engine/digital_twin.py` | Zero-mutation isolation, multi-month inflation shock, guardrail downgrades & breach detection | `2 / 2 OK` |
| `tests/test_audit_ledger.py` | `app/engine/audit_ledger.py` | Genesis-to-head SHA-256 linking, SQLite payload tampering & sequence deletion detection | `3 / 3 OK` |
| `tests/test_pricing_and_orchestrator.py` | `pricing_agent.py` & `orchestrator.py` | Ledger-driven strictness learning, RBAC commit enforcement, end-to-end closed-loop seal | `4 / 4 OK` |
| `tests/test_server_bridge.py` | `app/server.py` | Two-way SQLite state API, RBAC `403` enforcement, SHA-256 seal & `erp-command-center` bridge | `3 / 3 OK` |
| `scripts/ops_doctor.sh` | `sql/`, `edge/`, `frontend/` | SQLite immutability triggers, Go telemetry vet, modular frontend asset integrity | `PASS` |

## Quickstart

### 1. Polyglot Diagnostics & Full Test Suite (17 Tests)

    ./scripts/ops_doctor.sh
    python3 -m unittest discover -s tests -v

### 2. Zero-Dependency SQLite Warehouse & Command-Center Bridge (`:8080`)

    python3 app/server.py

### 3. Go Industrial Edge Telemetry Gateway (`:8090`, Optional)

    go run edge/gateway.go

### 4. RBAC Governance Roles
- `op-demo-2026` (`OPERATOR`): Authorized to run pricing simulations, capital optimization, 100x Monte Carlo stress tests, and Digital Twin projections (`commit: false`).
- `ctrl-exec-2026` (`CONTROLLER`): Full clearance to override `RED` guardrails, seal executive rationales into the two-way SQLite SHA-256 ledger, and dispatch events to `erp-command-center` (`commit: true`).
