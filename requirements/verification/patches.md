# Check of the patches

PKG-005: the maintainer reads why each package has its patches, where they come
from, and that they don't change what the package gives its users.

Robert Andersson accepted the 30 patches of 20 packages on 2027-01-01, in a
walk-through with Claude Code, which wrote or chose them and summarized each:

- For builds in Jolt's sandbox: gmp, numactl, harfbuzz 0001, lz4 0001 and 0002,
  libpng, libevent 0001, protobuf_c 0002 and 0003, mpfr 0001, libyajl 0001 and
  capnproto, whose program finds its schemas beside itself.
- In the files that other projects read: cjson, freetype, harfbuzz 0002,
  hiredis, libarchive, libedit, libevent 0002 and 0003, libtiff, libvorbis,
  libyajl 0002, mpfr 0002 and ncurses.
- Larger ones: bzip2's CMake build; grpc's three; and protobuf_c 0001, which
  changes the code of protoc-gen-c. That its output is the same for every kind
  of field isn't tested.

He accepted the 19 patches of Qt and the libraries it needs the same way, on
2027-01-01:

- xorg.libsm, xorg.libx11, xorg.libxcb, xorg.libxext, xorg.libxfixes, xorg.libxi,
  xorg.libxrandr, xorg.libxrender and the six xcb-util packages 0001: the same line
  of ltmain.sh in each, so that a .la file names the libraries it needs as -l<name>.
- fontconfig and wayland 0001: scripts run with python3. That the files they generate
  are the same as without the patch wasn't checked.
- wayland 0002, qt 0001: libraries that have directories of their own.
- xorg.xcb_util_image 0002: xcb-aux in its pkg-config file, which could go upstream.

He accepted llvm's two patches the same way, on 2027-01-01: a CMakeLists.txt above the
directory llvm, and a build step that goes on without a script that it uses only to
find a Git revision.

A patch that is added or changed after that needs the check again.
