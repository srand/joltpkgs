# Domain model

## Entities

- **Package:** one third-party project at one version, as its directory
  `pkgs/<name>/` describes it. It has a pinned source, a license, one or more
  tasks that consumers require, and a state. The package maintainer owns it.
- **Test program:** a small program that uses a package as a consumer would,
  or, for a tool, a run of the tool itself. It belongs to one package. A C
  library's test program is written in C, as a C++ compiler links the maths
  library by itself and so hides that a package doesn't.
- **Package list:** the record of each package's state.
- **Revision:** a commit of joltpkgs, and so a set of package versions tested
  together. A consumer pins one.

A package may require other packages.

## Lifecycles

A package is in one of two states:

- **Candidate:** its recipe is in the repository, but it hasn't passed or no
  longer passes. It isn't listed as available, and consumers get no promise.
- **Available:** all of its package tasks build from a clean cache in every
  supported configuration, and its test program links and runs.

| From | To | When |
| --- | --- | --- |
| (new) | Candidate | Its recipe is added |
| Candidate | Available | It passes, and every package it requires is available |
| Available | Candidate | A change breaks it, and the maintainer takes the change anyway |
| Either | (removed) | Its recipe is deleted |

A change that breaks an available package isn't merged unless the same change
moves that package back to candidate. Both states live in `pkgs/`: a package's
files don't move when its state changes.

## Invariants

Rules that must always hold, across every feature, live in
[`invariants.yaml`](invariants.yaml), not in this file. Add an invariant there
when a rule spans more than one requirement or scenario; otherwise keep it in
the requirement's `rules`.
