# ERP Strat Engine (`v4.1.0`) — Tier-5 Enterprise Strategic OS

[![Release](https://img.shields.io/badge/release-v4.1.0-10b981?style=flat-square)](https://github.com/azkafazapranajaya2007-cell/erp-strat-engine/releases/tag/v4.1.0)
[![Live Cockpit](https://img.shields.io/badge/Live_Demo-GitHub_Pages-38bdf8?style=flat-square)](https://azkafazapranajaya2007-cell.github.io/erp-strat-engine/)
[![Architecture](https://img.shields.io/badge/Architecture-Polyglot_Python_%2B_Go_%2B_JS-a855f7?style=flat-square)](#system-architecture)
[![Event Bus](https://img.shields.io/badge/Bridge-erp--command--center_Bus-f59e0b?style=flat-square)](#command-center-integration)

**ERP Strat Engine** is a deterministic, polyglot **Enterprise Strategic Intelligence & Capital Allocation Operating System** built for constrained working-capital optimization, multi-horizon liquidity stress testing, and cryptographic decision governance.

> **Live Executive Cockpit:** [https://azkafazapranajaya2007-cell.github.io/erp-strat-engine/](https://azkafazapranajaya2007-cell.github.io/erp-strat-engine/)

---

## Core Capabilities

| Module | Engine | Capability & Quantitative Model |
| :--- | :--- | :--- |
| **MOD 1 — Capital Optimizer** | Bounded-Knapsack DP | Maximizes portfolio contribution margin under hard working-capital ceilings with integer SKU lot constraints and unallocated liquidity buffers. |
| **MOD 2 — What-If Digital Twin** | 6M / 12M Liquidity Simulator | Simulates compound supplier cost inflation, demand shocks (*Normal Ops*, *Supply Shock*, *Stagflation*, *Black Swan*), baseline pinning, and normalized `0–100` survival scoring. |
| **MOD 3 — Cryptographic Audit Ledger** | Tamper-Evident SHA-256 Chain | Seals executive rationale, RBAC role identity, and portfolio allocations into an immutable hash-linked block ledger (`Genesis -> Block #N`). |
| **MOD 4 — Adaptive Pricing Agent** | Elasticity & Guardrail Calibrator | Dynamically recalibrates SKU unit prices against cost inflation while enforcing minimum contribution-margin floors. |
| **MOD 5 — Multi-Plant & Pareto Matrix** | Frontier & Routing Analyzer | Evaluates capital-to-margin Pareto efficiency frontiers and routes SKU production across distributed plant capacities. |

---

## System Architecture

```text
+-----------------------------------------------------------------------------------+
|                        ERP Strat Engine Cockpit (v4.1.0)                          |
|  [Bounded-Knapsack DP]  [6M/12M Digital Twin]  [Adaptive Pricing]  [SHA-256 Seal] |
+-----------------------------------------+-----------------------------------------+
                                          |
                     +--------------------+--------------------+
                     |                                         |
                     v                                         v
   +-----------------------------------+     +-----------------------------------+
   |  Zero-Noise Browser Event Bus     |     |  Optional Edge Warehouse Bridge   |
   |  * BroadcastChannel               |     |  * FastAPI + SQLite WAL           |
   |    ("erp-command-center-bus")     |     |  * Go Edge Telemetry Worker       |
   |  * localStorage Fallback Sync     |     |  * Custom Webhook Ingestion       |
   +-----------------+-----------------+     +-----------------+-----------------+
                     |                                         |
                     +--------------------+--------------------+
                                          |
                                          v
              +-------------------------------------------------------+
              |         erp-command-center (Control Plane)            |
              |   [procure-match]  [margin-pulse]  [finflow-ledger]   |
              +-------------------------------------------------------+
```

---

## Command Center Integration (`strat.ledger.sealed`)

Whenever an authorized role (`CONTROLLER`, `CFO`, `VP_OPS`) triggers **Seal SHA-256**, `erp-strat-engine` dispatches a structured `strat.ledger.sealed` event envelope across:
1. **`BroadcastChannel("erp-command-center-bus")`** for zero-latency cross-tab synchronization with `erp-command-center`.
2. **`localStorage` (`erp_cc_latest_strat_event`)** for persistent cross-session state recovery.
3. **Configurable HTTP Webhook & Edge API** via the **Settings (`⚙`)** modal (`Edge Warehouse API URL` & `Command Center Event Webhook`).

---

## Local Development & Verification

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

---

## Author

**Azka Faza Pranajaya (Az)** — Information Systems, Telkom University Jakarta
