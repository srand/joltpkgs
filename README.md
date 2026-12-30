# joltpkgs

Package recipes for [Jolt](../jopp), ported from legacy Jolt's `jolt.pkgs`
to the recipe language. Each package downloads its sources, pinned by their
SHA-256, and builds them with the package's own build system.

## Using the packages

Include this directory in your workspace and require the tasks by name:

```jolt
# jolt.workspace
workspace {
  default_config = linux-amd64-gcc
  include        = ["third_party/joltpkgs"]
}
```

```jolt
task app {
  use rule.cxx.executable
  requires    = [fmt, virtual.zlib { pic = true }]
  cxx.sources = ["main.cpp"]
}
```

The packages are built in your workspace's configurations. Task names are
unique across a workspace and the workspaces it includes, so your own tasks
can't use the name of a package.

## Building the packages on their own

`jolt.workspace` names `shell.nix`, so with Nix installed `jolt build zlib`
gets gcc and every host program from that shell, inside `nix-shell` or not.
A workspace that includes this one provides them itself: only the
`jolt.workspace` at the root of a build names the Nix shell.

## Conventions

- One directory per package, `pkgs/<name>/jolt.build`, named after the
  package's main task with each dot as `_`: `google.test` is in
  `pkgs/google_test`.
- `<name>.src` downloads the sources with `rule.http.get`, and is internal: it
  may be renamed or removed at any time. `<name>` builds
  them with `rule.cmake`, `rule.meson` or `rule.autotools`.
- `rules/hosts.rules` defines the programs of the machine that the builds
  run besides the toolchain: `rm`, `sed`, `nm`, `python3`, `gperf`, `nasm`
  and `uname`. A package grants them to its jobs with `use host.<name>`.
- Every `rule.autotools` package whose `configure` comes from libtool passes
  `lt_cv_sys_max_cmd_len=1572864` (see "What Jolt would need").
- Task names are the legacy names with `-` written as `_` and `/` as `.`:
  `c-ares` is `c_ares`, `google/test` is `google.test`, `virtual/zlib` is
  `virtual.zlib`. A `+` becomes `p`. bzip2, which legacy called `libbzip2`,
  will be `bzip2`. A package that legacy didn't have has the project's own
  name, in lower case.
- The version is fixed by the download's URL and SHA-256. Legacy Jolt's
  `version` parameter is gone: change both to build another version.
- The parameters `shared` and `pic` are kept, with their legacy defaults.
  A package passes them on to the packages it requires.
- `virtual/compiler` requirements are gone: the configuration's toolchain
  compiles everything.
- Only Linux is ported. `rule.cmake` doesn't build with msvc, so the
  Windows-specific parts of the legacy recipes are left out.

## Ported

Built with `rule.cmake`:

abseil, blake3, brotli, c_ares, can_utils, capnproto, catch2 (and
catch2.main), cjson, cli11, cxxopts, dbus, doctest, double_conversion,
eigen, fastfloat, flatbuffers, fmt, freetype, gflags, glog,
google.benchmark, google.test (and google.test.main, google.mock.main),
hdf5, hiredis, inja, json_c, jsoncpp, libexpat, libjpeg_turbo, libogg,
libpng, libtiff, libuv, libvorbis, libwebp, libxml2, libxslt, libyajl, lz4,
magic_enum, mbedtls, ng_log, nghttp2,
nlohmann.json, nng, onetbb, openjpeg, patchelf, pcre2, protobuf (and
protobuf.lib, protobuf.lib_lite, protobuf.lib_compiler), protobuf_c,
pugixml, pybind11, rapidjson, re2, re2c, simdjson, spdlog, tomlplusplus,
vulkan_headers, wolfssl, xerces_c, xz, yaml_cpp, zlib, zlib_ng, zstd and
virtual.zlib.

Built with `rule.meson`:

harfbuzz, lcms2, libdrm, libgpiod, libpciaccess, libva and xorg.xorgproto.

Built with `rule.autotools`:

alsa_lib, bison, gmp, gperf, libedit, libfastjson, libffi, libmodbus,
libseccomp, libsocketcan, libsodium, libunwind, libyaml, m4, mpc, mpfr,
ncurses, numactl, readline and sqlite.

Header-only, without a build: cista.

All of them parse, are in canonical format (`jolt fmt --check`) and
evaluate (`jolt inspect`). These have been built with `linux-amd64-gcc`:

- abseil, blake3, capnproto, eigen, freetype, libpng, libxml2, lz4,
  mbedtls, openjpeg, pcre2, protobuf, protobuf_c and zlib; a C++ program
  linking eigen, freetype, libxml2, openjpeg, pcre2, lz4, blake3 and
  mbedtls builds and runs.
- alsa_lib, cista, dbus, gmp, libexpat, libffi, libfastjson, libjpeg_turbo,
  libmodbus, libseccomp, libsocketcan, libsodium, libunwind, libyaml,
  ncurses, numactl, readline and sqlite; a C++ program linking all of them
  builds and runs. bison, gperf, m4, numactl, sqlite3 and tic run.
- libwebp and zstd.
- With a jolt that has jopp's fixes of 2026-12-13 (the autotools build
  job's include directories, URLs in CMake commands): libedit, libtiff,
  mpfr and xz; a C++ program linking mpfr, gmp, libedit and libtiff builds
  and runs.

mpc doesn't build yet (see "Known differences"). The others haven't been
built yet.

### Patched sources

Some packages patch their downloaded sources with `rule.patch`, from the
files in `pkgs/<name>/patches`, where a project does something a Jolt build
doesn't allow:

- **capnproto** doesn't compile the install's absolute include directory
  into capnp as a standard import path.
- **libpng** doesn't make the unversioned `libpng.a`/`libpng.so` links, which
  a post-build step writes beside the library, outside the edge's outputs.
- **lz4** and **protobuf_c** get a top-level `CMakeLists.txt` that builds
  the project in `build/cmake` or `build-cmake`, which reads the
  directories above it. lz4 also doesn't make the `lz4cat` and `unlz4`
  links, which custom targets make. protobuf_c's plugin builds against
  protobuf 33 and later, and generates its `.pb.cc` with a custom command.
- **pcre2** doesn't remove `config.h` and `pcre2.h` from its source
  directory.
- **gmp** and **numactl** don't run `/usr/bin/file` in `configure`, which
  the libtool of their release tarballs does on x86_64 Linux to tell 32-bit
  from 64-bit. libyaml uses its tag's archive instead, which has no
  `configure`: `rule.autotools` runs `autoreconf` with the shell's newer
  libtool.

### Known differences from the legacy packages

- **abseil, hdf5, xerces_c** don't set `cmake.libs`: C/C++ tasks that
  require them get their headers but link nothing. CMake and pkg-config
  projects find the libraries in the installed tree. Abseil's libraries
  need a link order, which is easiest to take from a first build. This also
  affects C/C++ tasks that link `protobuf.lib` or `re2` statically.
- **libxml2** exports `include/libxml2` as well, which legacy left to the
  consumer.
- **hiredis** and **nng** are built without TLS, until openssl is ported
  (nng could use mbedtls, which is).
- **capnproto** has no `ssl` parameter, until openssl is ported.
- **pcre2** is built without bzip2 support in pcre2grep, until bzip2 is
  ported.
- **blake3** and **capnproto** set `cmake.libs`, and **lz4** also
  `cmake.programs`, which the legacy recipes left to the consumer.
- **google.benchmark, brotli, glog, gflags, jsoncpp, libxslt, libyajl** set
  `cmake.libs`, which the legacy recipes left to the consumer.
- **harfbuzz** doesn't build: Meson runs `src/gen-hb-version.py` as a
  program, which fails in the configure job, and its checks of FreeType
  functions fail. Not looked into yet.
- **dbus** is always shared (the project builds libdbus shared whatever
  `BUILD_SHARED_LIBS` says), and is built without systemd, X11 and GLib.
- **ncurses** and **libmodbus** export `include/ncurses` and
  `include/modbus` besides `include/`, and **dbus** `include/dbus-1.0` and
  `lib/dbus-1.0/include`, which legacy left to pkg-config.
- **mpc** doesn't build: mpfr installs `lib/libmpfr.la`, which names
  `//lib/libgmp.la`, a path below the prefix that isn't there when mpc
  links, and libtool fails with "'//lib/libgmp.la' is not a valid libtool
  archive" (see below).
- **zstd** is built without its programs, which the recipe didn't export.
- **gmp** and **bison** run the machine's m4 (`use host.m4`), and
  **libseccomp** its gperf (`use host.gperf`), where legacy required the m4
  and gperf packages. **bison** exports `share/bison` in its `bin` artifact,
  which it reads beside its program.
- **gmp, mpfr, mpc** are static with position independent code, as legacy
  built them; **libffi, libunwind, libseccomp, libfastjson, readline,
  alsa_lib** are static, where legacy built both kinds.
- **sqlite** is built from the amalgamation tarball, and only on POSIX
  (legacy's `sqlite/win32` isn't ported).
- **libva** is built with its DRM backend only, until the X11 and Wayland
  packages are ported.
- **libdrm, libpciaccess, libva** have a `shared` parameter, `true` by
  default: the legacy recipes always built them shared.
- **libdrm** sets `meson.libs` to `drm` only, not the drivers' libraries.
- The legacy recipes' edits of installed files (pkg-config files of
  wolfssl, openjpeg and mbedtls, pcre2's `pcre2-config`) aren't ported.

## Not ported yet

| Packages | Waiting for |
| --- | --- |
| bzip2 | Its legacy recipe compiles the sources itself; CMake projects (pcre2) would need it installed with a CMake or pkg-config file. |
| curl, grpc, libarchive, libevent, poco, mosquitto, paho, open62541, soci, virtual.ssl | openssl, which has its own build system. |
| boringssl | Its build may need Go or Perl in the sandbox; not checked yet. |
| libzmq, cppzmq | libsodium is ported, but `rule.cmake` doesn't search the install trees of `rule.autotools` dependencies (see below). |
| libtirpc | Its release tarball has `INSTALL` as a link to `/usr/share/automake-1.18/INSTALL`, which the download rejects, and git.linux-nfs.org refuses snapshot downloads. |
| flex | Not tried yet: its release tarball has a libtool that runs `/usr/bin/file`, and it runs m4, as bison does. |
| texinfo, help2man | Perl modules in the sandbox; not checked yet. |
| libusb | libudev_zero (plain make). |
| icu, libtool, autoconf, automake, make, ... | Not tried yet. |
| argon2, liburing, libcap, lua, bzip2 | A rule for plain `make` projects (liburing's own configure doesn't take autoconf's arguments). |
| rapidyaml, glslang, spirv_tools, spirv_llvm, nanopb, ccache | Sources that need git submodules or downloads at configure time, or a Python environment. |
| cmake, ninja | Nothing: prebuilt downloads, not ported yet. Both are builtin host programs today. |
| vulkan_loader, sdl, mstch, llvm, mysql, opencv, qt | Dependencies that aren't ported. |
| fontconfig, libxkbcommon | Not tried yet: they need bison and gperf on `PATH` (as host programs, see below). |
| glib, wayland, wayland_protocols | libffi is ported, but `rule.meson` doesn't search the install trees of `rule.autotools` dependencies. |
| libglvnd, mesa, the other xorg packages | The X11 libraries (autotools). |
| pkgconf | Jobs already get Jolt's own pkg-config. |
| gcc, clang, golang, rust, cpython, nodejs, openjdk, zig, boost, ... | Their own build systems or prebuilt downloads. |

### What Jolt would need

- A `cmake.srcdir` below a download (`lz4.src.download.dir / "build/cmake"`)
  stages that directory only, so a project that reads the directories above
  it fails to configure. lz4 and protobuf_c patch in a top-level
  `CMakeLists.txt` instead.
- The edge import fails on a custom target's output (`CMakeFiles/<target>`),
  which is never written, and drops files a post-build step writes beside a
  target (`cmake -E create_symlink`). lz4, libpng and protobuf_c patch them
  out.
- The edge import rejects an absolute path in a command even when it's only
  a string, such as capnp's `-DCAPNP_INCLUDE_DIR="/install/include"`.
- A download whose archive has a symbolic link to a file it doesn't hold
  (capnproto's GitHub archive, into a submodule) fails.
- A way to edit installed files, which several legacy recipes do
  (mosquitto, open62541, libzmq).
- A rule for plain `make` projects.
- A way for a tool to bring environment variables. bison finds m4 through
  `M4` or `PATH`, neither of which its package can set for a consumer's rule.
- A warning when a link gets both the static and the shared form of a task's
  library: the program ends up with two copies of it. Only Jolt sees the whole
  link.
- A task that only requires another passes its static libraries on, but not its
  shared ones: a program that requires `virtual.zlib { shared = true }` doesn't
  link.

`rule.autotools`:

- The libtool archives (`.la`) that a dependency installs name its other
  libraries by their paths below the prefix (`//lib/libgmp.la`), where
  they aren't when the task links, so libtool fails on them. This blocks
  mpc. A way to edit installed files, or the rule leaving the `.la` files
  out, would fix it.
- libtool's check of the longest command line runs `env echo` with ever
  longer arguments until `execve` fails with `E2BIG`; the shell then tries
  the `env` of every later directory of `PATH`, ending with `/bin/env`,
  which the sandbox forbids, failing the job although `configure`
  succeeds. The packages pass `lt_cv_sys_max_cmd_len=1572864`, which skips
  the check. The same happens with programs configure falls back to by
  absolute path: libedit passes `ac_cv_path_NROFF=false` for its
  `/bin/false`.
- libtool before 2.5 runs `/usr/bin/file` on a test object on x86_64 Linux.
  gmp and numactl patch it out; libyaml builds from its tag's archive.
- The jobs don't get `ACLOCAL_PATH`, through which Nix's aclocal finds
  libtool's macros: `autoreconf` fails with "undefined or overquoted macro:
  AC_PROG_LIBTOOL". `shell.nix` builds automake with a `dirlist` that names
  them.
- The configure job needs the perl toolchain and `autoreconf` on `PATH`
  even when the project has a `configure` and `autoreconf` doesn't run.
- `rule.cmake` and `rule.meson` don't search the install trees of
  `rule.autotools` dependencies (`deps.autotools.prefix` is missing from
  their `prefix_path`), and `rule.autotools` puts no dependency's programs
  on `PATH` (libseccomp's gperf, bison's and gmp's m4 come from the machine
  instead).
