# Operating guide

## Start and stop

Build the database, start the local server, and open the displayed URL:

```bash
python3 scripts/build.py
python3 app.py
```

Stop the server with `Ctrl+C`. The default listener is `127.0.0.1:8000`; it is
not exposed to other machines.

## Search and compare

The dashboard supports a text query plus source control, target framework,
relationship, confidence, and review-status filters. Filters combine using
AND semantics. Select a mapping row to inspect its rationale and metadata.

The command-line search is useful for scripts or terminal review:

```bash
python3 scripts/search.py "vulnerability"
python3 scripts/search.py "CC7.1" --framework SOC2 --json
```

## Review controls

1. Open a mapping in the dashboard.
2. Compare both controls against authorized normative sources.
3. Enter the reviewer name or team.
4. Select `reviewed` or `approved` and record an evidence-oriented note.
5. Save the decision and check the Review log.

`approved` is an organizational workflow state. It does not mean an issuing body
endorses the mapping.

## Export

Use **Export filtered CSV** to download the active dashboard scope. Static reports
are rebuilt from canonical CSV with:

```bash
python3 scripts/build.py
```

## Persistence and backup

Application review decisions live in `data/control_mapping.db`. The build is
deliberately reproducible: rebuilding replaces that database and resets reviews
to canonical values in `data/mappings.csv`.

Before rebuilding a reviewed working database:

```bash
cp data/control_mapping.db data/control_mapping.review-backup.db
```

Do not commit review backups; they can contain reviewer identities or internal
notes. Move backups to an access-controlled location when notes contain sensitive
audit context.

## Adding mappings

1. Add target controls to `data/controls.csv` if needed.
2. Add mappings to `data/mappings.csv`.
3. Include relationship, confidence, rationale, status, and provenance.
4. Run `python3 scripts/validate.py`.
5. Run `python3 scripts/build.py`.
6. Run the full test suite.

Do not edit generated reports or the SQLite database to change canonical data.

## API summary

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/summary` | Counts by scope, status, and target |
| GET | `/api/frameworks` | Framework metadata |
| GET | `/api/controls?framework=ISO27001` | Control catalog |
| GET | `/api/mappings` | Search and filter mappings |
| GET | `/api/export.csv` | Export the filtered mapping result |
| GET | `/api/reviews` | Latest 100 review events |
| PATCH | `/api/mappings/{id}` | Record a review decision |

The application is designed for trusted local use. It does not implement user
authentication, TLS, multi-user concurrency controls, or role-based permissions.
Add those controls before any shared or internet-facing deployment.

