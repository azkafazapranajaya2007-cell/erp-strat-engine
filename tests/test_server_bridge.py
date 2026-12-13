import json
import sqlite3
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from app.server import ControlTowerHandler, get_db, init_db


class TestServerBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_db()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), ControlTowerHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def test_health_and_state_endpoints(self) -> None:
        with urllib.request.urlopen(f"{self.base_url}/api/v1/health") as resp:
            self.assertEqual(resp.status, 200)
            health = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(health["status"], "OK")

        with urllib.request.urlopen(f"{self.base_url}/api/v1/state") as resp:
            self.assertEqual(resp.status, 200)
            state = json.loads(resp.read().decode("utf-8"))
            self.assertGreaterEqual(len(state["skus"]), 4)
            self.assertIn("risk_exposure_view", state)

    def test_rbac_blocks_operator_seal(self) -> None:
        req = urllib.request.Request(
            f"{self.base_url}/api/v1/ledger/seal",
            data=json.dumps({
                "role": "OPERATOR",
                "human_rationale": "Unauthorized test",
                "payload": {"deployed_usd": 1000},
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 403)

    def test_controller_seal_and_command_center_bridge(self) -> None:
        req = urllib.request.Request(
            f"{self.base_url}/api/v1/ledger/seal",
            data=json.dumps({
                "role": "CONTROLLER",
                "human_rationale": "v2.0.0 integration test seal",
                "payload": {"deployed_usd": 1820.0, "survival": 91},
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 200)
            sealed = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(len(sealed["entry_hash_sha256"]), 64)

        with urllib.request.urlopen(f"{self.base_url}/api/v1/command-center/bridge") as resp:
            bridge = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(bridge["status"], "ACTIVE")
            self.assertIsNotNone(bridge["latest_sealed_decision"])
            self.assertEqual(
                bridge["latest_sealed_decision"]["entry_hash_sha256"],
                sealed["entry_hash_sha256"],
            )


if __name__ == "__main__":
    unittest.main()
