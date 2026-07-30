import csv
import sqlite3
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class IntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, "scripts/build.py"], cwd=ROOT, check=True)
        cls.connection = sqlite3.connect(ROOT / "data/control_mapping.db")

    @classmethod
    def tearDownClass(cls):
        cls.connection.close()

    def test_expected_frameworks(self):
        frameworks = {
            row[0] for row in self.connection.execute("SELECT id FROM frameworks")
        }
        self.assertEqual(frameworks, {"ISO27001", "NISTCSF", "CIS", "SOC2"})

    def test_every_iso_control_has_each_target_framework(self):
        missing = self.connection.execute("""
            SELECT c.control_code, f.id
            FROM controls c
            CROSS JOIN frameworks f
            LEFT JOIN mappings m ON m.source_control_id=c.id
            LEFT JOIN controls target ON target.id=m.target_control_id
                                      AND target.framework_id=f.id
            WHERE c.framework_id='ISO27001' AND f.id<>'ISO27001'
            GROUP BY c.control_code, f.id
            HAVING COUNT(target.id)=0
        """).fetchall()
        self.assertEqual(missing, [])

    def test_only_iso_controls_are_mapping_sources(self):
        invalid = self.connection.execute("""
            SELECT COUNT(*) FROM mappings m
            JOIN controls c ON c.id=m.source_control_id
            WHERE c.framework_id <> 'ISO27001'
        """).fetchone()[0]
        self.assertEqual(invalid, 0)

    def test_csv_export_matches_database(self):
        database_count = self.connection.execute(
            "SELECT COUNT(*) FROM mappings"
        ).fetchone()[0]
        with (ROOT / "output/control_mapping.csv").open(newline="", encoding="utf-8") as handle:
            export_count = sum(1 for _ in csv.DictReader(handle))
        self.assertEqual(export_count, database_count)

    def test_generated_outputs_are_current(self):
        result = subprocess.run(
            [sys.executable, "scripts/build.py", "--check"],
            cwd=ROOT, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()

