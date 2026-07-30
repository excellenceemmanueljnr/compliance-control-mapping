# Mapping methodology

## Objective

The crosswalk identifies meaningful conceptual overlap between an ISO/IEC
27001:2022 Annex A source control and a target-framework outcome, control, or
criterion. It is an aid to scoping and evidence reuse, not a statement of
one-for-one compliance.

## Relationship scale

| Value | Meaning |
|---|---|
| `equivalent` | The target expresses substantially the same objective and scope. Use sparingly. |
| `partial` | The controls materially overlap, but either control has requirements not covered by the other. |
| `supporting` | The target helps implement or evidence part of the source control but is narrower or indirect. |

## Confidence scale

| Value | Meaning |
|---|---|
| `high` | Direct textual and objective overlap; limited reviewer judgment required. |
| `medium` | Defensible overlap with a notable scope, abstraction, or terminology difference. |
| `low` | Indirect relationship requiring organization-specific interpretation. |

## Review workflow

1. A mapper records a candidate as `draft` with an explicit rationale.
2. A reviewer compares both normative sources, confirms versions, and changes the
   record to `reviewed`.
3. The control owner or audit lead decides whether the mapping is fit for the
   organization's use case and marks it `approved`.
4. Re-review mappings when a framework version, scope, system, or risk profile
   changes.

## Quality rules

- Map controls at the most specific practical level.
- Do not infer operating effectiveness from a semantic match.
- Do not mark a relationship `equivalent` when either side contains material
  unmatched requirements.
- Record multiple target controls when they collectively cover an ISO control.
- Keep summaries original and concise; consult licensed normative text during
  review.
- Treat blank `reviewed_on` values as not independently reviewed.

## Phase 1 status

All initial records are intentionally `draft`. No record is marked `equivalent`,
because the selected frameworks use different objectives, granularity, and
assessment models.

