---
name: implementation
description: Implement approved requirements from requirements/ without changing the specification. Use when asked to build, implement, or fix behavior that a requirement ID governs, or any feature work in a project that has a requirements/ directory.
---

# Implement a requirement

Build what the approved specification says: no less, no more, and without
editing the specification to fit the code.

## 1. Establish what governs the work

Before writing code, collect the following and list it in your plan:

- **Requirement IDs.** Find them by ID if the user gave one, otherwise search
  `requirements/features/` for the behavior. Read each `<ID>.json` and
  `<ID>.feature` in full.
- **Status check.** Every requirement you implement must be
  `status: approved` with empty `open_questions`. If one is `draft`, stop and
  tell the user. Do not implement drafts, templates, or examples.
- **Invariants** listed in the record, from `requirements/domain/invariants.yaml`.
- **Contracts** listed in the record, from `requirements/contracts/`.
- **Constraints:** `requirements/architecture/principles.md` and the ADRs
  listed in `decisions`.
- **Quality gates:** `requirements/verification/quality_gates.yaml`.

If the user asks for behavior that no requirement covers, say so and offer to
write one with the `add-requirement` skill first. Small fixes that restore
already-specified behavior do not need a new requirement; cite the one they
restore.

## 2. Stop at decision points

Stop and ask, without guessing, when:

- a scenario's expected outcome is unclear or two artifacts disagree (for
  example the scenario says 404 and the contract says 400);
- the behavior needs a rule the requirement does not state, such as a limit,
  a timeout, or an ordering;
- satisfying the requirement would break an architecture constraint or an
  invariant.

Phrase each question so it can be answered in one line, and give the options
you see. While you wait, continue with any work the question does not affect.

## 3. Build test-first from the scenarios

1. Write or extend an automated test for each scenario, named or tagged with
   its scenario ID (for example `TestAUTH001_S03_LockedAccount`). Run it and
   watch it fail for the expected reason.
2. Implement the smallest change that makes the tests pass while following
   existing code conventions.
3. Add unit tests for the rules and invariants the scenarios do not pin down
   precisely, such as boundary values.
4. If a contract is involved, make sure the implementation matches it exactly:
   field names, status codes, required fields.

Do not:

- change a requirement, scenario, or contract to match your implementation;
- add behavior the requirement does not ask for, such as extra endpoints,
  options, or fields;
- mark tests as skipped or weaken assertions to get green.

If you find that the requirement itself is wrong, finish what you can, then
propose the specific requirement change to the user as a separate item.

## 4. Record traceability

Add or update the entry in `requirements/verification/traceability.yaml`:

```yaml
- id: AUTH-001
  implementation:
    - internal/auth/signin.go
  evidence:
    - kind: acceptance
      ref: tests/acceptance/auth_test.go#TestAUTH001
```

Add an `evidence` entry only for a test that exists and passes. Use the
verification kinds defined in `requirements/README.md`.

## 5. Verify and report

Run every gate in `quality_gates.yaml` with `required: true`, plus the tests
you added, plus `aint check` if it is not already a gate. `aint check` shows
the requirement as *in progress* until every required verification kind has
evidence. Then report:

```
Implemented: AUTH-001 (S01-S04)
Changed: <files>
Tests added: <test names, mapped to scenario IDs>
Gates: UNIT-TESTS pass, LINT pass (commands and results)
Outstanding: <required verification kinds with no evidence yet, open questions, follow-ups>
```

Report failures as failures. If a gate could not be run, say why.
