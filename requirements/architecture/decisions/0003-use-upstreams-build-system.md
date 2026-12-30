# ADR-0003: Use upstream's build system, not rewritten builds

- **Status:** accepted
- **Date:** 2026-12-30
- **Requirements:** none yet; serves outcome O3 of the vision

## Context

Jolt has rules that run CMake, Meson and autotools projects, and rules that
compile C and C++ sources directly. A package could use either.

## Decision

A recipe runs the project's own build system through Jolt's rules: CMake
before Meson before autotools, where a project has several.

## Alternatives considered

- **Rewriting each library as native Jolt C++ tasks:** autotools projects would
  cache and run in parallel better, but every update would mean redoing the
  build by hand, and the result could differ from what upstream tests.

## Consequences

An update is mostly a new URL and hash. Builds need the host programs that
upstream's build system runs, and some projects need patches to build in
Jolt's sandbox.
