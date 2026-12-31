# Check of the sources

PKG-002 rule 7: a source is checked when its version is added or updated, and
before the package becomes available. This is the check of 2026-12-30, of all
95 sources, which Claude Code made. The maintainer's own look at it is open.

## Tag archives

- Of the 77 tags, 57 are GitHub releases that aren't drafts or prereleases, and
  eigen's is a GitLab release.
- These tags have no such release, but the project publishes a file of the same
  version: freetype, libdrm, libgpiod, libpciaccess, libpng, libsocketcan,
  libwebp, libxml2, libxslt, xerces_c.
- vulkan_headers' tag is a commit named "Update for Vulkan-Docs 1.4.368".
  libyajl's web page names 2.1.0.
- The other seven came from uploaded files until this check, as libexpat and
  libjpeg_turbo did: dbus, json_c, libsodium, libtiff, ncurses, readline and
  xorg.xorgproto. In all nine, no file that is in both archives differs. The
  uploaded files of libsodium (by a key from keyserver.ubuntu.com), ncurses
  and readline had a good signature; the others' weren't checked.

## Uploaded files

| Source | Published | Result |
| --- | --- | --- |
| alsa_lib | Signature | Good, by the key on the project's site |
| bison, gmp, gperf, m4, mpc, mpfr | Signature | Good, by GNU's keyring; the keys of gmp and mpc have expired since |
| libseccomp | Signature | Good, by the key that the project's README names |
| libunwind (1.8.3), pcre2 | Signature | Good, by a key from keyserver.ubuntu.com, which carries the name of the person who made the release; the project's own word on the key wasn't found |
| mbedtls | SHA-256 | Same |
| sqlite | SHA3-256 of sqlite3.c | Same |
| capnproto, libedit, libffi, libmodbus, numactl | Nothing | Not checked. GitHub shows the hash of libffi's and libmodbus' files, which it takes itself: the same |

## Commits

- rapidjson: a commit of the project's master, of 2025-02-05. The last release,
  1.1.0, doesn't compile with GCC 15.

## Updates of 2026-12-30

Claude Code updated 34 packages after that check, and checked their sources:

- The 27 that use the tag's archive: every tag is a GitHub release that isn't a
  draft or prerelease, except for dbus' and libpciaccess', whose projects
  announce their releases elsewhere, and vulkan_headers', which has tags only.
- libseccomp and pcre2: the signature is good, by the same key as before.
- libunwind 1.10.0: the signature is good, by another key than 1.8.3's. It is the
  same maintainer's, and GitHub lists it on the account that made both
  releases. The tarball has no file that differs from the tag's.
- mbedtls and sqlite: the published hashes are the same.
- libffi: nothing published to check. GitHub's hash of the file is the same.
- capnproto: nothing published to check. No file of the tarball that the tag's
  archive has too differs from it.

## New packages

- bzip2 1.0.8 (2026-12-31): the archive of the tag, whose commit is the one of
  the tag at sourceware.org. No file that it and the release tarball both have
  differs, and the tarball's signature is good, by GNU's keyring.
- openssl 4.1.1 (2026-12-31): the archive of the tag, which is a GitHub release
  that isn't a prerelease.
- curl 8.24.0 (2026-12-31): the release tarball. Its signature is good, by the
  key on the maintainer's site, and curl.se has the same file. Only
  `curlver.h` and `tool_version.h`, which hold the version, differ from the
  tag's archive.
- libevent 2.1.13 and libarchive 3.8.12 (2026-12-31): the archives of the tags,
  which are GitHub releases that aren't prereleases.
- grpc 1.86.1 (2026-12-31): the archive of the tag, which is a GitHub release that
  isn't a prerelease. The three files of grpc-proto that a patch adds are the
  same as in the archive of the commit that gRPC's CMakeLists.txt names, whose
  SHA-256 is the one that it gives.
- boost 1.93.0 (2026-12-31): the project's release archive for CMake, whose
  SHA-256 is the one that the project publishes beside it.
