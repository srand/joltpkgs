# Product vision

<!-- Context for agents and people. This file explains why the project exists;
it does not by itself authorize any feature. Keep it to a page. -->

## Problem

Teams that build with Jolt need third-party libraries such as zlib, protobuf
and OpenSSL. Jolt ships rules for building CMake, Meson and autotools
projects, but no packages. Each team therefore writes and maintains its own
recipes: finding the source and its hash, the build options, and the patches a
project needs to build in Jolt's sandbox. Teams moving from legacy Jolt lose
the packages that `jolt.pkgs` gave them.

Their compilers and tools still come from the machine or from a Nix shell.
Builds on differently set-up machines therefore can't share cached results,
and platforms without Nix have no equivalent.

joltpkgs solves the first problem first: third-party libraries. A complete
development environment, with compilers and tools from joltpkgs too, is the
direction after that. It is for Jolt users in general; its author is the first
of them.

## Outcomes

- **O1. Every listed package works.** Each package builds from a clean cache in
  every configuration joltpkgs supports, and a small test program that uses it
  links and runs; for a tool, the program itself runs. The target is 100%: a
  package that doesn't pass isn't listed as available.
- **O2. Using a package takes two edits.** On a machine with Jolt and a
  supported toolchain, a consumer adds the include and a `requires` entry, and
  their program builds and links. They need no recipe, patch or compiler flag
  of their own.
- **O3. A version update is checked by one command.** The maintainer changes
  the URL and hash, then runs one command that rebuilds and tests that package
  and every package that depends on it, and names what broke.

## In scope

First release:

1. One supported configuration: Linux amd64 with gcc. The outcomes above are
   promised for it alone.
2. Third-party packages: those with a recipe in `pkgs/` today, and openssl,
   curl, bzip2, libarchive, libevent, grpc and boost. openssl comes first, as
   curl, grpc, libarchive and libevent wait for it. A package that needs a change in Jolt it
   can't get in time moves to a later release rather than hold up the first.

Added after the first release:

- Qt, and the X11, Wayland, OpenGL and font libraries that it needs.
- LLVM's libraries and tools, without clang and lld.

## Out of scope

<!-- Say explicitly what this project will not do. Agents use this to avoid
building plausible but unwanted features. -->

### Not planned

- **A version solver, version ranges or a `version` parameter.** Each package
  has one version, and a joltpkgs revision is a set of versions tested
  together: the revision a consumer pins does the job of a lock file. Where a
  second major version is really needed, it is a package with its own name,
  such as `openssl3`. A consumer who overrides a package's version in their own
  workspace is outside what the outcomes promise.
- **Language runtimes as packages for consumers**, such as Node.js, Go, Rust
  and Java. Jolt has toolchains for those languages.
- **Installing packages outside a Jolt workspace**, as apt and Homebrew do.

### Later releases

Intended, but not in the first release. Each needs its own requirements before
it is built; don't build them on speculation.

- **Other configurations.** clang on Linux amd64, then macOS, Windows and
  arm64. Packages may happen to build there, but nothing is promised.
- **The rest of legacy Jolt's packages.** For example OpenCV and ffmpeg.
- **Prebuilt binaries.** The first release is recipes only: a consumer builds a
  package once, and gets it from their own local or shared cache after that. A
  public cache of prebuilt packages first needs a toolchain of joltpkgs' own,
  so that every consumer's fingerprints match, and a Jolt that can use more
  than one shared cache.
- **Tools from conda-forge.** Programs a build runs, such as cmake, downloaded
  as conda packages where joltpkgs has no recipe of its own. Tools only: never
  libraries that a consumer links. joltpkgs doesn't choose their versions; a
  lock file made by another program, such as pixi, would.
- **The full environment.** First joltpkgs' own compiler: gcc with its C
  library and binutils, so that a build needs none from the machine or Nix and
  every consumer's fingerprints match. Then the tools that builds run: cmake,
  ninja, make, meson, perl, python and the autotools. The command that puts
  packages on a developer's `PATH`, as `pixi shell` does, belongs to Jolt and
  its requirements; joltpkgs supplies the packages.
