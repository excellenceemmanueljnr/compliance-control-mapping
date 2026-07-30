PRAGMA foreign_keys = ON;

CREATE TABLE frameworks (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    version TEXT NOT NULL,
    publisher TEXT NOT NULL,
    source_url TEXT NOT NULL
);

CREATE TABLE controls (
    id INTEGER PRIMARY KEY,
    framework_id TEXT NOT NULL REFERENCES frameworks(id),
    control_code TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    UNIQUE (framework_id, control_code)
);

CREATE TABLE mappings (
    id INTEGER PRIMARY KEY,
    source_control_id INTEGER NOT NULL REFERENCES controls(id),
    target_control_id INTEGER NOT NULL REFERENCES controls(id),
    relationship TEXT NOT NULL CHECK (relationship IN ('equivalent', 'partial', 'supporting')),
    confidence TEXT NOT NULL CHECK (confidence IN ('high', 'medium', 'low')),
    rationale TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('draft', 'reviewed', 'approved')),
    source TEXT NOT NULL,
    reviewed_on TEXT,
    CHECK (source_control_id <> target_control_id),
    UNIQUE (source_control_id, target_control_id)
);

CREATE TABLE review_events (
    id INTEGER PRIMARY KEY,
    mapping_id INTEGER NOT NULL REFERENCES mappings(id),
    previous_status TEXT NOT NULL,
    new_status TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    reviewed_on TEXT NOT NULL,
    CHECK (previous_status IN ('draft', 'reviewed', 'approved')),
    CHECK (new_status IN ('draft', 'reviewed', 'approved'))
);

CREATE INDEX idx_controls_code ON controls(control_code);
CREATE INDEX idx_controls_title ON controls(title);
CREATE INDEX idx_mappings_source ON mappings(source_control_id);
CREATE INDEX idx_mappings_target ON mappings(target_control_id);

CREATE VIEW mapping_crosswalk AS
SELECT
    m.id AS mapping_id,
    sf.name AS source_framework,
    sf.version AS source_version,
    sc.control_code AS source_control,
    sc.title AS source_title,
    tf.name AS target_framework,
    tf.version AS target_version,
    tc.control_code AS target_control,
    tc.title AS target_title,
    m.relationship,
    m.confidence,
    m.rationale,
    m.status,
    m.source AS mapping_source,
    m.reviewed_on
FROM mappings m
JOIN controls sc ON sc.id = m.source_control_id
JOIN frameworks sf ON sf.id = sc.framework_id
JOIN controls tc ON tc.id = m.target_control_id
JOIN frameworks tf ON tf.id = tc.framework_id;
