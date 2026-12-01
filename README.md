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
  legacy module (`jolt/pkgs/<name>.py`).
- `<name>.src` downloads the sources with `rule.http.get`; `<name>` builds
  them with `rule.cmake` or `rule.meson`.
- `rules/hosts.rules` defines the programs of the machine that the builds
  run besides the toolchain: `rm`, `sed`, `nm` and `python3`. A package
  grants them to its jobs with `use host.<name>`.
- Task names are the legacy names with `-` written as `_` and `/` as `.`:
  `c-ares` is `c_ares`, `google/test` is `google.test`, `virtual/zlib` is
  `virtual.zlib`.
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

abseil, brotli, c_ares, can_utils, catch2 (and catch2.main), cjson, cli11,
cxxopts, doctest, double_conversion, eigen, fastfloat, flatbuffers, fmt,
freetype, gflags, glog, google.benchmark, google.test (and
google.test.main, google.mock.main), hdf5, hiredis, inja, json_c, jsoncpp,
libexpat, libogg, libpng, libuv, libvorbis, libwebp, libxml2, libxslt,
libyajl, magic_enum, ng_log, nghttp2, nlohmann.json, nng, onetbb, openjpeg,
patchelf, protobuf (and protobuf.lib, protobuf.lib_lite,
protobuf.lib_compiler), pugixml, pybind11, rapidjson, re2, re2c, simdjson,
spdlog, tomlplusplus, vulkan_headers, wolfssl, xerces_c, xz, yaml_cpp, zlib,
zlib_ng, zstd and virtual.zlib.

Built with `rule.meson`:

harfbuzz, lcms2, libdrm, libgpiod, libpciaccess, libva and xorg.xorgproto.

None of them has been built yet. The recipes parse, are in canonical format
(`jolt fmt --check`) and evaluate (`jolt inspect`).

### Known differences from the legacy packages

- **abseil, hdf5, xerces_c** don't set `cmake.libs`: C/C++ tasks that
  require them get their headers but link nothing. CMake and pkg-config
  projects find the libraries in the installed tree. Abseil's libraries
  need a link order, which is easiest to take from a first build. This also
  affects C/C++ tasks that link `protobuf.lib` or `re2` statically.
- **eigen, freetype, harfbuzz, libxml2, openjpeg** install their headers below
  `include/<name>`. C/C++ tasks get `include/` only (see below).
- **hiredis** and **nng** are built without TLS, until openssl and mbedtls
  are ported.
- **google.benchmark, brotli, glog, gflags, jsoncpp, libxslt, libyajl** set
  `cmake.libs`, which the legacy recipes left to the consumer.
- **libva** is built with its DRM backend only, until the X11 and Wayland
  packages are ported.
- **libdrm, libpciaccess, libva** have a `shared` parameter, `true` by
  default: the legacy recipes always built them shared.
- **libdrm** sets `meson.libs` to `drm` only, not the drivers' libraries.
- The legacy recipes' edits of installed pkg-config files (wolfssl,
  openjpeg) aren't ported.

## Not ported yet

| Packages | Waiting for |
| --- | --- |
| blake3, capnproto, lz4, protobuf_c | A source directory below the root of a download (`c/`, `c++/`, `build/cmake`): `cmake.srcdir` takes a dependency's `download.dir` but no path below it. |
| mbedtls, pcre2 | Release archives are `.tar.bz2`, which `rule.http.get` doesn't unpack yet. (pcre2 also needs bzip2.) |
| curl, grpc, libarchive, libevent, poco, mosquitto, paho, open62541, soci, virtual.ssl | openssl, which has its own build system. |
| boringssl | Its build may need Go or Perl in the sandbox; not checked yet. |
| libjpeg_turbo, libtiff | nasm. |
| libzmq, cppzmq | libsodium (autotools). |
| rapidyaml, glslang, spirv_tools, spirv_llvm, nanopb, ccache | Sources that need git submodules or downloads at configure time, or a Python environment. |
| cmake, ninja | Nothing: prebuilt downloads, not ported yet. Both are builtin host programs today. |
| dbus, vulkan_loader, sdl, mstch, llvm, mysql, opencv, qt | Dependencies that aren't ported. |
| The autotools packages (gmp, ncurses, sqlite, ...) | A rule for autotools projects. |
| fontconfig, libxkbcommon | gperf and bison (autotools). |
| glib, wayland, wayland_protocols | libffi (autotools); glib also pcre2. |
| libglvnd, mesa, the other xorg packages | The X11 libraries (autotools). |
| pkgconf | Jobs already get Jolt's own pkg-config. |
| gcc, clang, golang, rust, cpython, nodejs, openjdk, zig, boost, ... | Their own build systems or prebuilt downloads. |

### What the recipe language would need

- A path below a dependency's artifact directory, for `cmake.srcdir`
  (`blake3.src.download.dir` plus `c`) and for exported include paths
  (`install/include/eigen3`).
- `.tar.bz2` and `.tar.xz` in `rule.http.get`.
- A way to patch downloaded sources and to edit installed files, which
  several legacy recipes do (protobuf_c, mosquitto, open62541, libzmq).
- A rule for autotools and plain `make` projects.
