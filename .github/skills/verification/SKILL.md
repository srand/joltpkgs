---
name: verification
description: Independently check that an implementation satisfies its approved requirements, scenarios, invariants, and contracts, and that traceability evidence is real. Use when asked to verify, accept, sign off, or check whether a requirement is done, or before declaring a feature complete.
---

# Verify against requirements

Judge the implementation against the specification, not against what the
code or its author intended. Assume nothing is done until you have evidence.

## 1. Scope

List the requirement IDs being verified. For each one, read the record,
the `.feature` file, the referenced invariants and contracts, and its
`traceability.yaml` entry. A requirement that is not `approved` cannot be
accepted; report that and stop for that ID.

## 2. Check each requirement

Work through this checklist per requirement and note pass, fail, or not
checked for every line:

- [ ] **Scenarios:** every scenario ID has an automated test (or documented
      manual check) that exercises it. Read the test. Does it actually assert
      the `Then` outcome, or only that something ran?
- [ ] **Rules:** each rule in `rules` is enforced. Test the boundaries: the
      5th versus 6th attempt, exactly at the time limit, empty and maximum
      inputs.
- [ ] **Failures:** rejection and error cases return the specified outcome
      and do not leak internal details.
- [ ] **Invariants:** referenced invariants hold, including on failure
      paths and partial writes.
- [ ] **Contracts:** the implementation matches the contract exactly: paths,
      methods, status codes, field names and types, required versus optional.
      Flag any behavior the contract does not describe.
- [ ] **Authorization:** actors without permission are refused, if the
      requirement involves permissions.
- [ ] **Evidence:** every kind in `verification.required` has an evidence
      entry, and each `ref` points to a test that exists and passes now.
- [ ] **Spec integrity:** compare the history (`git log -p -- requirements/`).
      Were rules, scenarios, or contracts edited in the same change as the
      implementation? Any weakening is a finding.

## 3. Run the checks

Run `aint check` first: it catches broken references, missing evidence
files, and mismatched scenario tags, and lists which required verification
kinds lack evidence. Then run the tests that the evidence references and every
required gate in `requirements/verification/quality_gates.yaml`. Record each exact command and
its result. Never mark a check as passed without running it. If something
cannot be run (missing service, credentials), say so explicitly.

## 4. Record and report

Correct `traceability.yaml` where it is wrong: remove evidence that does not
exist or does not test what it claims. Do not add evidence for checks you did
not run.

Report per requirement:

```
AUTH-001: NOT DONE
  S01 pass   S02 pass   S03 FAIL (lock not applied on 5th failure; signin_test.go#TestLockout asserts 6)
  S04 not covered (no test)
  Contract: createSession returns 401 for locked account; contract says 423
  Evidence missing: security
  Commands: go test ./... -> 1 failure
```

A requirement is **DONE** only when every line above passes. Otherwise it is
**NOT DONE**, with the specific gaps listed.
