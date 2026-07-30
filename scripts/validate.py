#!/usr/bin/env python3
"""Validate canonical framework, control, and mapping source data."""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RELATIONSHIPS = {"equivalent", "partial", "supporting"}
CONFIDENCE = {"high", "medium", "low"}
STATUSES = {"draft", "reviewed", "approved"}


def rows(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def validate() -> list[str]:
    errors: list[str] = []
    frameworks = rows("frameworks.csv")
    controls = rows("controls.csv")
    mappings = rows("mappings.csv")
    framework_ids = {row["id"] for row in frameworks}
    control_keys = {(row["framework_id"], row["control_code"]) for row in controls}
    if len(framework_ids) != len(frameworks):
        errors.append("framework IDs must be unique")
    if len(control_keys) != len(controls):
        errors.append("framework/control code pairs must be unique")
    for line, control in enumerate(controls, start=2):
        if control["framework_id"] not in framework_ids:
            errors.append(f"controls.csv:{line}: unknown framework")
        if not all(control.get(key, "").strip() for key in
                   ("framework_id", "control_code", "title", "summary")):
            errors.append(f"controls.csv:{line}: required value is blank")
    pairs = []
    targets: dict[str, set[str]] = {}
    for line, mapping in enumerate(mappings, start=2):
        source = (mapping["source_framework"], mapping["source_control"])
        target = (mapping["target_framework"], mapping["target_control"])
        pairs.append((source, target))
        if source not in control_keys or target not in control_keys:
            errors.append(f"mappings.csv:{line}: references unknown control")
        if mapping["source_framework"] != "ISO27001":
            errors.append(f"mappings.csv:{line}: source must be ISO27001")
        if mapping["target_framework"] == "ISO27001":
            errors.append(f"mappings.csv:{line}: target must not be ISO27001")
        if mapping["relationship"] not in RELATIONSHIPS:
            errors.append(f"mappings.csv:{line}: invalid relationship")
        if mapping["confidence"] not in CONFIDENCE:
            errors.append(f"mappings.csv:{line}: invalid confidence")
        if mapping["status"] not in STATUSES:
            errors.append(f"mappings.csv:{line}: invalid status")
        if not mapping["rationale"].strip() or not mapping["source"].strip():
            errors.append(f"mappings.csv:{line}: rationale and source are required")
        targets.setdefault(mapping["source_control"], set()).add(mapping["target_framework"])
    duplicates = [pair for pair, count in Counter(pairs).items() if count > 1]
    if duplicates:
        errors.append(f"duplicate mapping pairs: {duplicates}")
    expected = {"NISTCSF", "CIS", "SOC2"}
    for control in sorted(
        code for framework, code in control_keys if framework == "ISO27001"
    ):
        missing = expected - targets.get(control, set())
        if missing:
            errors.append(f"{control}: missing target frameworks {sorted(missing)}")
    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1
    print("Canonical data validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

