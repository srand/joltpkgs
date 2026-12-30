---
name: add-requirement
description: Write or change a requirement in requirements/ - structured record, Gherkin scenarios, contract and traceability updates. Use when asked to specify, capture, define, or change what the project should do, or when implementation is blocked on a missing or ambiguous requirement.
---

# Add or change a requirement

Turn a product request into a reviewable specification under `requirements/`.
This skill produces a specification, not code. Do not implement anything unless
the user separately asks for it.

A worked example of the finished output is in [`example/`](example/): one
requirement record and its scenarios. Read it before writing your first
requirement in a project.

## 1. Read before writing

Read these, in this order, and skip any that do not exist yet:

1. `requirements/README.md`: ID rules, file layout, lifecycle, verification kinds.
2. `requirements/product/`: vision (especially *out of scope*), personas, glossary.
3. `requirements/domain/`: entities and `invariants.yaml`.
4. `requirements/architecture/principles.md` and relevant ADRs.
5. Existing requirements in the same capability directory, plus a search
   across `requirements/features/` for the key nouns of the request.

If a matching requirement already exists, change that one; do not create a
duplicate. If the request falls under *out of scope*, say so before going
further.

## 2. Pin down the behavior

Fill in each of these. Mark each answer as **given** (the user said it) or
**assumed** (you inferred it):

- **Actor:** which persona or system performs the action?
- **Trigger:** what action or event starts the behavior?
- **Preconditions:** what must already be true?
- **Success:** what can the actor observe when it works?
- **Failures:** what happens on invalid input, missing permission, conflict,
  or unavailable dependency? Each one is a separate observable outcome.
- **Rules and limits:** numbers, formats, time windows, ordering.
- **Invariants:** which existing domain invariants apply? Does this introduce
  a new one that spans more than one requirement?
- **Interface:** does this add or change an API, event, or data shape?

Ask the user about every **assumed** item that would change observable
behavior: permissions, limits, error handling, data retention, anything
involving money or personal data. Ask the questions together in one short
list, not one at a time. If the user wants a draft without answering, put the
questions in `open_questions` and keep `status: draft`.

Never fill a gap with a plausible guess and present it as decided.

## 3. Write the requirement record

Create `requirements/features/<capability>/<ID>.json` from
`requirements/templates/requirement.json`:

- **ID:** the next free number for the capability (see the README). Never
  reuse a retired ID.
- **title:** a short statement of the behavior, not the feature name.
  Use "Sign in with email and password", not "Login".
- **intent:** who benefits and why, in one or two sentences.
- **rules:** each rule specific and testable on its own. "Lock the account
  after 5 failed attempts within 15 minutes", not "Prevent brute force".
- **verification.required:** pick from the fixed kinds. Functional
  requirements almost always need `acceptance`. Add `contract` if a contract
  changes and `security` for authentication, authorization, or sensitive data.
- **status:** `draft`. Only the user moves it to `approved`.

Describe externally observable behavior. Leave out implementation choices
(tables, classes, libraries) unless an accepted ADR imposes them.

## 4. Write the scenarios

Create `requirements/features/<capability>/<ID>.feature` from
`requirements/templates/scenario.feature`:

- Tag the feature `@<ID>` and each scenario `@<ID>-S<NN>`. Every scenario ID
  must appear in the record's `scenarios`, and every ID in `scenarios` must
  have a matching scenario.
- Write one scenario per distinct observable outcome: the success path and
  each failure from step 2.
- Use glossary terms. Use concrete example values ("5 failed attempts"),
  not vague ones ("too many attempts").
- Each `Then` must be observable from outside the system: a response, a
  message, a state another request can see. Never "the database contains".
- Keep each scenario to one `When`.

## 5. Update linked artifacts, only where needed

- **Contracts:** if the interface changes, edit the file in
  `requirements/contracts/`, add the requirement ID to `x-requirements`, and
  list the reference in the record's `contracts`.
- **Invariants:** if a rule must hold across requirements, add it to
  `requirements/domain/invariants.yaml` and reference its ID in `invariants`.
- **Glossary:** add any new domain term.
- **Traceability:** do not add an entry yet. That happens when implementation
  starts.

Do not add speculative endpoints, fields, or scenarios to make the
specification look complete.

## 6. Changing an approved requirement

- Keep the ID. Edit the record and scenarios in place.
- If the change alters observable behavior, set `status` back to `draft` and
  tell the user it needs re-approval.
- Never weaken a rule or delete a scenario to match existing code without the
  user explicitly agreeing to the behavior change.
- To remove behavior, set `status: retired` rather than deleting the file.

## 7. Check and report

Before finishing:

- [ ] `aint check` reports no errors. It validates the schema, scenario tags,
      cross-references, and placeholders. If `aint` is not installed, check
      these by hand against `requirements/schemas/requirement.schema.json`.
- [ ] No `<placeholder>` text remains in the `.feature` file.

Then report:

```
Requirement: AUTH-001 Sign in with email and password (draft)
Files: requirements/features/auth/AUTH-001.json, AUTH-001.feature, contracts/openapi.yaml
Scenarios: S01 success, S02 wrong password, S03 locked account
Assumptions: <assumed items the user has not confirmed>
Open questions: <list, or "none">
Checks run: <what you ran and the result; say "not validated" if nothing ran>
Next step: approve AUTH-001 to allow implementation.
```
