"""Unit tests for Tier-5 Module 3: Cryptographic Hash-Chained Audit Ledger."""

import os
import sqlite3
import tempfile
import unittest

from app.engine.audit_ledger import CryptographicAuditLedger, GENESIS_HASH


class TestTier5CryptographicAuditLedger(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "test_audit.db")
        self.ledger = CryptographicAuditLedger(db_path=self.db_path)

    def tearDown(self) -> None:
        self.ledger.close()
        self.tmp_dir.cleanup()

    def test_append_and_verify_valid_chain(self) -> None:
        b1 = self.ledger.append_event(
            actor_id="ctrl-exec-2026",
            actor_role="CONTROLLER",
            event_type="ALLOCATION_COMMITTED",
            payload={"budget": 1000.0, "sku_count": 3},
        )
        b2 = self.ledger.append_event(
            actor_id="op-demo-2026",
            actor_role="OPERATOR",
            event_type="DIGITAL_TWIN_SIMULATED",
            payload={"scenario": "Inflation Shock", "survival_score": 84.5},
        )

        self.assertEqual(b1.seq, 1)
        self.assertEqual(b1.prev_hash, GENESIS_HASH)
        self.assertEqual(b2.seq, 2)
        self.assertEqual(b2.prev_hash, b1.entry_hash)

        report = self.ledger.verify_chain()
        self.assertTrue(report.is_valid)
        self.assertEqual(report.total_blocks, 2)
        self.assertEqual(report.head_hash, b2.entry_hash)

    def test_tampering_with_payload_is_detected(self) -> None:
        self.ledger.append_event(
            actor_id="ctrl-exec-2026",
            actor_role="CONTROLLER",
            event_type="ALLOCATION_COMMITTED",
            payload={"approved_amount": 5000.0},
        )
        self.ledger.append_event(
            actor_id="ctrl-exec-2026",
            actor_role="CONTROLLER",
            event_type="FLOOR_PRICE_UPDATED",
            payload={"sku": "SKU-A", "new_floor": 120.0},
        )

        # Simulate malicious direct SQLite tampering on block 1
        raw_conn = sqlite3.connect(self.db_path)
        raw_conn.execute(
            "UPDATE tier5_audit_chain SET payload_json = '{\"approved_amount\":999999.0}' WHERE seq = 1;"
        )
        raw_conn.commit()
        raw_conn.close()

        report = self.ledger.verify_chain()
        self.assertFalse(report.is_valid)
        self.assertEqual(report.corrupted_seq, 1)
        self.assertIn("tampering detected", report.failure_reason.lower())

    def test_deleting_middle_block_breaks_sequence_and_chain(self) -> None:
        for i in range(1, 4):
            self.ledger.append_event(
                actor_id="ctrl-exec-2026",
                actor_role="CONTROLLER",
                event_type="POLICY_CHECK",
                payload={"step": i},
            )

        raw_conn = sqlite3.connect(self.db_path)
        raw_conn.execute("DELETE FROM tier5_audit_chain WHERE seq = 2;")
        raw_conn.commit()
        raw_conn.close()

        report = self.ledger.verify_chain()
        self.assertFalse(report.is_valid)
        self.assertEqual(report.corrupted_seq, 3)


if __name__ == "__main__":
    unittest.main()
