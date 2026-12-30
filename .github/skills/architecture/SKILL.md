---
name: architecture
description: Make, record, and enforce architecture decisions (ADRs), constraints, trust boundaries, and quality attributes in requirements/architecture/. Use when choosing a technology, framework, storage, or structural pattern; when a change would cross a documented constraint; or when asked to design or review system structure.
---

# Architecture decisions and constraints

Architecture records *how the system is shaped and why*. It is separate from
product behavior, which lives in the requirements.

## Before proposing a structural change

1. Read `requirements/architecture/principles.md` and every ADR in
   `requirements/architecture/decisions/` that touches the area.
2. List the requirements and quality attributes the change serves. If none,
   ask why the change is needed.
3. Check for conflicts with hard constraints. If there is a conflict, surface
   it with its impact. Do not work around a constraint silently.

## Choosing

- Prefer the simplest design that meets the stated requirements and quality
  attributes. Do not design for hypothetical future needs.
- Prefer what the project already uses over new dependencies or patterns.
- Compare at least two real alternatives, including "do nothing" or "extend
  what exists" where that is plausible.
- For each option, state the cost in operations, complexity, lock-in, and
  security.

## Writing an ADR

Write one when a decision is hard to reverse, constrains future work, or
picks between reasonable alternatives. Do not write one for routine code
choices.

1. Copy `requirements/templates/adr.md` to
   `requirements/architecture/decisions/NNNN-short-slug.md` using the next
   number.
2. Fill in context (facts and forces), decision (one or two sentences, then
   detail), alternatives with the reasons they were rejected, and
   consequences, including how you would know the decision was wrong.
3. Set the status to `proposed`. Only the user accepts it.
4. Link the ADR from affected requirements (`decisions`) and, if it creates a
   lasting rule, add the rule to `principles.md`.

Never rewrite the decision of an accepted ADR. Supersede it with a new ADR and
mark the old one `superseded by ADR-NNNN`.

## Security and failure behavior

For any change that touches a trust boundary, make these explicit in the ADR
or the relevant contract:

- where untrusted input enters and where it is validated;
- who is authenticated, and how authorization is checked;
- which data is sensitive and how it is stored, logged, and transmitted;
- what happens when a dependency is slow, unavailable, or returns garbage.

## Report

State the decision or recommendation, the alternatives considered, the
requirements and constraints it affects, and the files changed. Mark the ADR
as proposed and pending approval.
