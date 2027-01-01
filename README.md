# joltpkgs

Package recipes for [Jolt](../jopp), ported from legacy Jolt's `jolt.pkgs`
to the recipe language. Each package downloads its sources, pinned by their
SHA-256, and builds them with the package's own build system.

## Using the packages

Clone or copy joltpkgs into your workspace, and include its directory in your
`jolt.workspace`. That line is all it takes:

```jolt
# jolt.workspace
workspace {
  default_config = linux-amd64-gcc
  include        = ["third_party/joltpkgs"]
}

config linux-amd64-gcc {
  os        = "linux"
  arch      = "amd64"
  toolchain = "gcc"
}
```

Or include the archive of one revision, and keep no copy. Jolt downloads it
and checks its SHA-256, so that the recipes only change when you change the
line. You need Jolt 2027.1.1 or later: 2027.1.0 refuses some steps of libdrm, libva
and re2c.

```jolt
workspace {
  default_config = linux-amd64-gcc
  include        = [{ url = "https://github.com/srand/joltpkgs/archive/<commit>.tar.gz", sha256 = "<sha256>" }]
}
```

`curl -sL <url> | sha256sum` prints the SHA-256 of an archive.

Then require the packages by name:

```jolt
task app {
  use rule.cxx.executable
  requires    = [fmt, virtual.zlib]
  cxx.sources = ["main.cpp"]
}
```

A library is static unless you ask for the shared one, with
`requires = [fmt { shared = true }]`. The choice reaches the packages it
requires. onetbb is shared by default, as its project advises. Static
libraries have position independent code, so they link into shared libraries
too. A package without the parameter `shared` comes in one form, which the
comment above its task names.

Use one form of a package in a program, static or shared, whether you require
it directly or through other packages. Mixing them isn't supported and gives
no error: the program can end up with two copies of the library, each with
its own state.

The packages are built in your workspace's configurations, with your
toolchain. joltpkgs' own configurations and `shell.nix` aren't used.

### When a task of yours has the name of a package

Task names are unique across a workspace and the workspaces it includes. If
you have a task `zlib` of your own, a build fails with an error that names both
definitions. Give joltpkgs a namespace then:

```jolt
workspace {
  default_config = linux-amd64-gcc
  include        = [{ dir = "third_party/joltpkgs", namespace = "pkgs" }]
}
```

Every package now has the prefix: `requires = [pkgs.zlib]` is joltpkgs' zlib,
and `zlib` is yours. The packages still use each other. An archive takes
`namespace` in the same way, beside `url` and `sha256`.

Without a namespace, a clash with an included archive isn't an error: your task
takes the package's place, for the other packages too, and Jolt prints a note
that names both.

## What your machine needs

A package is built with programs of your machine, which Jolt calls host
programs. Your system's packages or your own Nix shell provide them, on
`PATH`. If one is missing, the build fails with an error that names it.

For every package: gcc with g++ and binutils. joltpkgs is tested with gcc
16.2.0 and glibc on Linux amd64.

For each build system, besides that (["Ported"](#ported) says which package
uses which):

| Build system | Programs |
| --- | --- |
| CMake | `cmake`, `ninja` |
| Meson | `meson`, with the Python it runs on, and `ninja`. For the shared libraries also `sh` and `cp`. |
| Autotools | `make`, `perl`, `m4`; autoconf (`autoreconf`, `autoconf`, `autoheader`, `autom4te`), automake (`automake`, `aclocal`) and libtool (`libtoolize`); `sh`, `sed`, `grep`, `awk`, coreutils, findutils (`find`, `xargs`) and diffutils (`cmp`, `diff`) |
| OpenSSL's own | `make`, `perl`, `/bin/sh`, `sed` and coreutils |

Jolt asks for all of the Autotools programs, also for a package that has its
`configure` already.

A package also needs what the packages it requires need: libtiff needs `nasm`,
because it requires libjpeg_turbo.

### Programs of single packages

These packages need the following too. `scripts/check_programs.py` checks that
the list is what the recipes grant.

| Package | Programs |
| --- | --- |
| blake3 | `uname` |
| c_ares | `uname` |
| fontconfig | `gperf`, `python3`, `rm` |
| gmp | `m4`, `nm` |
| harfbuzz | `python3`, `rm` |
| lcms2 | `rm` |
| libdrm | `nm`, `python3`, `rm` |
| libglvnd | `nm`, `python3`, `rm` |
| libgpiod | `python3`, `rm` |
| libjpeg_turbo | `nasm`, `uname` |
| libpciaccess | `rm`, `sed` |
| libpng | `uname` |
| libseccomp | `gperf` |
| libva | `rm` |
| libxkbcommon | `bison`, `m4`, `rm` |
| llvm | `cat`, `mkdir`, `python3`, `rm`, `sed`, `uname` |
| lz4 | `uname` |
| ncurses | `strip` |
| onetbb | `uname` |
| re2c | `python3` |
| simdjson | `uname` |
| wayland | `nm`, `python3`, `rm` |
| wolfssl | `uname` |
| xerces_c | `ln` |
| xorg.libxcb | `python3` |
| xorg.xcb_proto | `python3` |
| xorg.xcb_util_wm | `m4` |
| xorg.xorgproto | `python3` |
| xz | `uname` |

### With Nix

joltpkgs' `shell.nix` has all of these programs, and gcc 16.2.0. To use it in
your workspace, name a `shell.nix` of your own that imports it:

```jolt
workspace {
  default_config = linux-amd64-gcc
  include        = ["third_party/joltpkgs"]
  nix { shell = "shell.nix" }
}
```

```nix
# shell.nix
import ./third_party/joltpkgs/shell.nix
```

### Boost

`boost` has the headers of every Boost library, which is all that most of them
need, such as Asio, Beast and Spirit. Each library that is compiled is a task of
its own, named after it, which brings the ones that it needs:

```jolt
task app {
  use rule.cxx.executable
  requires    = [boost.filesystem, boost.json]
  cxx.sources = ["main.cpp"]
}
```

- A header that uses a compiled library needs its task as well: coroutines in
  Asio need `boost.context`.
- A CMake project requires the same tasks, or `boost` alone if the libraries it
  names need no other package, and calls
  `find_package(Boost COMPONENTS filesystem json)`.
  `wserialization` has to be named together with `serialization`.
- Stack traces have five libraries, of which a program uses one, beside
  `boost.stacktrace_dump`, which comes with them. `boost.stacktrace_from_exception`
  replaces a function of the C++ library.
- Boost.Python and Boost.MPI, the support for ICU in Boost.Locale, and
  Boost.Cobalt's library for I/O aren't there. Legacy's parameter `libraries` has
  no counterpart.

### Qt

`qt` is Qt's module qtbase, for X11 and Wayland. Each library is a task of its
own: require those that your code includes, and `qt.plugins`:

```
task app {
  requires    = [qt.widgets, qt.plugins]
  use rule.cxx.executable
  cxx.sources = ["main.cpp"]
}
```

The libraries are `qt.concurrent`, `qt.core`, `qt.dbus`, `qt.gui`, `qt.network`,
`qt.opengl`, `qt.opengl_widgets`, `qt.print_support`, `qt.sql`, `qt.test`,
`qt.wayland_client`, `qt.widgets` and `qt.xml`. They are always shared.

Qt opens windows, reads JPEG files and uses databases and TLS with plugins,
which it loads when the program runs. No window opens without them. A program
that a Jolt job runs finds them when its task, or the job's, requires
`qt.plugins`. When you install an application, place three directories beside
each other:

| Directory | What it holds |
| --- | --- |
| `bin` | your program |
| `lib` | the libraries that Jolt placed in `lib` beside the program |
| `plugins` | the directory `tree/plugins` of `qt.plugins` |

A program that isn't installed that way finds the plugins through the
environment variable `QT_PLUGIN_PATH`.

Jolt has no rule that runs Qt's code generators `moc`, `uic` and `rcc` yet, so a
class with `Q_OBJECT` needs a CMake project that sets `CMAKE_AUTOMOC`, built with
`rule.cmake` and `opaque = true`. Without `opaque`, each step of the build is a job
of its own, and the files that `moc` writes don't reach the compiles, because CMake
doesn't say which they are.

A Meson project that uses `Qt6OpenGL` or `Qt6OpenGLWidgets` also needs
`dependency('gl')`, whose headers they include.
### LLVM

`llvm` has LLVM's libraries and tools, without clang and lld, for the targets X86,
ARM, AArch64, RISC-V and AMDGPU. It needs a Jolt newer than 2027.1.1.

- It is large: the first build compiles about 3,000 files for each form, and the
  static form takes 2.7 GB of the cache, mostly programs.
- `llvm { shared = true }` has one library, `libLLVM.so`. A CMake project links the
  target `LLVM` then, not the targets of the single libraries, such as
  `LLVMSupport`: those are static, and a program that links both has two copies of
  LLVM.

### Known to fail

- **libfastjson**, **libsocketcan** and **libyaml** don't build with the
  libtool of Ubuntu. Their archives have no `configure`, so the build runs
  `libtoolize`, and Ubuntu's runs `/bin/sed`, which a job's sandbox doesn't
  have. They build with the libtool of `shell.nix`.
- Static **libarchive** doesn't link in a CMake project with
  `find_package(LibArchive)`: CMake's own finder doesn't know the packages that
  it needs. Use pkg-config.
- Static **sqlite** doesn't link in a CMake project with
  `find_package(SQLite3)` alone: CMake's own finder doesn't know that it needs
  the maths library. Add `m` to `target_link_libraries`, or use pkg-config.
- `find_package` with the names **Freetype**, **LibXml2** and **LibXslt** may use
  CMake's own finders, which don't know what the static libraries need. Ask for
  the packages' files: `find_package(freetype CONFIG)`, `libxml2`, `libxslt`.
- Static **fontconfig** and **xorg.libx11** don't link in a CMake project with
  `find_package(Fontconfig)` and `find_package(X11)`, for the same reason. Use
  pkg-config.
- `X11::X11` of `find_package(X11)` doesn't bring Xlib's headers, which CMake's
  finder expects in the same directory as those of the X11 protocol. Link
  `X11::X11_xcb` too, or use pkg-config.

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
- The source is the archive of the project's tag. Where it is another file, the
  comment above `<name>.src` says why, and whether the project publishes a hash
  or a signature of it. `requirements/verification/sources.md` has the last
  check of the sources.
- `rules/hosts.rules` defines the programs of the machine that the builds
  run besides the toolchain: `rm`, `sed`, `sh`, `cp`, `nm`, `strip`, `python3`,
  `gperf`, `nasm` and `uname`. A package grants them to its jobs with `use host.<name>`.
- A package built with `rule.cmake` whose CMake files read
  `CMAKE_SYSTEM_PROCESSOR` grants `use host.uname`. Without it the variable is
  empty, and the project quietly leaves out its code for the processor.
- Every `rule.autotools` package whose `configure` comes from libtool passes
  `lt_cv_sys_max_cmd_len=1572864` (see "What Jolt would need").
- Task names are the legacy names with `-` written as `_` and `/` as `.`:
  `c-ares` is `c_ares`, `google/test` is `google.test`, `virtual/zlib` is
  `virtual.zlib`. A `+` becomes `p`. bzip2, which legacy called `libbzip2`,
  is `bzip2`. A package that legacy didn't have has the project's own
  name, in lower case.
- The version is fixed by the download's URL and SHA-256. Legacy Jolt's
  `version` parameter is gone: change both to build another version.
- Of legacy's parameters `shared` and `pic`, `shared` is kept, `false` by
  default except for onetbb. A package passes it on to the packages it
  requires. Static libraries always have position independent code.
- A package built with `rule.cmake` whose shared libraries need each other,
  or those of other packages, sets `CMAKE_INSTALL_RPATH`, so that they find
  the ones beside them.
- One built with `rule.meson` sets the same search path with `c_link_args`, and
  `rule.soname` (`rules/soname.rules`) places its library under its versioned
  name too, which programs load it by.
- A package with programs that load its own shared libraries adds `lib` to its
  `bin` artifact, so that they run as tools.
- A static library that needs the maths library exports it:
  `export archive { libs = ["m"] }`. C programs don't link it by themselves.
- A package built with `rule.autotools` exports its install tree as `cmake`
  and `meson` too, so that projects of those build systems find it.
- `virtual/compiler` requirements are gone: the configuration's toolchain
  compiles everything.
- Only Linux is ported. `rule.cmake` doesn't build with msvc, so the
  Windows-specific parts of the legacy recipes are left out.

## Ported

Built with `rule.cmake`:

abseil, blake3, boost (and boost.filesystem and the others, see
[Boost](#boost)), brotli, bzip2, c_ares, can_utils, capnproto, catch2 (and
catch2.main), cjson, cli11, curl, cxxopts, dbus, doctest, double_conversion,
eigen, fastfloat, flatbuffers, fmt, freetype, gflags, glog,
google.benchmark, google.test (and google.test.main, google.mock.main),
grpc (and grpc.cpp, grpc.c),
hdf5, hiredis, inja, json_c, jsoncpp, libarchive, libevent, libexpat, libjpeg_turbo, libogg,
libpng, libtiff, libuv, libvorbis, libwebp, libxml2, libxslt, libyajl, llvm, lz4,
magic_enum, mbedtls, ng_log, nghttp2,
nlohmann.json, nng, onetbb, openjpeg, patchelf, pcre2, protobuf (and
protobuf.lib, protobuf.lib_lite, protobuf.lib_compiler), protobuf_c,
pugixml, pybind11, qt (and qt.core and the others, see [Qt](#qt)), rapidjson, re2, re2c, simdjson, spdlog, tomlplusplus,
vulkan_headers, wolfssl, xerces_c, xz, yaml_cpp, zlib, zlib_ng, zstd and
virtual.zlib.

Built with `rule.meson`:

fontconfig, harfbuzz, lcms2, libdrm, libglvnd, libgpiod, libpciaccess, libva,
libxkbcommon, wayland, wayland_protocols and xorg.xorgproto.

Built with `rule.autotools`:

alsa_lib, bison, gmp, gperf, libedit, libfastjson, libffi, libmodbus,
libseccomp, libsocketcan, libsodium, libunwind, libyaml, m4, mpc, mpfr,
ncurses, numactl, readline, sqlite, and of the X11 packages xorg.libice,
xorg.libsm, xorg.libx11, xorg.libxau, xorg.libxcb, xorg.libxdmcp, xorg.libxext,
xorg.libxfixes, xorg.libxi, xorg.libxrandr, xorg.libxrender, xorg.xcb_keysyms,
xorg.xcb_proto, xorg.xcb_util, xorg.xcb_util_cursor, xorg.xcb_util_image,
xorg.xcb_util_renderutil, xorg.xcb_util_wm and xorg.xtrans.

Built with `rule.openssl` (`rules/openssl.rules`):

openssl.

Header-only, without a build: cista.

Each library package has a small program in `tests/smoke.py`, which
`tests/test_pkg_004.py` builds with `linux-amd64-gcc` and runs, for each form
the package has. It also runs the packages' programs as tools of a rule.

### Patched sources

Some packages patch their downloaded sources with `rule.patch`, from the
files in `pkgs/<name>/patches`, where a project does something a Jolt build
doesn't allow. The first two lines of each file say who wrote it and whether
the project got it. A patch leaves out nothing that the project installs, but for
the library of the form, static or shared, that you didn't ask for:

- **capnproto**'s capnp finds its standard schemas in the install tree it is
  in, not in the absolute path it was configured with.
- **libpng** makes the unversioned `libpng.a` or `libpng.so` link in the install
  step, not in a post-build step, which writes it outside the edge's outputs.
- **bzip2** has a plain makefile: the patch adds a `CMakeLists.txt` that builds
  and installs the same.
- **lz4** and **protobuf_c** get a top-level `CMakeLists.txt` that builds
  the project in `build/cmake` or `build-cmake`, which reads the
  directories above it. lz4 makes the `lz4cat` and
  `unlz4` links in the install step, not with custom targets. protobuf_c's plugin builds against
  protobuf 34 and later, and generates its `.pb.cc` with a custom command.
- **grpc** generates code from the three files that its libraries need of its
  submodules, which its archive doesn't have, and compiles with OpenSSL 4.
- **libyajl** configures with CMake 4, and installs the static or the shared
  library, not both.
- **harfbuzz** runs its Python scripts with python3, not `/usr/bin/env`.
- **mpfr** names gmp in `libmpfr.la` as `-lgmp`, not by its path below the
  prefix, where it isn't when mpc links.
- **gmp** and **numactl** don't run `/usr/bin/file` in `configure`, which
  the libtool of their release tarballs does on x86_64 Linux to tell 32-bit
  from 64-bit. libyaml uses its tag's archive instead, which has no
  `configure`: `rule.autotools` runs `autoreconf` with the shell's newer
  libtool.
- **cjson**, **harfbuzz**, **libevent**, **libtiff** and **freetype** have CMake files that
  another project can use: with the paths where the package is, and looking for
  the packages that a static library needs.
- **hiredis**, **libarchive**, **libevent**, **libvorbis**, **libyajl**, **mpfr**, **libedit** and
  **ncurses** have
  pkg-config files that name what their libraries and headers need, and no more.

### Known differences from the legacy packages

- **hdf5** is static, where legacy built it shared.
- **libxml2** exports `include/libxml2` as well, which legacy left to the
  consumer.
- **blake3** and **capnproto** set `cmake.libs`, and **lz4** also
  `cmake.programs`, which the legacy recipes left to the consumer.
- **google.benchmark, brotli, glog, gflags, jsoncpp, libxslt, libyajl** set
  `cmake.libs`, which the legacy recipes left to the consumer.
- **curl** has HTTP/2, with nghttp2, which legacy didn't ask for. It is built
  without its man pages and `curl --manual`, which need Perl, and without SSH,
  LDAP, international domain names and the public suffix list. It trusts the
  certificates that OpenSSL finds in `/etc/ssl`, wherever it was built.
- **dbus** is always shared (the project builds libdbus shared whatever
  `BUILD_SHARED_LIBS` says), and is built without systemd, X11 and GLib.
- **openssl** has only the target `linux-x86_64`, not legacy's parameter
  `target`. It reads the machine's `/etc/ssl`, as legacy's did.
- `grpc/c++` is `grpc.cpp`, which also has the libraries for reflection and
  channelz.
- **ncurses** and **libmodbus** export `include/ncurses` and
  `include/modbus` besides `include/`, and **dbus** `include/dbus-1.0` and
  `lib/dbus-1.0/include`, which legacy left to pkg-config.
- **zstd** is built without its programs, which the recipe didn't export.
- **gmp** runs the machine's m4 and nm (`use host.m4`, `use host.nm`), and **libseccomp** its
  gperf (`use host.gperf`), where legacy required the m4 and gperf packages.
  **bison** has the m4 package and `share/bison` in its `bin` artifact, which
  it runs and reads beside its program.
- **gmp, mpfr, mpc** are static with position independent code, as legacy
  built them; **libffi, libunwind, libseccomp, libfastjson, readline,
  alsa_lib** are static, where legacy built both kinds.
- **libarchive** and **libevent** have a static and a shared form; legacy
  libevent built what its project does by default. libarchive is built without
  libacl, which legacy took from the machine if it was there.
- **libedit** is static only (see "What Jolt would need").
- **readline** requires ncurses, which has the terminal functions it calls.
- **alsa_lib** and **libuv** define `_DEFAULT_SOURCE` for their consumers: their
  headers use POSIX types that `-std=c17` hides.
- **sqlite** is built from the amalgamation tarball, and only on POSIX
  (legacy's `sqlite/win32` isn't ported).
- **libva** is always shared, as its project builds it, and has its DRM
  backend only.
- **libdrm** and **libpciaccess** have a `shared` parameter, `false` by
  default: the legacy recipes always built them shared.
- **libdrm** sets `meson.libs` to `drm` only, not the drivers' libraries.
- The legacy recipes' edits of installed files (pkg-config files of
  wolfssl, openjpeg and mbedtls, pcre2's `pcre2-config`) aren't ported.

## Not ported yet

| Packages | Waiting for |
| --- | --- |
| poco, mosquitto, paho, open62541, soci, virtual.ssl | Not tried yet: openssl is ported. |
| boringssl | Its build may need Go or Perl in the sandbox; not checked yet. |
| libzmq, cppzmq | libsodium is ported, nothing else known. |
| libtirpc | Its release tarball has `INSTALL` as a link to `/usr/share/automake-1.18/INSTALL`, which the download rejects, and git.linux-nfs.org refuses snapshot downloads. |
| flex | Not tried yet: its release tarball has a libtool that runs `/usr/bin/file`, and it runs m4, as bison does. |
| texinfo, help2man | Perl modules in the sandbox; not checked yet. |
| libusb | libudev_zero (plain make). |
| icu, libtool, autoconf, automake, make, ... | Not tried yet. |
| argon2, liburing, libcap, lua | A rule for plain `make` projects (liburing's own configure doesn't take autoconf's arguments). |
| rapidyaml, glslang, spirv_tools, spirv_llvm, nanopb, ccache | Sources that need git submodules or downloads at configure time, or a Python environment. |
| cmake, ninja | Nothing: prebuilt downloads, not ported yet. Both are builtin host programs today. |
| vulkan_loader, sdl, mstch, mysql, opencv | Dependencies that aren't ported. |
| glib | Not tried yet: libffi is ported. |
| mesa, the other xorg packages | Not tried yet: the X11 libraries that Qt needs are ported. |
| pkgconf | Jobs already get Jolt's own pkg-config. |
| gcc, clang, golang, rust, cpython, nodejs, openjdk, zig, ... | Their own build systems or prebuilt downloads. |

### What Jolt would need

- A `cmake.srcdir` below a download (`lz4.src.download.dir / "build/cmake"`)
  stages that directory only, so a project that reads the directories above
  it fails to configure. lz4 and protobuf_c patch in a top-level
  `CMakeLists.txt` instead.
- The edge import fails on a custom target's output (`CMakeFiles/<target>`),
  which is never written, and drops files a post-build step writes beside a
  target (`cmake -E create_symlink`). lz4 and libpng make those files in the
  install step instead, and protobuf_c has a custom command.
- A download whose archive has a symbolic link to a file it doesn't hold
  (capnproto's GitHub archive) fails.
- `/bin/sed` and `/bin/grep` in the jobs that run `autoreconf`, for Ubuntu's
  `libtoolize`.
- A way to edit installed files, which several legacy recipes do
  (mosquitto, open62541, libzmq).
- A rule for plain `make` projects.
- A way for a tool to bring environment variables, for one that finds its
  helper programs or data only through them.
- `$ORIGIN` as the search path of shared libraries that `rule.cmake`,
  `rule.meson` and `rule.autotools` install, as `rule.cxx.library` gives its
  own. The packages set `CMAKE_INSTALL_RPATH`.
- `rule.autotools` passing `-L` for the shared libraries of dependencies, as it
  does for the static ones. Shared libedit doesn't find ncurses without it.
- An edge seeing the script that its command runs, when the edge doesn't list
  it: a post-build step of static oneTBB runs one with `cmake -P`, so that
  onetbb sets `cmake.opaque`.
- `rule.meson` placing the file that a shared library's soname names beside a
  program, as `rule.autotools` does. `rule.soname` does it until then.
- The `bin` artifact of a shared package bringing the libraries that its
  programs load, those of the packages it requires too. protobuf adds
  abseil's.
- `rule.cmake` and `rule.meson` looking in the artifacts of `rule.autotools`
  too: the packages export those as `cmake` and `meson`.
- The edge import passing on files that an edge writes without declaring them, as
  CMake's `AUTOMOC` writes `main.moc`. Qt projects set `cmake.opaque` until then.
- A rule that runs Qt's `moc`, `uic` and `rcc`.
- A way for a library to place files that a program loads, such as Qt's plugins,
  beside the program.
- Compile commands that name a directory of the machine as text, as libglvnd's
  name `/etc/glvnd`. It sets `meson.opaque = true`.
- A warning when a link gets both the static and the shared form of a task's
  library: the program ends up with two copies of it. Only Jolt sees the whole
  link.
- A task that only requires another passes its static libraries on, but not its
  shared ones: a program that requires `virtual.zlib { shared = true }` doesn't
  link. virtual.zlib exports them itself.

`rule.autotools`:

- The libtool archives (`.la`) that a dependency installs name its other
  libraries by their paths below the prefix (`//lib/libgmp.la`), where
  they aren't when the task links, so libtool fails on them. mpfr
  has a patch for mpc. A way to edit installed files, or the rule leaving the
  `.la` files out, would make it unnecessary.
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
- `rule.autotools` puts no dependency's programs on `PATH` (libseccomp's
  gperf and gmp's m4 come from the machine instead).
