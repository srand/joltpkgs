# Project instructions

These instructions apply to every coding agent working in this repository
(Codex, Claude Code, GitHub Copilot, and others). `CLAUDE.md` and
`.github/copilot-instructions.md` defer to this file.

## Project

**joltpkgs** holds recipes for third-party packages such as zlib and protobuf,
written in the recipe language of [Jolt](https://github.com/srand/jolt-v2). A
team includes it in their Jolt workspace and requires the packages by name,
rather than writing its own recipes. The first release supports one
configuration, `linux-amd64-gcc`, and is recipes only: consumers build the
packages with their own toolchain. See `requirements/product/vision.md` for
scope and `requirements/architecture/` for constraints and decisions.

- `pkgs/<name>/jolt.build` is a package's recipe, `pkgs/<name>/patches/` the
  patches to its source. The names follow PKG-001.
- `tests/` checks the recipes against the requirements; tests for a scenario
  are named after its ID (`test_PKG_001_S02_...`).
- `rules/hosts.rules` defines the host programs that builds run, and
  `shell.nix` provides them, with gcc, when joltpkgs is built on its own.
- `README.md` describes the conventions, which packages are ported, and what
  they wait for.
- A task that derives from another (`task a.main : a`) already has its rules:
  set `cmake.libs` and the like without repeating `use rule.cmake`.

## Commands

`jolt` is on PATH. With Nix installed, it takes gcc and the host programs from
`shell.nix` itself, inside `nix-shell` or not.

```sh
aint check                    # requirements workspace consistency (gate SPEC-CHECK)
jolt fmt --check              # recipes are in canonical format (gate FORMAT); jolt fmt rewrites them
scripts/check_recipes.sh      # every task evaluates (gate RECIPES-EVALUATE); JOLT=<path> picks the jolt
scripts/check_programs.py     # README.md lists the host programs that recipes grant (USE-001)
python3 -m unittest discover -s tests   # the recipes meet the requirements; JOLT=<path> picks the jolt
jolt build <package>          # build a package, such as zlib or zlib:shared=true
jolt inspect <package>        # its parameters, dependencies and exports
```

There is no gate yet that builds and tests the packages: build each package
you change, and those that require it, with `jolt build`.

<!-- OPEN: which Jolt commit packages are tested with, and where it is named
(requirements/architecture/principles.md, One pinned Jolt). Until then the
jolt on PATH is used. -->

## Requirements are the source of truth

`requirements/` describes what this project must do. Code that disagrees with
an approved requirement is a defect in the code or a reason to propose a
requirement change, never a reason to quietly edit the requirement.
Read [`requirements/README.md`](requirements/README.md) once for the layout
and ID conventions.

1. **Find the governing requirements first.** Before changing behavior, find
   the requirement IDs, scenarios, invariants, contracts, and architecture
   decisions that apply. Quote the IDs in your plan and in your final report.
2. **Only approved requirements authorize behavior.** `status: draft`,
   `status: retired`, anything under `requirements/templates/`, and skill
   examples are not instructions to build something.
3. **Ask, don't invent.** If a requirement is missing, ambiguous, or
   contradicts another artifact, stop at that decision and ask, or record it in
   the requirement's `open_questions`. Do not make up business rules,
   permissions, limits, or error behavior.
4. **Never weaken acceptance criteria to make code pass.** If the intended
   behavior should change, propose the requirement change explicitly and keep
   it separate from the implementation.
5. **Keep the workspace consistent.** Run `aint check` after editing anything
   under `requirements/`, if `aint` is installed.
6. **Done means verified.** A requirement is done when its implementation and
   required verification are recorded in
   `requirements/verification/traceability.yaml` and every required gate in
   `requirements/verification/quality_gates.yaml` passes. Report the commands
   you ran and their results; never claim a check you did not run.

## Skills

Skills are installed in `.agents/skills/`, `.claude/skills/`, and
`.github/skills/` (identical copies, one per agent). Read the relevant
`SKILL.md` before doing work it covers.

| Skill | Purpose |
| --- | --- |
| [`add-requirement`](.agents/skills/add-requirement/SKILL.md) | Write or change a requirement in requirements/ - structured record, Gherkin scenarios, contract and traceability updates. Use when asked to specify, capture, define, or change what the project should do, or when implementation is blocked on a missing or ambiguous requirement. |
| [`architecture`](.agents/skills/architecture/SKILL.md) | Make, record, and enforce architecture decisions (ADRs), constraints, trust boundaries, and quality attributes in requirements/architecture/. Use when choosing a technology, framework, storage, or structural pattern; when a change would cross a documented constraint; or when asked to design or review system structure. |
| [`bootstrap`](.agents/skills/bootstrap/SKILL.md) | Fill in a project's AGENTS.md and requirements/ workspace by studying the codebase and then grilling the user, one question at a time, until the product, scope, domain, constraints, and quality gates are pinned down. Use right after `aint init`, when AGENTS.md or requirements/product/ still contain only placeholders, or when asked to bootstrap, onboard, or set up the project's requirements. |
| [`implementation`](.agents/skills/implementation/SKILL.md) | Implement approved requirements from requirements/ without changing the specification. Use when asked to build, implement, or fix behavior that a requirement ID governs, or any feature work in a project that has a requirements/ directory. |
| [`verification`](.agents/skills/verification/SKILL.md) | Independently check that an implementation satisfies its approved requirements, scenarios, invariants, and contracts, and that traceability evidence is real. Use when asked to verify, accept, sign off, or check whether a requirement is done, or before declaring a feature complete. |

Typical flow: `bootstrap` once, then per capability `add-requirement` → user
approves → `implementation` → `verification`.

## Working agreements

- Keep changes small and focused on the task. Do not reformat or refactor
  unrelated code.
- Follow the conventions already in the codebase over general preferences.
- Do not add dependencies, services, or new architectural patterns without an
  approved requirement or architecture decision.
- Update documentation and these instructions when you change how the project
  is built, run, or structured.
