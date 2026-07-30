import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app import create_server
from scripts.build import build_database


class ApplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.database = Path(cls.temp.name) / "test.db"
        build_database(cls.database)
        cls.server = create_server("127.0.0.1", 0, cls.database)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.temp.cleanup()

    def json(self, path, method="GET", payload=None):
        body = None if payload is None else json.dumps(payload).encode()
        request = Request(
            self.base + path, data=body, method=method,
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request) as response:
            return response.status, json.load(response)

    def test_summary(self):
        status, result = self.json("/api/summary")
        self.assertEqual(status, 200)
        self.assertEqual(result["frameworks"], 4)
        self.assertEqual(result["iso_controls"], 12)
        self.assertGreater(result["mappings"], 40)

    def test_search_and_filters(self):
        _, result = self.json("/api/mappings?q=backup&confidence=high")
        self.assertGreater(result["count"], 0)
        self.assertTrue(all(row["confidence"] == "high" for row in result["items"]))

    def test_review_creates_audit_event(self):
        _, mappings = self.json("/api/mappings?source_control=A.5.1")
        mapping_id = mappings["items"][0]["mapping_id"]
        _, updated = self.json(
            f"/api/mappings/{mapping_id}", "PATCH",
            {"status": "reviewed", "reviewer": "Test Reviewer", "note": "Sources checked"},
        )
        self.assertEqual(updated["status"], "reviewed")
        _, reviews = self.json("/api/reviews")
        self.assertEqual(reviews[0]["mapping_id"], mapping_id)
        self.assertEqual(reviews[0]["reviewer"], "Test Reviewer")

    def test_invalid_review_is_rejected(self):
        request = Request(
            self.base + "/api/mappings/1",
            data=json.dumps({"status": "invalid", "reviewer": "Test"}).encode(),
            method="PATCH", headers={"Content-Type": "application/json"},
        )
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 400)

    def test_filtered_csv_export(self):
        with urlopen(self.base + "/api/export.csv?target_framework=CIS%20Critical%20Security%20Controls") as response:
            text = response.read().decode("utf-8-sig")
        self.assertIn("CIS Critical Security Controls", text)
        self.assertNotIn("NIST Cybersecurity Framework", text)

    def test_static_application(self):
        with urlopen(self.base + "/") as response:
            text = response.read().decode()
        self.assertIn("Control Atlas", text)


if __name__ == "__main__":
    unittest.main()
