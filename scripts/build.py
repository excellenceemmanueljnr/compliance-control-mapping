#!/usr/bin/env python3
"""Build the SQLite database and phase-one reports from canonical CSV files."""

from __future__ import annotations

import argparse
import csv
import html
import sqlite3
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = ROOT / "output"
GENERATED = (
    "control_mapping.csv", "report.html", "control_comparison.md",
    "mapping_matrix.csv", "coverage_report.md",
)


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def build_database(path: Path) -> None:
    frameworks = read_csv("frameworks.csv")
    controls = read_csv("controls.csv")
    mappings = read_csv("mappings.csv")
    if path.exists():
        path.unlink()
    connection = sqlite3.connect(path)
    try:
        connection.executescript((DATA / "schema.sql").read_text(encoding="utf-8"))
        connection.executemany(
            "INSERT INTO frameworks(id,name,version,publisher,source_url) "
            "VALUES(:id,:name,:version,:publisher,:source_url)",
            frameworks,
        )
        for index, control in enumerate(controls, start=1):
            connection.execute(
                "INSERT INTO controls(id,framework_id,control_code,title,summary) "
                "VALUES(?,?,?,?,?)",
                (index, control["framework_id"], control["control_code"],
                 control["title"], control["summary"]),
            )
        ids = {
            (row[0], row[1]): row[2]
            for row in connection.execute(
                "SELECT framework_id, control_code, id FROM controls"
            )
        }
        for index, mapping in enumerate(mappings, start=1):
            source_key = (mapping["source_framework"], mapping["source_control"])
            target_key = (mapping["target_framework"], mapping["target_control"])
            if source_key not in ids or target_key not in ids:
                raise ValueError(f"Unknown control in mapping: {source_key} -> {target_key}")
            connection.execute(
                "INSERT INTO mappings VALUES(?,?,?,?,?,?,?,?,?)",
                (
                    index, ids[source_key], ids[target_key],
                    mapping["relationship"], mapping["confidence"],
                    mapping["rationale"], mapping["status"], mapping["source"],
                    mapping["reviewed_on"] or None,
                ),
            )
        connection.commit()
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise RuntimeError(f"Database integrity check failed: {integrity}")
    finally:
        connection.close()


def crosswalk_rows(database: Path) -> list[dict[str, str]]:
    connection = sqlite3.connect(database)
    connection.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in connection.execute(
            "SELECT * FROM mapping_crosswalk "
            "ORDER BY source_control, target_framework, target_control"
        )]
    finally:
        connection.close()


def export_csv(rows: list[dict[str, str]], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def render_markdown(rows: list[dict[str, str]]) -> str:
    grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[(row["source_control"], row["source_title"])].append(row)
    lines = [
        "# Control comparison",
        "",
        "Baseline: ISO/IEC 27001:2022 Annex A → NIST CSF 2.0, CIS Controls v8, "
        "and SOC 2 Trust Services Criteria.",
        "",
        "> Analyst-authored draft crosswalk. A mapping indicates overlap, not "
        "equivalence, certification, or operating effectiveness.",
        "",
    ]
    for (code, title), items in grouped.items():
        lines.extend([
            f"## {code} — {title}", "",
            "| Target | Control | Relationship | Confidence | Rationale |",
            "|---|---|---|---|---|",
        ])
        for item in items:
            rationale = item["rationale"].replace("|", "\\|")
            lines.append(
                f"| {item['target_framework']} {item['target_version']} | "
                f"{item['target_control']} — {item['target_title']} | "
                f"{item['relationship']} | {item['confidence']} | {rationale} |"
            )
        lines.append("")
    return "\n".join(lines)


def export_matrix(rows: list[dict[str, str]], path: Path) -> None:
    grouped: dict[tuple[str, str], dict[str, list[str]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for row in rows:
        grouped[(row["source_control"], row["source_title"])][
            row["target_framework"]
        ].append(row["target_control"])
    fields = ["iso_control", "iso_title", "nist_csf", "cis_controls", "soc_2"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for (code, title), targets in grouped.items():
            writer.writerow({
                "iso_control": code,
                "iso_title": title,
                "nist_csf": "; ".join(targets["NIST Cybersecurity Framework"]),
                "cis_controls": "; ".join(targets["CIS Critical Security Controls"]),
                "soc_2": "; ".join(targets["SOC 2 Trust Services Criteria"]),
            })


def render_coverage(rows: list[dict[str, str]]) -> str:
    iso_controls = {(row["source_control"], row["source_title"]) for row in rows}
    target_counts: dict[str, int] = defaultdict(int)
    relationship_counts: dict[str, int] = defaultdict(int)
    confidence_counts: dict[str, int] = defaultdict(int)
    for row in rows:
        target_counts[row["target_framework"]] += 1
        relationship_counts[row["relationship"]] += 1
        confidence_counts[row["confidence"]] += 1
    lines = [
        "# Mapping coverage report", "",
        "> Coverage describes the seeded crosswalk only. It is not a compliance score.",
        "",
        f"- ISO controls in scope: {len(iso_controls)}",
        f"- Total mappings: {len(rows)}",
        f"- Draft mappings: {sum(row['status'] == 'draft' for row in rows)}",
        "", "## Mappings by target framework", "",
        "| Framework | Mappings |", "|---|---:|",
    ]
    lines.extend(f"| {key} | {value} |" for key, value in sorted(target_counts.items()))
    lines.extend(["", "## Mapping quality profile", "",
                  "| Dimension | Value | Count |", "|---|---|---:|"])
    lines.extend(
        f"| Relationship | {key} | {value} |"
        for key, value in sorted(relationship_counts.items())
    )
    lines.extend(
        f"| Confidence | {key} | {value} |"
        for key, value in sorted(confidence_counts.items())
    )
    lines.extend([
        "", "## Review priorities", "",
        "1. Independently review every draft against authorized normative sources.",
        "2. Resolve low-confidence supporting mappings before audit reliance.",
        "3. Expand beyond the representative ISO control set according to organizational scope.",
        "4. Record evidence applicability separately from semantic framework alignment.",
        "",
    ])
    return "\n".join(lines)


def render_html(rows: list[dict[str, str]]) -> str:
    body = []
    for row in rows:
        cells = "".join(
            f"<td>{html.escape(str(row[key] or ''))}</td>"
            for key in (
                "source_control", "source_title", "target_framework",
                "target_control", "target_title", "relationship",
                "confidence", "status", "rationale",
            )
        )
        searchable = html.escape(" ".join(str(value or "") for value in row.values()).lower())
        body.append(f'<tr data-search="{searchable}">{cells}</tr>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Compliance Control Mapping</title>
<style>
:root{{--ink:#172033;--muted:#5d6879;--paper:#fff;--line:#dce2ea;--accent:#145da0;--wash:#f4f7fb}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--wash);color:var(--ink);font:15px/1.5 system-ui,sans-serif}}
main{{max-width:1440px;margin:auto;padding:32px}} h1{{margin:0 0 8px;font-size:2rem}} .note{{color:var(--muted);max-width:900px}}
.toolbar{{display:flex;gap:12px;align-items:center;margin:24px 0}} input{{width:min(620px,100%);padding:12px 14px;border:1px solid var(--line);border-radius:8px;font:inherit}}
.count{{color:var(--muted);white-space:nowrap}} .table-wrap{{overflow:auto;background:var(--paper);border:1px solid var(--line);border-radius:10px}}
table{{border-collapse:collapse;width:100%;min-width:1200px}} th,td{{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
th{{position:sticky;top:0;background:#eaf1f8;color:#24435f}} tbody tr:hover{{background:#f8fbff}}
.badge{{display:inline-block;padding:2px 7px;border-radius:12px;background:#dcecff}}
footer{{color:var(--muted);margin-top:16px}} @media(max-width:700px){{main{{padding:18px}}}}
</style>
</head>
<body><main>
<h1>Compliance Control Mapping</h1>
<p class="note">Draft analyst crosswalk from ISO/IEC 27001:2022 Annex A to NIST CSF 2.0,
CIS Controls v8, and SOC 2 Trust Services Criteria. Mappings indicate conceptual overlap,
not compliance equivalence or operating effectiveness.</p>
<div class="toolbar"><input id="search" type="search" placeholder="Search control, framework, title, or rationale…" autofocus>
<span class="count" id="count"></span></div>
<div class="table-wrap"><table><thead><tr>
<th>ISO control</th><th>ISO title</th><th>Target framework</th><th>Target control</th>
<th>Target title</th><th>Relationship</th><th>Confidence</th><th>Status</th><th>Rationale</th>
</tr></thead><tbody id="rows">{''.join(body)}</tbody></table></div>
<footer>Generated from version-controlled CSV source data. Review before audit use.</footer>
</main><script>
const input=document.querySelector('#search'), rows=[...document.querySelectorAll('tbody tr')], count=document.querySelector('#count');
function filter(){{const q=input.value.trim().toLowerCase();let shown=0;for(const row of rows){{const match=!q||row.dataset.search.includes(q);row.hidden=!match;if(match)shown++;}}count.textContent=`${{shown}} of ${{rows.length}} mappings`;}}
input.addEventListener('input',filter);filter();
</script></body></html>"""


def generate(directory: Path, database: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    rows = crosswalk_rows(database)
    if not rows:
        raise RuntimeError("No mappings found")
    export_csv(rows, directory / GENERATED[0])
    (directory / GENERATED[1]).write_text(render_html(rows), encoding="utf-8")
    (directory / GENERATED[2]).write_text(render_markdown(rows), encoding="utf-8")
    export_matrix(rows, directory / GENERATED[3])
    (directory / GENERATED[4]).write_text(render_coverage(rows), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true",
                        help="fail if committed generated outputs are stale")
    args = parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            database = temp_path / "control_mapping.db"
            build_database(database)
            generate(temp_path, database)
            stale = [
                name for name in GENERATED
                if not (OUTPUT / name).exists()
                or (OUTPUT / name).read_bytes() != (temp_path / name).read_bytes()
            ]
            if stale:
                raise SystemExit("Stale generated outputs: " + ", ".join(stale))
        print("Generated outputs are current.")
        return 0
    OUTPUT.mkdir(exist_ok=True)
    build_database(DATA / "control_mapping.db")
    generate(OUTPUT, DATA / "control_mapping.db")
    print(f"Built database and {len(GENERATED)} reports.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
