#!/bin/sh
# Builds Nili Dive for the Asciiverse catalog and lays out the archive in out/.
#   asciiverse/build.sh TARGET
# Nili comes from asciiverse/get-nili.sh; NILI names the compiler, else it is
# the one on PATH. Linux programs are fully static, linked with musl
# (musl-tools on Debian and Ubuntu). For x86_64-apple-darwin the compiler must
# be the one from asciiverse/nili-for-intel.sh.
set -eu
cd "$(dirname "$0")/.."
target=$1
nili=${NILI:-nili}
rm -rf build out
mkdir -p build out
cp ./*.nili build/
exe=nili-dive
flags=
case $target in
  *-linux-musl)
    # nili hands a static program to cc
    mkdir build/bin
    ln -s "$(command -v musl-gcc)" build/bin/cc
    musl-gcc -O2 -c asciiverse/statx.c -o build/statx.o
    flags="-static statx.o" ;;
  *-windows-*)
    exe=nili-dive.exe
    cp asciiverse/windows/tty.nili build/tty.nili
    # the tests need its sincos too
    sed -i 's/^import term;$/import term;\nimport tty;/' build/tests.nili
    # with no clang in sight nili links by itself, and says so when it can't
    PATH=/c/Windows/System32:/usr/bin ;;
  x86_64-apple-darwin)
    # the compiler's cache of its runtime does not tell processors apart
    HOME=$PWD/build/home
    XDG_CACHE_HOME=$HOME/cache
    NILI_TRIPLE=x86_64-apple-macosx11.0.0
    mkdir -p "$XDG_CACHE_HOME"
    export HOME XDG_CACHE_HOME NILI_TRIPLE ;;
esac
cd build
if [ "$target" != x86_64-apple-darwin ]; then
  "$nili" test tests.nili
fi
# shellcheck disable=SC2086
PATH="$PWD/bin:$PATH" "$nili" build main.nili -o "../out/$exe" -O2 $flags
cd ..
case $target in
  *-linux-musl) strip "out/$exe" ;;
  aarch64-apple-darwin) strip "out/$exe" && codesign -f -s - "out/$exe" ;;
  x86_64-apple-darwin) strip "out/$exe" ;;
esac
cp README.md PATCHES.md LICENSE THIRD-PARTY.md out/
