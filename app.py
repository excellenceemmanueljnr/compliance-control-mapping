#!/usr/bin/env python3
"""Zero-dependency local web application for exploring and reviewing mappings."""

from __future__ import annotations

import argparse
import csv
import io
import json
import sqlite3
from datetime import date
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "data" / "control_mapping.db"
STATIC = ROOT / "static"
ALLOWED_FILTERS = {
    "target_framework", "relationship", "confidence", "status", "source_control"
}
ALLOWED_STATUSES = {"draft", "reviewed", "approved"}


def connect(database: Path = DATABASE) -> sqlite3.Connection:
    connection = sqlite3.connect(database)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def query_mappings(connection: sqlite3.Connection, params: dict[str, list[str]]) -> list[dict]:
    clauses, values = [], []
    query = params.get("q", [""])[0].strip()
    if query:
        clauses.append("""(
            source_control LIKE ? COLLATE NOCASE OR source_title LIKE ? COLLATE NOCASE
            OR target_framework LIKE ? COLLATE NOCASE OR target_control LIKE ? COLLATE NOCASE
            OR target_title LIKE ? COLLATE NOCASE OR rationale LIKE ? COLLATE NOCASE
        )""")
        values.extend([f"%{query}%"] * 6)
    for key in ALLOWED_FILTERS:
        value = params.get(key, [""])[0].strip()
        if value:
            clauses.append(f"{key} = ?")
            values.append(value)
    sql = "SELECT * FROM mapping_crosswalk"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY source_control, target_framework, target_control"
    return [dict(row) for row in connection.execute(sql, values)]


def summary(connection: sqlite3.Connection) -> dict:
    counts = {
        row["name"]: row["count"]
        for row in connection.execute("""
            SELECT 'frameworks' name, COUNT(*) count FROM frameworks
            UNION ALL SELECT 'controls', COUNT(*) FROM controls
            UNION ALL SELECT 'iso_controls', COUNT(*) FROM controls WHERE framework_id='ISO27001'
            UNION ALL SELECT 'mappings', COUNT(*) FROM mappings
        """)
    }
    counts["status"] = {
        row["status"]: row["count"]
        for row in connection.execute(
            "SELECT status, COUNT(*) count FROM mappings GROUP BY status"
        )
    }
    counts["targets"] = {
        row["framework"]: row["count"]
        for row in connection.execute("""
            SELECT f.id framework, COUNT(*) count
            FROM mappings m JOIN controls c ON c.id=m.target_control_id
            JOIN frameworks f ON f.id=c.framework_id GROUP BY f.id
        """)
    }
    return counts


def update_review(
    connection: sqlite3.Connection, mapping_id: int, payload: dict
) -> dict:
    status = str(payload.get("status", "")).strip()
    reviewer = str(payload.get("reviewer", "")).strip()
    note = str(payload.get("note", "")).strip()
    if status not in ALLOWED_STATUSES:
        raise ValueError("status must be draft, reviewed, or approved")
    if not reviewer or len(reviewer) > 100:
        raise ValueError("reviewer is required and must be at most 100 characters")
    if len(note) > 1000:
        raise ValueError("note must be at most 1000 characters")
    row = connection.execute(
        "SELECT status FROM mappings WHERE id=?", (mapping_id,)
    ).fetchone()
    if row is None:
        raise LookupError("mapping not found")
    reviewed_on = date.today().isoformat()
    with connection:
        connection.execute(
            "UPDATE mappings SET status=?, reviewed_on=? WHERE id=?",
            (status, reviewed_on if status != "draft" else None, mapping_id),
        )
        connection.execute(
            """INSERT INTO review_events
               (mapping_id,previous_status,new_status,reviewer,note,reviewed_on)
               VALUES(?,?,?,?,?,?)""",
            (mapping_id, row["status"], status, reviewer, note, reviewed_on),
        )
    return dict(connection.execute(
        "SELECT * FROM mapping_crosswalk WHERE mapping_id=?", (mapping_id,)
    ).fetchone())


class Handler(BaseHTTPRequestHandler):
    server_version = "ComplianceMapping/1.0"

    def log_message(self, format: str, *args) -> None:
        print(f"{self.address_string()} - {format % args}")

    @property
    def database(self) -> Path:
        return self.server.database  # type: ignore[attr-defined]

    def send_bytes(self, body: bytes, content_type: str, status: int = 200,
                   disposition: str | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        if disposition:
            self.send_header("Content-Disposition", disposition)
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, value, status: int = 200) -> None:
        self.send_bytes(
            json.dumps(value, ensure_ascii=False).encode(),
            "application/json; charset=utf-8", status,
        )

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/api/summary":
                with connect(self.database) as connection:
                    return self.send_json(summary(connection))
            if parsed.path == "/api/frameworks":
                with connect(self.database) as connection:
                    rows = [dict(row) for row in connection.execute(
                        "SELECT * FROM frameworks ORDER BY id"
                    )]
                return self.send_json(rows)
            if parsed.path == "/api/controls":
                params = parse_qs(parsed.query)
                framework = params.get("framework", [""])[0]
                with connect(self.database) as connection:
                    if framework:
                        rows = connection.execute(
                            "SELECT * FROM controls WHERE framework_id=? ORDER BY control_code",
                            (framework,),
                        )
                    else:
                        rows = connection.execute(
                            "SELECT * FROM controls ORDER BY framework_id,control_code"
                        )
                    result = [dict(row) for row in rows]
                return self.send_json(result)
            if parsed.path in {"/api/mappings", "/api/export.csv"}:
                with connect(self.database) as connection:
                    rows = query_mappings(connection, parse_qs(parsed.query))
                if parsed.path == "/api/mappings":
                    return self.send_json({"count": len(rows), "items": rows})
                output = io.StringIO()
                if rows:
                    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows(rows)
                return self.send_bytes(
                    output.getvalue().encode("utf-8-sig"), "text/csv; charset=utf-8",
                    disposition='attachment; filename="control-mapping-export.csv"',
                )
            if parsed.path == "/api/reviews":
                with connect(self.database) as connection:
                    rows = [dict(row) for row in connection.execute("""
                        SELECT r.*, s.control_code source_control,
                               t.control_code target_control, f.id target_framework
                        FROM review_events r JOIN mappings m ON m.id=r.mapping_id
                        JOIN controls s ON s.id=m.source_control_id
                        JOIN controls t ON t.id=m.target_control_id
                        JOIN frameworks f ON f.id=t.framework_id
                        ORDER BY r.id DESC LIMIT 100
                    """)]
                return self.send_json(rows)
            return self.serve_static(parsed.path)
        except Exception as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_PATCH(self) -> None:
        parsed = urlparse(self.path)
        prefix = "/api/mappings/"
        if not parsed.path.startswith(prefix):
            return self.send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)
        try:
            mapping_id = int(parsed.path[len(prefix):])
            length = int(self.headers.get("Content-Length", "0"))
            if length > 16_384:
                return self.send_json({"error": "request too large"}, HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
            payload = json.loads(self.rfile.read(length) or b"{}")
            with connect(self.database) as connection:
                result = update_review(connection, mapping_id, payload)
            self.send_json(result)
        except (ValueError, json.JSONDecodeError) as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except LookupError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.NOT_FOUND)

    def serve_static(self, path: str) -> None:
        names = {"/": "index.html", "/index.html": "index.html",
                 "/app.js": "app.js", "/styles.css": "styles.css"}
        name = names.get(path)
        if not name:
            return self.send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)
        content_types = {
            ".html": "text/html; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
            ".css": "text/css; charset=utf-8",
        }
        target = STATIC / name
        self.send_bytes(target.read_bytes(), content_types[target.suffix])


def create_server(host: str, port: int, database: Path = DATABASE) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), Handler)
    server.database = database  # type: ignore[attr-defined]
    return server


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--database", type=Path, default=DATABASE)
    args = parser.parse_args()
    if not args.database.exists():
        raise SystemExit("Database not found. Run: python3 scripts/build.py")
    server = create_server(args.host, args.port, args.database)
    print(f"Compliance Mapping running at http://{args.host}:{server.server_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

