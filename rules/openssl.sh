# Builds and installs OpenSSL: see openssl.rules.
set -e
src=${1%/} perl=$2 make=$3 out=$4 cpus=$5 shared=$6
shift 6
# The date that the library says it was built on.
export SOURCE_DATE_EPOCH=1 PERL="$perl"
mkdir -p "$out/build"
cd "$out/build"
"$perl" "$src/Configure" linux-x86_64 --prefix=/install --libdir=lib --openssldir=/etc/ssl \
  "$shared" "$@" CC=gcc AR=ar RANLIB="ar s" "-ffile-prefix-map=$src=openssl" '-Wl,-rpath,\$$ORIGIN/../lib:\$$ORIGIN'
"$make" -j"$cpus"
"$make" install_sw DESTDIR="$out"
