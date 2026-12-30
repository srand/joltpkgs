# Requirements workspace

This directory is the source of truth for what the project must do. Code,
tests, and contracts follow from it, not the other way round.

## Layout

| Path | Holds | Format |
| --- | --- | --- |
| `product/` | Vision, users, glossary: the *why* and shared language | Markdown |
| `domain/` | Entities, lifecycles, and cross-cutting invariants | Markdown + `invariants.yaml` |
| `features/<capability>/` | One requirement record and one scenario file per requirement | JSON + Gherkin |
| `contracts/` | Machine-readable interfaces (APIs, events, data) | OpenAPI, AsyncAPI, JSON Schema |
| `architecture/` | Constraints, quality attributes, decision records (ADRs) | Markdown |
| `verification/` | Quality gates and requirement-to-evidence traceability | YAML |
| `schemas/` | JSON Schemas for the structured files above | JSON Schema 2020-12 |
| `templates/` | Copy-from starting points. **Not requirements.** | |

## IDs

IDs are the join key between every artifact. They are stable: never reuse or
renumber an ID, even after the requirement is retired.

| Kind | Pattern | Example |
| --- | --- | --- |
| Requirement | `<CAP>-<NNN>` | `AUTH-001` |
| Scenario | `<CAP>-<NNN>-S<NN>` | `AUTH-001-S02` |
| Invariant | `<CAP>-INV-<NNN>` | `AUTH-INV-001` |
| Decision | `ADR-<NNNN>` (file `architecture/decisions/NNNN-slug.md`) | `ADR-0003` |
| Quality gate | `UPPER-KEBAB` | `UNIT-TESTS` |

`<CAP>` is a short upper-case code for the capability (`AUTH`, `BILLING`), and
the capability directory uses the matching lower-case slug
(`features/auth/`). Pick the next free number within the capability.

## Files per requirement

```
features/auth/
  AUTH-001.json      # structured record, validated by schemas/requirement.schema.json
  AUTH-001.feature   # Gherkin; feature tagged @AUTH-001, each scenario tagged with its scenario ID
```

The scenario IDs listed in the JSON record must match the scenario tags in the
`.feature` file exactly.

## Lifecycle

`draft` → `approved` → `retired`

- **draft**: being written or has open questions. Must not be implemented.
- **approved**: a person has explicitly approved the written behavior.
  `open_questions` is empty. This is the only status that authorizes
  implementation.
- **retired**: no longer intended behavior. Keep the file so the ID stays
  reserved; remove the matching implementation and tests.

Changing an approved requirement is a normal change: edit the record and
scenarios in a reviewable commit, set it back to `draft` if the change needs
re-approval, and update traceability.

## Verification kinds

`verification.required` in a requirement and `kind` in traceability evidence
use this fixed vocabulary:

| Kind | Means |
| --- | --- |
| `unit` | Automated test of a unit in isolation |
| `integration` | Automated test across real components (database, network, filesystem) |
| `acceptance` | Automated test that executes the requirement's scenarios end to end |
| `contract` | Automated check that the implementation conforms to a file in `contracts/` |
| `security` | Security-focused test or scan |
| `performance` | Load, latency, or resource test against a stated threshold |
| `manual` | Documented manual check; evidence names who checked what, and when |

## Traceability

`verification/traceability.yaml` records, for each implemented requirement,
where it is implemented and the evidence for each required verification kind.
It does not repeat the requirement's status, scenarios, or contracts; those
live in the requirement record. A requirement is **done** when every kind in
its `verification.required` has at least one evidence entry and the required
quality gates pass.

## Validation

Run `aint check` from the project root. It validates every structured file
against `schemas/`, then checks what a schema cannot:

- file names match IDs, and each capability directory uses one ID prefix;
- scenario IDs in each record match the tags in its `.feature` file;
- referenced invariants, ADRs, and contracts exist;
- traceability only covers approved requirements, and its implementation and
  evidence paths exist;
- no `TEMPLATE` placeholder text is left in a requirement.

It ends with a summary of which approved requirements are done, in progress,
or not started. It exits non-zero on errors, and with `--strict` on warnings
too. Add it as a required gate in `verification/quality_gates.yaml`.
