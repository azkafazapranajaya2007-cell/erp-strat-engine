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
