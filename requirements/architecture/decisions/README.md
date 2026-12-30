# Architecture decision records

One file per consequential decision, numbered in order:
`0001-use-postgres.md`, `0002-session-tokens.md`. The ID is `ADR-0001`.

Start from [`../../templates/adr.md`](../../templates/adr.md).

Write an ADR when a choice is hard to reverse, constrains future work, or
picks between reasonable alternatives (storage, framework, auth model, API
style, deployment target). Do not write one for routine code choices.

Never edit the decision of an accepted ADR. To change it, write a new ADR and
mark the old one `superseded by ADR-NNNN`.
