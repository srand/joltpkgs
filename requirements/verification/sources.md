# Check of the sources

PKG-002 rule 7: a source is checked when its version is added or updated, and
before the package becomes available. This is the check of 2026-12-30, of all
95 sources, which Claude Code made. The maintainer's look at it, and at the later
ones, is at the end.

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

## Files that the project publishes no hash or signature for

Compared on 2027-01-01 with the archive of the tag, by Claude Code:

- libmodbus 3.2.0: no file that both have differs.
- libffi 3.8.3: config.guess, config.sub and README.md differ, none of the
  library's code.
- numactl 2.0.19: the generated configure differs, and no other file that both
  have.
- libedit 20260512-3.1: has no public repository. Homebrew's formula has the same
  file with the same SHA-256.

The generated build files that only the uploaded files have weren't read.

## readline from GNU's mirrors

On 2027-01-01 readline 8.3 went from the tag's archive at git.savannah.gnu.org,
which answered most downloads with an error, to the release tarball. Claude Code
checked it: the signature is good, by GNU's keyring (Chet Ramey's key), and no
file that both archives have differs. The tarball lacks .gitignore and
examples/rlwrap-0.30.tar.gz. Robert Andersson approved the change on that
evidence the same day.

## Qt and the libraries it needs

Checked on 2027-01-01 by Claude Code:

- The 19 release tarballs of X.Org (libICE, libSM, libX11, libXau, libxcb, libXdmcp,
  libXext, libXfixes, libXi, libXrandr, libXrender, xcb-proto, xtrans and the six
  of xcb-util): every signature is good. 17 are by Alan Coopersmith, and libxcb's
  and xcb-proto's by Matt Turner, whose keys their accounts on
  gitlab.freedesktop.org list too. The tarballs weren't compared with the tags, nor
  the generated configure scripts read.
- qtbase 6.12.1: the tag's archive has the same files as Qt's release file, whose
  SHA-256 is the one that Qt publishes, except for .release-timestamp.
- wayland 1.26.0, wayland-protocols 1.50 and fontconfig 2.19.0: the archives of tags
  that are releases on gitlab.freedesktop.org. The tags are signed; the signatures
  weren't checked.
- libglvnd 1.7.1 and libxkbcommon 1.13.3: the archives of tags that are releases, on
  gitlab.freedesktop.org and GitHub. libxkbcommon's tag isn't signed, and no
  signature was seen on libglvnd's.

Robert Andersson accepted these 25 sources on 2027-01-01, on that evidence, in a
walk-through with Claude Code.

## LLVM

llvm 23.1.8 (2027-01-01): the archive of the tag, which is a GitHub release that isn't
a prerelease. The tag is signed by Tobias Hieta, and GitHub verified the signature.
Robert Andersson accepted it that day, on that evidence, in a walk-through with
Claude Code.

## The maintainer's check

Robert Andersson accepted all 102 sources on 2027-01-01, on the evidence above,
in a walk-through with Claude Code: the archives of tags, vulkan_headers'
included, which has nothing but the tag; the uploaded files with a signature or
a hash, pcre2's and libunwind's included; and the six with the weakest evidence,
capnproto, libedit, libffi, libmodbus, numactl and rapidjson.
