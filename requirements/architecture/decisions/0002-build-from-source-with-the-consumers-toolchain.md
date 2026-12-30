# ADR-0002: Build packages from source with the consumer's toolchain

- **Status:** accepted
- **Date:** 2026-12-30
- **Requirements:** none yet; serves outcome O2 of the vision

## Context

Jolt builds the tasks of an included workspace in the configurations of the
workspace that includes it, so with the consumer's toolchain. The toolchain is
part of a job's fingerprint: a binary built with another gcc doesn't match. A
Jolt client uses one shared cache, and every cache requires a token.

## Decision

The first release is recipes only. A consumer builds a package from its
upstream source with their own toolchain, and gets it from their own local or
shared cache after that.

## Alternatives considered

- **A public cache of prebuilt packages now:** fingerprints wouldn't match
  consumers' toolchains, and the cache would take the place of a team's own.
- **Repackaging binaries others made:** they carry their own compiler runtime
  and build options, and can't be checked against the source.

## Consequences

Packages match the consumer's compiler, and there is no server to run. The
first build of a large package is slow. To be revisited when joltpkgs has its
own compiler and Jolt can use several shared caches.
