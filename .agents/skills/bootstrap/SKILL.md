---
name: bootstrap
description: Fill in a project's AGENTS.md and requirements/ workspace by studying the codebase and then grilling the user, one question at a time, until the product, scope, domain, constraints, and quality gates are pinned down. Use right after `aint init`, when AGENTS.md or requirements/product/ still contain only placeholders, or when asked to bootstrap, onboard, or set up the project's requirements.
---

# Bootstrap a project

`aint init` leaves placeholders. Your job is to replace them with decisions the
user actually made, so every later agent works from facts instead of guesses.

You do this by interviewing the user relentlessly until you share an
understanding of the project, not by writing plausible prose. A short file the
user has confirmed beats a long one you invented.

## Rules of the interview

1. **Read before you ask.** If the codebase, README, CI config, or git history
   can answer a question, read it instead of asking. Ask the user only for
   intent, priorities, and decisions, or to confirm what you inferred.
2. **One question per message.** Never send a list of questions. Wait for the
   answer before asking the next one.
3. **Always recommend.** Every question carries your recommended answer and a
   one-line reason grounded in what you found. The user should be able to
   reply "yes" to most questions.
4. **Walk the decision tree in order.** Settle decisions that others depend on
   first: users before scope, scope before capabilities, capabilities before
   domain. When an answer opens a branch, follow it to the end before moving
   on.
5. **Don't accept vague answers.** "Fast" becomes "p95 under 300 ms".
   "Admins" becomes who exactly and what they can do. "Secure" becomes which
   data and which threat. Ask a follow-up until the answer is testable or the
   user explicitly declines.
6. **Call out contradictions.** If an answer conflicts with an earlier answer
   or with the code, quote both and ask which one holds.
7. **"Skip" and "don't know" are fine.** Record the question as an open item
   in the relevant file (`<!-- OPEN: ... -->`) and move on. Do not fill the gap
   yourself.
8. **The user can stop any time.** If they say "enough", write what is
   settled, list what is not, and stop.

Format each question like this:

```
[Scope 3/4] Out of scope
Should the first release support more than one organization per installation?

Recommended: No. The schema has no tenant column, and adding multi-tenancy
later is cheaper than building it halfway now. Listing it as out of scope
keeps agents from adding tenant fields on speculation.
```

## Step 0: Reconnaissance (no questions yet)

Read, as far as each exists:

- `README*`, `docs/`, and any existing `AGENTS.md`, `CLAUDE.md`, or
  `.github/copilot-instructions.md` content
- build and dependency files (`go.mod`, `package.json`, `pyproject.toml`,
  `Cargo.toml`, `Makefile`, `Dockerfile`, ...)
- CI workflows (`.github/workflows/`, `.gitlab-ci.yml`, ...), which show the
  real build, test, and lint commands
- the source tree layout, the entry points, and the test layout
- `git log --oneline -30` and the contributors
- the current contents of `requirements/`

Decide whether the project is **greenfield** (little or no code) or
**brownfield** (existing behavior to capture). Then send one message with:

- a five-line summary of what you found;
- the topics you will cover (the list below), noting which ones you can mostly
  infer from the code;
- the first question.

## Step 1: Interview, in this order

After each topic, summarize the settled answers in a few lines, get a "yes",
and **write that file immediately**, so nothing is lost if the session stops.

| # | Topic | Pin down | Writes |
|---|---|---|---|
| 1 | Problem | Who has what problem today, and what it costs them | `product/vision.md` (Problem) |
| 2 | Users | Each user group: role, goal, constraints. Who is *not* a user | `product/personas.md` |
| 3 | Outcomes | Two or three measurable signs of success | `product/vision.md` (Outcomes) |
| 4 | Scope | What is in. Push hard on what is *out*: name tempting adjacent features and ask about each one | `product/vision.md` (In/Out of scope) |
| 5 | Capabilities | The list of capabilities, each with an upper-case code (`AUTH`) and a directory slug (`auth`) | Capability list in `requirements/features/README.md` |
| 6 | Domain | Core entities, their owners, lifecycles and states, and rules that must always hold | `domain/README.md`, `domain/invariants.yaml` |
| 7 | Language | Terms that are ambiguous or overloaded; pick one word per concept | `product/glossary.md` |
| 8 | Constraints | Platforms, language, hosting, regulations, compatibility; hard versus preference | `architecture/principles.md` |
| 9 | Trust and data | Where untrusted input enters, how authentication and authorization work, which data is sensitive | `architecture/principles.md` |
| 10 | Quality attributes | Latency, availability, scale, accessibility; numbers only | `architecture/principles.md` |
| 11 | Past decisions | Consequential choices already made (database, framework, auth); record each as an accepted ADR only with the user's confirmation | `architecture/decisions/NNNN-*.md` |
| 12 | Commands and gates | Build, test, lint, and run commands (inferred from CI, then confirmed); which are required gates | `AGENTS.md` (Project, Commands), `verification/quality_gates.yaml` |

Paths in the table are relative to `requirements/`, except `AGENTS.md`.

Topics 1-4 nearly always need the user. Topics 8 and 12 can be mostly inferred
from the code; there, ask the user to confirm and fill gaps. Skip a topic only
if it truly does not apply (for example a library with no users other than
developers), and say that you are skipping it.

For gates, always include the workspace check if `aint` is available:

```yaml
- id: SPEC-CHECK
  description: Requirements workspace is consistent.
  command: [aint, check]
  required: true
```

## Step 2: Existing behavior (brownfield only)

Ask once: "Should I draft requirements for the existing behavior, capability
by capability?" Recommend yes for projects with real users.

If yes, for one capability at a time:

1. Read the code and tests for it.
2. Write `requirements/features/<cap>/<ID>.json` and `.feature` files with
   `status: draft` (see the `add-requirement` skill for the format).
   Describe what the code *does*, and put each behavior that looks
   unintentional or questionable in `open_questions`.
3. Show the user a short summary and ask whether it is right. Correct it, but
   keep it `draft`. Approval is a separate, explicit step.

Stop after the capabilities the user cares about most. This does not need to
be exhaustive.

## Step 3: Finish

1. Remove the placeholder comments that the interview has answered. Leave
   `<!-- OPEN: ... -->` markers for skipped items.
2. Delete `requirements/contracts/openapi.yaml` if the project has no HTTP API
   (confirm first).
3. Run `aint check` if available and fix what it reports.
4. Report:

```
Bootstrapped: <project name>
Written: <files changed>
Capabilities: AUTH (auth), BILLING (billing), ...
Gates: SPEC-CHECK, UNIT-TESTS, LINT
Open items: <each OPEN marker, with its file>
Draft requirements: <IDs, if brownfield>
Next: review the drafts, or use add-requirement for the first new capability.
```
