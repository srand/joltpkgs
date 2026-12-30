# ADR-0001: One tested set of versions, no solver

- **Status:** accepted
- **Date:** 2026-12-30
- **Requirements:** none yet; serves outcomes O1 and O3 of the vision

## Context

Every available package has to pass its test in every supported configuration.
Each extra version of a package multiplies the combinations to test. Legacy
Jolt's packages had a `version` parameter; conda and pixi have version ranges
and a solver. The recipes here fix the version by the source's URL and hash.

## Decision

Each package has one version. A joltpkgs revision is a set of versions tested
together, and the revision a consumer pins does the job of a lock file. Where a
second major version is really needed, it is a package with its own name, such
as `openssl3`.

## Alternatives considered

- **A `version` parameter:** most combinations would never be tested.
- **Version ranges and a solver:** needed where binaries are built separately
  and matched afterwards, which isn't the case here.

## Consequences

One set to test, and nothing to resolve. A consumer can't mix versions from
different revisions: they override the package in their own workspace, and the
outcomes don't cover the result. Many requests for second versions would be a
sign that the decision is wrong.
