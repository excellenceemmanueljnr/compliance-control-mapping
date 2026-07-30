# Compliance Control Mapping

A local, reviewable crosswalk workspace for tracing ISO/IEC 27001:2022 Annex A
controls to NIST CSF 2.0, CIS Controls v8, and SOC 2 Trust Services Criteria.

## Delivered sprint

The project now includes:

- a normalized SQLite control and mapping database;
- version-controlled canonical CSV source data;
- an interactive web dashboard with search and compound filters;
- side-by-side mapping detail and rationale;
- reviewer decisions with a database audit trail;
- live filtered CSV export;
- static CSV, matrix, HTML, Markdown, and coverage reports;
- command-line search and source-data validation;
- deterministic builds and HTTP/API integration tests.

The seeded crosswalk contains 12 representative ISO controls and 43 mappings.
It is an extensible starting set, not a complete reproduction of any licensed
standard.

## Run the application

Python 3.10+ is the only requirement.

```bash
python3 scripts/build.py
python3 app.py
```

Open <http://127.0.0.1:8000>. The server binds to the local machine by default.

Optional:

```bash
python3 app.py --port 8080
python3 scripts/search.py "access"
python3 scripts/search.py "A.5.15" --json
```

## Validate and test

```bash
python3 scripts/validate.py
python3 scripts/build.py --check
python3 -m unittest discover -s tests -v
```

## Reports

| Deliverable | Purpose |
|---|---|
| `output/control_mapping.csv` | Denormalized row-level mapping export |
| `output/mapping_matrix.csv` | One row per ISO control with target identifiers grouped by framework |
| `output/report.html` | Portable searchable static report |
| `output/control_comparison.md` | Human-readable comparison document |
| `output/coverage_report.md` | Scope and mapping-quality profile |

The running application can also export the active filtered result set.

## Review workflow

Mappings start as `draft`. A reviewer can open a mapping, record their identity,
select `reviewed` or `approved`, and add a note. Each decision creates a
`review_events` record with previous status, new status, reviewer, note, and
date.

The canonical CSV files remain the reproducible baseline. Running
`scripts/build.py` recreates the database and therefore clears runtime review
events. Preserve review work by backing up `data/control_mapping.db` before a
rebuild. See [operations.md](docs/operations.md).

## Data model

- `frameworks`: framework identity, version, publisher, and publisher URL
- `controls`: framework-specific code, title, and original short summary
- `mappings`: ISO-to-target relationship, confidence, rationale, provenance,
  status, and review date
- `review_events`: append-only audit trail of application review decisions
- `mapping_crosswalk`: denormalized reporting view

Relationship meanings and review rules are defined in
[mapping-methodology.md](docs/mapping-methodology.md). The full schema is in
[schema.sql](data/schema.sql).

## Interpretation and licensing

Mappings are analyst-authored semantic crosswalks, not official equivalence
statements, legal advice, audit conclusions, or certifications. A mapping does
not prove design or operating effectiveness. Validate each record against
authorized current source material and the organization's scope before audit use.

This repository stores identifiers and short original summaries; it does not
reproduce normative ISO or AICPA text. Publisher sources are listed in
[sources.md](docs/sources.md).

## Version baseline

| Framework | Baseline |
|---|---|
| ISO/IEC | ISO/IEC 27001:2022 Annex A |
| NIST | Cybersecurity Framework 2.0 |
| CIS | CIS Critical Security Controls v8 |
| AICPA | 2017 Trust Services Criteria with revised points of focus (2022) |

## Repository layout

```text
app.py      local HTTP application and JSON/CSV API
data/       canonical CSV, schema, and generated SQLite database
docs/       methodology, sources, and operating guidance
output/     generated reports
scripts/    build, validation, and command-line search
static/     browser application
tests/      integrity and API integration tests
```

