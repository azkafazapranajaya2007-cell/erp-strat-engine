"""
Tier-5 Strategic Intelligence Layer — Module 3: Cryptographic Hash-Chained Audit Ledger.

Provides a tamper-evident SHA-256 append-only audit trail backed by thread-safe
SQLite WAL mode persistence. Every RBAC approval, capital allocation commit,
digital twin stress-test, and pricing policy update is cryptographically linked
to the preceding entry.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
import os
import sqlite3
import threading
from typing import Any, Dict, List, Optional


GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class AuditBlock:
    """Immutable representation of a single hash-chained audit entry."""

    seq: int
    timestamp: str
    actor_id: str
    actor_role: str
    event_type: str
    payload: Dict[str, Any]
    prev_hash: str
    entry_hash: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ChainVerificationReport:
    """Result of full cryptographic chain verification."""

    is_valid: bool
    total_blocks: int
    head_hash: str
    corrupted_seq: Optional[int] = None
    failure_reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class CryptographicAuditLedger:
    """
    Append-only SHA-256 hash-chained audit ledger using SQLite WAL mode.
    Supports both file-backed persistence and ':memory:' databases for testing.
    """

    def __init__(self, db_path: str = "data/tier5_audit.db") -> None:
        self.db_path = db_path
        self._lock = threading.RLock()

        if db_path != ":memory:":
            parent_dir = os.path.dirname(os.path.abspath(db_path))
            if parent_dir:
                os.makedirs(parent_dir, exist_ok=True)

        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._configure_sqlite()
        self._init_schema()

    def _configure_sqlite(self) -> None:
        with self._lock:
            cursor = self._conn.cursor()
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA synchronous=NORMAL;")
            cursor.execute("PRAGMA foreign_keys=ON;")
            self._conn.commit()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tier5_audit_chain (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    actor_id TEXT NOT NULL,
                    actor_role TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    prev_hash TEXT NOT NULL,
                    entry_hash TEXT NOT NULL UNIQUE
                );
                """
            )
            self._conn.commit()

    @staticmethod
    def compute_block_hash(
        seq: int,
        timestamp: str,
        actor_id: str,
        actor_role: str,
        event_type: str,
        canonical_payload: str,
        prev_hash: str,
    ) -> str:
        """Compute deterministic SHA-256 digest over canonical block fields."""
        material = (
            f"{seq}|{timestamp}|{actor_id}|{actor_role}|"
            f"{event_type}|{canonical_payload}|{prev_hash}"
        )
        return hashlib.sha256(material.encode("utf-8")).hexdigest()

    def append_event(
        self,
        actor_id: str,
        actor_role: str,
        event_type: str,
        payload: Dict[str, Any],
        timestamp: Optional[str] = None,
    ) -> AuditBlock:
        """Atomically append a new cryptographically sealed event to the ledger."""
        if not actor_id.strip() or not actor_role.strip() or not event_type.strip():
            raise ValueError("actor_id, actor_role, and event_type must be non-empty")

        ts = timestamp or datetime.now(timezone.utc).isoformat()
        canonical_payload = json.dumps(payload, sort_keys=True, separators=(",", ":"))

        with self._lock:
            cursor = self._conn.cursor()
            cursor.execute(
                "SELECT seq, entry_hash FROM tier5_audit_chain ORDER BY seq DESC LIMIT 1;"
            )
            last_row = cursor.fetchone()

            if last_row is None:
                next_seq = 1
                prev_hash = GENESIS_HASH
            else:
                next_seq = int(last_row["seq"]) + 1
                prev_hash = str(last_row["entry_hash"])

            entry_hash = self.compute_block_hash(
                seq=next_seq,
                timestamp=ts,
                actor_id=actor_id,
                actor_role=actor_role,
                event_type=event_type,
                canonical_payload=canonical_payload,
                prev_hash=prev_hash,
            )

            cursor.execute(
                """
                INSERT INTO tier5_audit_chain
                    (seq, timestamp, actor_id, actor_role, event_type, payload_json, prev_hash, entry_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (next_seq, ts, actor_id, actor_role, event_type, canonical_payload, prev_hash, entry_hash),
            )
            self._conn.commit()

            return AuditBlock(
                seq=next_seq,
                timestamp=ts,
                actor_id=actor_id,
                actor_role=actor_role,
                event_type=event_type,
                payload=json.loads(canonical_payload),
                prev_hash=prev_hash,
                entry_hash=entry_hash,
            )

    def verify_chain(self) -> ChainVerificationReport:
        """Re-compute and verify every block hash and prev_hash link in sequence."""
        with self._lock:
            cursor = self._conn.cursor()
            cursor.execute(
                """
                SELECT seq, timestamp, actor_id, actor_role, event_type,
                       payload_json, prev_hash, entry_hash
                FROM tier5_audit_chain
                ORDER BY seq ASC;
                """
            )
            rows = cursor.fetchall()

        if not rows:
            return ChainVerificationReport(
                is_valid=True,
                total_blocks=0,
                head_hash=GENESIS_HASH,
            )

        expected_prev_hash = GENESIS_HASH
        expected_seq = 1

        for row in rows:
            seq = int(row["seq"])
            if seq != expected_seq:
                return ChainVerificationReport(
                    is_valid=False,
                    total_blocks=len(rows),
                    head_hash=str(rows[-1]["entry_hash"]),
                    corrupted_seq=seq,
                    failure_reason=f"Sequence gap or deletion detected: expected {expected_seq}, got {seq}",
                )

            if str(row["prev_hash"]) != expected_prev_hash:
                return ChainVerificationReport(
                    is_valid=False,
                    total_blocks=len(rows),
                    head_hash=str(rows[-1]["entry_hash"]),
                    corrupted_seq=seq,
                    failure_reason="Broken prev_hash link",
                )

            recomputed_hash = self.compute_block_hash(
                seq=seq,
                timestamp=str(row["timestamp"]),
                actor_id=str(row["actor_id"]),
                actor_role=str(row["actor_role"]),
                event_type=str(row["event_type"]),
                canonical_payload=str(row["payload_json"]),
                prev_hash=str(row["prev_hash"]),
            )

            if recomputed_hash != str(row["entry_hash"]):
                return ChainVerificationReport(
                    is_valid=False,
                    total_blocks=len(rows),
                    head_hash=str(rows[-1]["entry_hash"]),
                    corrupted_seq=seq,
                    failure_reason="Payload or metadata tampering detected (SHA-256 mismatch)",
                )

            expected_prev_hash = recomputed_hash
            expected_seq += 1

        return ChainVerificationReport(
            is_valid=True,
            total_blocks=len(rows),
            head_hash=expected_prev_hash,
        )

    def get_blocks(self, limit: int = 50) -> List[AuditBlock]:
        """Retrieve the most recent audit blocks in chronological order."""
        with self._lock:
            cursor = self._conn.cursor()
            cursor.execute(
                """
                SELECT seq, timestamp, actor_id, actor_role, event_type,
                       payload_json, prev_hash, entry_hash
                FROM tier5_audit_chain
                ORDER BY seq DESC
                LIMIT ?;
                """,
                (limit,),
            )
            rows = list(reversed(cursor.fetchall()))

        return [
            AuditBlock(
                seq=int(r["seq"]),
                timestamp=str(r["timestamp"]),
                actor_id=str(r["actor_id"]),
                actor_role=str(r["actor_role"]),
                event_type=str(r["event_type"]),
                payload=json.loads(str(r["payload_json"])),
                prev_hash=str(r["prev_hash"]),
                entry_hash=str(r["entry_hash"]),
            )
            for r in rows
        ]

    def close(self) -> None:
        with self._lock:
            self._conn.close()
