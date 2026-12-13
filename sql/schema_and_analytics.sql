-- ERP Strat Engine v1.7.0 — Relational Warehouse & Tamper-Proof Audit Schema

CREATE TABLE IF NOT EXISTS sku_master (
    sku_id               TEXT PRIMARY KEY,
    sku_name             TEXT NOT NULL,
    unit_cost_usd        REAL NOT NULL CHECK (unit_cost_usd > 0),
    expected_margin_usd  REAL NOT NULL,
    vendor_risk_index    REAL NOT NULL CHECK (vendor_risk_index BETWEEN 0.0 AND 1.0),
    var_ratio            REAL NOT NULL CHECK (var_ratio BETWEEN 0.0 AND 1.0),
    guardrail_zone       TEXT NOT NULL CHECK (guardrail_zone IN ('GREEN', 'YELLOW', 'RED')),
    min_qty              INTEGER NOT NULL DEFAULT 1 CHECK (min_qty >= 0),
    max_qty              INTEGER NOT NULL DEFAULT 15 CHECK (max_qty >= min_qty),
    updated_at_utc       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS strategic_audit_ledger (
    seq_id               INTEGER PRIMARY KEY AUTOINCREMENT,
    committed_at_utc     TEXT NOT NULL,
    actor_role           TEXT NOT NULL CHECK (actor_role IN ('CONTROLLER', 'OPERATOR')),
    human_rationale      TEXT NOT NULL,
    payload_json         TEXT NOT NULL,
    prev_hash_sha256     TEXT NOT NULL CHECK (length(prev_hash_sha256) = 64),
    entry_hash_sha256    TEXT NOT NULL UNIQUE CHECK (length(entry_hash_sha256) = 64)
);

-- Database-Level Immutability Guardrail: Block UPDATE/DELETE on Sealed Audit Blocks
CREATE TRIGGER IF NOT EXISTS trg_prevent_ledger_update
BEFORE UPDATE ON strategic_audit_ledger
BEGIN
    SELECT RAISE(ABORT, 'SECURITY_VIOLATION: Sealed SHA-256 ledger rows are immutable.');
END;

CREATE TRIGGER IF NOT EXISTS trg_prevent_ledger_delete
BEFORE DELETE ON strategic_audit_ledger
BEGIN
    SELECT RAISE(ABORT, 'SECURITY_VIOLATION: Sealed SHA-256 ledger rows cannot be deleted.');
END;

-- BI Analytical View: Risk-Weighted Margin Exposure per SKU
CREATE VIEW IF NOT EXISTS v_sku_risk_exposure AS
SELECT
    sku_id,
    sku_name,
    guardrail_zone,
    unit_cost_usd,
    expected_margin_usd,
    ROUND((expected_margin_usd / unit_cost_usd) * 100.0, 2) AS roi_pct,
    ROUND(expected_margin_usd * (1.0 - 0.5 * vendor_risk_index) * (1.0 - 0.5 * var_ratio), 4) AS risk_adjusted_margin_usd
FROM sku_master
ORDER BY risk_adjusted_margin_usd DESC;

-- BI Analytical View: Governance & Audit Trail Velocity
CREATE VIEW IF NOT EXISTS v_ledger_audit_summary AS
SELECT
    actor_role,
    COUNT(*) AS total_sealed_blocks,
    MIN(committed_at_utc) AS first_seal_utc,
    MAX(committed_at_utc) AS latest_seal_utc
FROM strategic_audit_ledger
GROUP BY actor_role;

-- Default Industrial SKU Master Seed (Idempotent)
INSERT OR IGNORE INTO sku_master (sku_id, sku_name, unit_cost_usd, expected_margin_usd, vendor_risk_index, var_ratio, guardrail_zone, min_qty, max_qty)
VALUES
    ('SKU-IND-101', 'Industrial PLC Logic Module', 120.0, 18.0, 0.15, 0.22, 'YELLOW', 2, 15),
    ('SKU-SNS-204', 'Optical Proximity Array',      60.0, 30.0, 0.08, 0.12, 'GREEN',  3, 20),
    ('SKU-PWR-309', 'High-Load Servo Driver',      150.0, 45.0, 0.65, 0.72, 'RED',    1, 10),
    ('SKU-TEL-412', 'Edge Telemetry Gateway',       95.0, 22.0, 0.18, 0.25, 'GREEN',  2, 12);

-- Index for Fast Time-Series & Role Governance Queries
CREATE INDEX IF NOT EXISTS idx_ledger_role_time ON strategic_audit_ledger (actor_role, committed_at_utc DESC);
CREATE INDEX IF NOT EXISTS idx_sku_guardrail_zone ON sku_master (guardrail_zone);

-- v3.0.0 Cognitive Anomaly Log & Executive KPI Summary View
CREATE TABLE IF NOT EXISTS anomaly_alerts (
    alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
    detected_at_utc TEXT NOT NULL,
    sku_id TEXT NOT NULL,
    severity TEXT NOT NULL,
    composite_risk_score REAL NOT NULL,
    recommended_mitigation TEXT NOT NULL
);

CREATE VIEW IF NOT EXISTS v_executive_kpi_summary AS
SELECT
    COUNT(*) AS total_skus,
    ROUND(SUM(unit_cost_usd * min_qty), 2) AS mandatory_floor_capital_usd,
    ROUND(AVG(vendor_risk_index), 3) AS avg_vendor_risk,
    ROUND(AVG(var_ratio), 3) AS avg_var_ratio,
    SUM(CASE WHEN guardrail_zone = 'RED' THEN 1 ELSE 0 END) AS red_zone_sku_count
FROM sku_master;
