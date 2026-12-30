# Users and stakeholders

<!-- One short section per user group. Permissions belong in requirements,
not here. -->

## Package consumer

- **Who:** a developer whose Jolt workspace includes joltpkgs.
- **Goal:** add `requires = [zlib]` to a task and have the library build and
  link the first time.
- **Constraints:** knows Jolt, but not how the library is built. Builds in
  their own workspace's configurations and toolchain, and may be on a
  restricted network.

## Package maintainer

- **Who:** someone who adds, updates or patches recipes in joltpkgs. Today
  that is the project's author.
- **Goal:** update a version or add a package, and know that it works without
  testing every package by hand.
- **Constraints:** little time per package. Has to know the recipe language
  and the upstream project's build system.

## Not users

- People who don't use Jolt. joltpkgs isn't a general system package manager
  like apt or Homebrew.
- The upstream projects that are packaged. They aren't expected to know about
  joltpkgs or to support it.
