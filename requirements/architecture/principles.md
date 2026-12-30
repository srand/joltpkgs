# Architecture principles and constraints

<!-- Record only what the project has actually chosen. Each entry should say
whether it is a hard constraint or a preference, and why. Link the ADR when
one exists. Delete sections that do not apply. -->

## Hard constraints

- **Reference toolchain.** Packages are tested, and promised to work, with the
  gcc 16.2.0 and glibc of the pinned `shell.nix`, in `linux-amd64-gcc`. Other
  versions of gcc may work but aren't promised. musl isn't covered.
- **One pinned Jolt.** Packages are tested with one Jolt commit that joltpkgs
  names. Updating it is a change like any other: every package is tested
  before it is merged. From Jolt's first release, a released version takes the
  commit's place.
- **Built from source.** A package is built from its upstream source, never
  from a binary someone else made. Tools from conda-forge, a later release,
  would be an exception with its own requirement.
- **Jolt as it is.** Recipes use only Jolt's recipe language and its public
  rules. joltpkgs carries no modified Jolt.
- **Declared host programs.** The host programs a build needs come from
  `shell.nix`, and the recipe that uses one declares it.
- **Works when included.** In another workspace, joltpkgs works without its
  own `shell.nix`: the consumer provides the compiler and the host programs.
- **License.** joltpkgs' own files are under the MIT license (`LICENSE`). A
  patch follows the license of the library it changes, and each packaged
  library keeps its own.

## Preferences

- Use the project's own build system, CMake before Meson before autotools,
  rather than a rewritten build.
- Patch only what stops the package from building in Jolt, and say why in the
  recipe. Don't change what the library does.
- When Jolt lacks something, propose it to Jolt first. Work around it in the
  recipe only if the package can't wait.
- Download the archive of the project's tag rather than a release file it
  uploaded, unless the build needs something only the file has, such as a
  generated `configure`. An uploaded file can hold code that isn't in the
  project's repository, as xz's did in 2024, and nobody would notice; if the
  bytes of a tag's archive change, the hash fails the build.
- Build static libraries by default, and shared ones with `shared = true`.

## Quality attributes

- 100% of available packages pass their test in every supported configuration
  (CATALOG-INV-002).
- Testing the same commit twice from a clean cache gives the same result for
  every package. A package whose test is unreliable goes back to candidate.

<!-- OPEN: time limits for testing one package with everything that depends on
it, and for testing every package from a clean cache. Measure a full run once
openssl, grpc and boost are in, then set them. -->

## Trust boundaries and sensitive data

joltpkgs has no users who sign in and holds no personal data. The untrusted
input is upstream source, which every consumer links.

- Every download is over HTTPS and pinned by its SHA-256 (PKG-INV-001).
- When a version is added or updated, and before a package becomes available,
  the maintainer checks its source (PKG-002). For the archive of a tag: that
  the tag is the release the project announced. For an uploaded file: its hash
  or signature against the one the project publishes.
- Only the maintainer merges to the main branch. Contributions arrive as pull
  requests, and changed URLs, hashes and patches are reviewed by a person.
- The repository holds no credentials.
