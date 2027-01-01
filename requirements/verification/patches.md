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

A patch that is added or changed after that needs the check again.
