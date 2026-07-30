# Compliance Control Mapping

A reviewable starter crosswalk from ISO/IEC 27001:2022 Annex A controls to:

- NIST Cybersecurity Framework (CSF) 2.0
- CIS Critical Security Controls v8
- AICPA SOC 2 Trust Services Criteria

## Phase 1 contents

- Normalized SQLite control database
- Versioned source data in CSV
- Many-to-many mapping structure with strength, rationale, status, and provenance
- Initial mappings for 12 ISO controls
- Generated CSV crosswalk, HTML report, and Markdown comparison document
- Read-only search CLI and deterministic report generator

## Important interpretation note

These mappings are analyst-authored semantic crosswalks, not official equivalence
statements or certifications. A mapping does not prove that a control is designed
or operating effectively. Validate every mapping against licensed/current source
materials and the organization's scope before relying on it for an audit.

Only control identifiers and short, original summaries are stored. The repository
does not reproduce the normative text of ISO standards or AICPA criteria.

## Quick start

Python 3.10+ is the only requirement.

```bash
python3 scripts/build.py
python3 scripts/search.py "access"
python3 scripts/search.py "A.5.15" --json
```

Generated files:

- `data/control_mapping.db`
- `output/control_mapping.csv`
- `output/report.html`
- `output/control_comparison.md`

To verify that generated outputs are current:

```bash
python3 scripts/build.py --check
python3 -m unittest discover -s tests -v
```

## Data model

`frameworks` identifies the source framework and version. `controls` stores a
framework-specific control. `mappings` joins an ISO source control to one target
control and records:

- `relationship`: `equivalent`, `partial`, or `supporting`
- `confidence`: `high`, `medium`, or `low`
- `rationale`: why the concepts overlap
- `status`: `draft`, `reviewed`, or `approved`
- `source`: mapping provenance
- `reviewed_on`: optional review date

See [docs/mapping-methodology.md](docs/mapping-methodology.md) for review rules
and [data/schema.sql](data/schema.sql) for the database definition.

## Repository layout

```text
data/       canonical CSV data, schema, generated SQLite database
docs/       methodology and sources
output/     generated deliverables
scripts/    build/export and search utilities
tests/      integrity and behavior checks
```

## Version baseline

| Framework | Baseline |
|---|---|
| ISO/IEC | ISO/IEC 27001:2022 Annex A |
| NIST | Cybersecurity Framework 2.0 |
| CIS | CIS Critical Security Controls v8 |
| AICPA | 2017 Trust Services Criteria (with revised points of focus – 2022) |

