#!/usr/bin/env python3
"""Search controls and their mappings in the generated database."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "control_mapping.db"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("query", help="control code, title, framework, or summary text")
    parser.add_argument("--framework", help="limit to framework ID (ISO27001/NISTCSF/CIS/SOC2)")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args()
    if not DATABASE.exists():
        raise SystemExit("Database not found. Run: python3 scripts/build.py")
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    term = f"%{args.query}%"
    sql = """
        SELECT f.id AS framework_id, f.name AS framework, f.version,
               c.control_code, c.title, c.summary,
               (SELECT COUNT(*) FROM mappings m
                WHERE m.source_control_id=c.id OR m.target_control_id=c.id) AS mapping_count
        FROM controls c JOIN frameworks f ON f.id=c.framework_id
        WHERE (c.control_code LIKE ? COLLATE NOCASE
           OR c.title LIKE ? COLLATE NOCASE
           OR c.summary LIKE ? COLLATE NOCASE
           OR f.name LIKE ? COLLATE NOCASE)
    """
    params: list[str] = [term, term, term, term]
    if args.framework:
        sql += " AND f.id = ?"
        params.append(args.framework)
    sql += " ORDER BY f.id, c.control_code"
    rows = [dict(row) for row in connection.execute(sql, params)]
    connection.close()
    if args.json:
        print(json.dumps(rows, indent=2))
    elif not rows:
        print("No matching controls.")
    else:
        for row in rows:
            print(
                f"{row['framework_id']:<8} {row['control_code']:<10} "
                f"{row['title']} ({row['mapping_count']} mappings)"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

