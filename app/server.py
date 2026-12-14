import hashlib
import json
import os
import sqlite3
import urllib.request
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict
from app.engine.sensitivity import analyze_portfolio_sensitivity
from app.engine.anomaly_detector import detect_sku_anomalies
from app.engine.cashflow_forecaster import forecast_cashflow_horizon
from app.engine.executive_brief import generate_board_brief
from app.engine.pareto_frontier import compute_pareto_frontier
from app.engine.plant_router import route_allocations_to_plants
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent.parent
SQL_SCHEMA_PATH = BASE_DIR / "sql" / "schema_and_analytics.sql"
DB_PATH = BASE_DIR / "data" / "erp_warehouse.db"
FRONTEND_DIR = BASE_DIR / "frontend"

GO_EDGE_URL = os.getenv("GO_EDGE_URL", "http://localhost:8090/telemetry/stream")
COMMAND_CENTER_WEBHOOK = os.getenv("COMMAND_CENTER_WEBHOOK", "http://localhost:8000/api/v1/strat-bridge")
GENESIS_HASH = "0" * 64
CONTROLLER_PASSCODE = os.getenv("CONTROLLER_PASSCODE", "STRAT-EXEC-2026")


def get_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    return conn


def init_db() -> None:
    conn = get_db()
    try:
        schema_sql = SQL_SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema_sql)
        conn.commit()
    finally:
        conn.close()


def dispatch_to_command_center(bridge_packet: Dict[str, Any]) -> str:
    """Push strategic decision event to erp-command-center control plane if reachable."""
    try:
        req = urllib.request.Request(
            COMMAND_CENTER_WEBHOOK,
            data=json.dumps(bridge_packet).encode("utf-8"),
            headers={"Content-Type": "application/json", "X-Source-Engine": "erp-strat-engine-v4.0.0"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=1.2) as resp:
            return f"DELIVERED_HTTP_{resp.status}"
    except Exception:
        return "QUEUED_FOR_PULL_BRIDGE"


def seal_ledger_entry(role: str, human_rationale: str, payload: Dict[str, Any], auth_token: str = CONTROLLER_PASSCODE) -> Dict[str, Any]:
    if role != "CONTROLLER":
        raise PermissionError("RBAC DENIED: Only CONTROLLER can seal SHA-256 blocks.")
    if auth_token != CONTROLLER_PASSCODE:
        raise PermissionError("AUTH FAILED: Invalid CONTROLLER cryptographic passcode.")
    if not human_rationale or not human_rationale.strip():
        raise ValueError("human_rationale is required.")

    conn = get_db()
    try:
        last = conn.execute(
            "SELECT seq_id, entry_hash_sha256 FROM strategic_audit_ledger ORDER BY seq_id DESC LIMIT 1"
        ).fetchone()
        next_seq = (last["seq_id"] + 1) if last else 1
        prev_hash = last["entry_hash_sha256"] if last else GENESIS_HASH
        ts_utc = datetime.now(timezone.utc).isoformat()
        payload_str = json.dumps(payload, separators=(",", ":"), sort_keys=True)

        raw_material = f"{next_seq}|{ts_utc}|{role}|{human_rationale.strip()}|{payload_str}|{prev_hash}"
        entry_hash = hashlib.sha256(raw_material.encode("utf-8")).hexdigest()

        conn.execute(
            """
            INSERT INTO strategic_audit_ledger
                (seq_id, committed_at_utc, actor_role, human_rationale, payload_json, prev_hash_sha256, entry_hash_sha256)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (next_seq, ts_utc, role, human_rationale.strip(), payload_str, prev_hash, entry_hash),
        )
        conn.commit()

        bridge_packet = {
            "source": "erp-strat-engine",
            "version": "4.0.0",
            "event_type": "STRATEGIC_ALLOCATION_SEALED",
            "seq_id": next_seq,
            "timestamp_utc": ts_utc,
            "actor_role": role,
            "human_rationale": human_rationale.strip(),
            "metrics": payload,
            "sha256_proof": entry_hash,
        }
        bridge_status = dispatch_to_command_center(bridge_packet)

        return {
            "seq_id": next_seq,
            "committed_at_utc": ts_utc,
            "prev_hash_sha256": prev_hash,
            "entry_hash_sha256": entry_hash,
            "command_center_bridge_status": bridge_status,
        }
    finally:
        conn.close()


class ControlTowerHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def _send_json(self, status: int, data: Any) -> None:
        raw = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self) -> None:
        self._send_json(HTTPStatus.NO_CONTENT, {})

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/v1/health":
            self._send_json(HTTPStatus.OK, {
                "status": "OK",
                "version": "4.0.0",
                "runtime": "python-stdlib-zero-deps",
                "sqlite_warehouse": DB_PATH.name,
                "command_center_bridge": "/api/v1/command-center/bridge",
            })
            return

        if path == "/api/v1/state":
            conn = get_db()
            try:
                skus = [dict(r) for r in conn.execute("SELECT * FROM sku_master ORDER BY sku_id").fetchall()]
                ledger = [dict(r) for r in conn.execute("SELECT * FROM strategic_audit_ledger ORDER BY seq_id ASC").fetchall()]
                exposure = [dict(r) for r in conn.execute("SELECT * FROM v_sku_risk_exposure").fetchall()]
                self._send_json(HTTPStatus.OK, {"skus": skus, "ledger": ledger, "risk_exposure_view": exposure})
            finally:
                conn.close()
            return

        if path == "/api/v1/command-center/bridge":
            conn = get_db()
            try:
                latest = conn.execute("SELECT * FROM strategic_audit_ledger ORDER BY seq_id DESC LIMIT 1").fetchone()
                exposure = [dict(r) for r in conn.execute("SELECT * FROM v_sku_risk_exposure").fetchall()]
                self._send_json(HTTPStatus.OK, {
                    "bridge_protocol": "ERP-STRAT-CC-v1",
                    "status": "ACTIVE",
                    "latest_sealed_decision": dict(latest) if latest else None,
                    "sku_risk_exposure": exposure,
                })
            finally:
                conn.close()
            return

        if path == "/api/v1/v4/frontier":
            conn = get_db()
            try:
                skus = [
                    {
                        "sku_id": r["sku_id"],
                        "sku_name": r["sku_name"],
                        "unit_cost": r["unit_cost_usd"],
                        "expected_unit_margin": r["expected_margin_usd"],
                        "vendor_risk_index": r["vendor_risk_index"],
                        "var_ratio": r["var_ratio"],
                        "guardrail_zone": r["guardrail_zone"],
                        "min_qty": r["min_qty"],
                        "max_qty": r["max_qty"],
                    }
                    for r in conn.execute("SELECT * FROM sku_master").fetchall()
                ]
                frontier = compute_pareto_frontier(skus, budget=2000.0)
                sample_allocs = [{"sku_id": s["sku_id"], "allocated_qty": s["min_qty"] + 2, "risk_adjusted_margin": s["expected_unit_margin"] * 2} for s in skus]
                routing = route_allocations_to_plants(sample_allocs)
                self._send_json(HTTPStatus.OK, {"version": "4.0.0", "pareto": frontier, "multi_plant_routing": routing})
            finally:
                conn.close()
            return

        if path == "/api/v1/cognitive/brief":
            conn = get_db()
            try:
                skus = [
                    {
                        "sku_id": r["sku_id"],
                        "sku_name": r["sku_name"],
                        "unit_cost": r["unit_cost_usd"],
                        "expected_unit_margin": r["expected_margin_usd"],
                        "vendor_risk_index": r["vendor_risk_index"],
                        "var_ratio": r["var_ratio"],
                        "guardrail_zone": r["guardrail_zone"],
                        "min_qty": r["min_qty"],
                        "max_qty": r["max_qty"],
                    }
                    for r in conn.execute("SELECT * FROM sku_master").fetchall()
                ]
                sens = analyze_portfolio_sensitivity(skus, budget=2000.0)
                anom = detect_sku_anomalies(skus)
                cf = forecast_cashflow_horizon(deployed_capital=1970.0, monthly_margin=898.56, horizon_months=12)
                self._send_json(HTTPStatus.OK, generate_board_brief(sens, anom, cf))
            finally:
                conn.close()
            return

        if path == "/api/v1/sensitivity":
            conn = get_db()
            try:
                skus = [
                    {
                        "sku_id": r["sku_id"],
                        "sku_name": r["sku_name"],
                        "unit_cost": r["unit_cost_usd"],
                        "expected_unit_margin": r["expected_margin_usd"],
                        "vendor_risk_index": r["vendor_risk_index"],
                        "var_ratio": r["var_ratio"],
                        "guardrail_zone": r["guardrail_zone"],
                        "min_qty": r["min_qty"],
                        "max_qty": r["max_qty"],
                    }
                    for r in conn.execute("SELECT * FROM sku_master").fetchall()
                ]
                self._send_json(HTTPStatus.OK, analyze_portfolio_sensitivity(skus, budget=2000.0))
            finally:
                conn.close()
            return

        if path == "/api/v1/edge/pull":
            try:
                with urllib.request.urlopen(GO_EDGE_URL, timeout=1.2) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    data["bridge_via"] = "Python-SQLite-ControlTower"
                    self._send_json(HTTPStatus.OK, data)
            except Exception as exc:
                self._send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"detail": f"Go Edge Gateway unreachable: {exc}"})
            return

        super().do_GET()

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/v1/reset":
            try:
                if DB_PATH.exists():
                    DB_PATH.unlink()
                init_db()
                self._send_json(HTTPStatus.OK, {"status": "WAREHOUSE_RESET"})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"detail": str(exc)})
            return

        if path == "/api/v1/skus/sync":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                skus = body.get("skus", [])
                conn = get_db()
                try:
                    conn.execute("DELETE FROM sku_master")
                    for s in skus:
                        conn.execute(
                            """
                            INSERT INTO sku_master
                                (sku_id, sku_name, unit_cost_usd, expected_margin_usd, vendor_risk_index, var_ratio, guardrail_zone, min_qty, max_qty)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                s["sku_id"], s["sku_name"], float(s["unit_cost"]), float(s["expected_unit_margin"]),
                                float(s["vendor_risk_index"]), float(s["var_ratio"]), s["guardrail_zone"],
                                int(s.get("min_qty", 1)), int(s.get("max_qty", 15))
                            ),
                        )
                    conn.commit()
                finally:
                    conn.close()
                self._send_json(HTTPStatus.OK, {"status": "SYNCED", "count": len(skus)})
            except Exception as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"detail": str(exc)})
            return

        if path != "/api/v1/ledger/seal":
            self._send_json(HTTPStatus.NOT_FOUND, {"detail": "Not Found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            res = seal_ledger_entry(
                role=str(body.get("role", "")),
                human_rationale=str(body.get("human_rationale", "")),
                payload=dict(body.get("payload", {})),
                auth_token=str(body.get("auth_token", CONTROLLER_PASSCODE)),
            )
            self._send_json(HTTPStatus.OK, res)
        except PermissionError as exc:
            self._send_json(HTTPStatus.FORBIDDEN, {"detail": str(exc)})
        except Exception as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"detail": str(exc)})


def run_server(port: int = 8080) -> None:
    init_db()
    server = ThreadingHTTPServer(("0.0.0.0", port), ControlTowerHandler)
    print(f"[STRAT-BRIDGE] Zero-Dependency SQLite + Command-Center Control Tower listening on http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server(int(os.getenv("STRAT_PORT", "8080")))
