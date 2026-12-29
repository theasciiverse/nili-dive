#!/bin/sh
# Downloads the Nili compiler for this machine, one fixed release, into DIR and
# checks its SHA-256.
#   asciiverse/get-nili.sh DIR
set -eu
version=v0.8.1
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) name=linux-x86_64.tar.gz; sum=e98686835b1b7b1700961266ac63b833d87077efeb15672377a0d7389a899155 ;;
  Linux-aarch64) name=linux-arm64.tar.gz; sum=00b867b9d7b1d96303c9bda424279890f71829ff876342a2c00abc70d177dd33 ;;
  Darwin-arm64) name=macos-arm64.tar.gz; sum=db932f73178851c43546e7dc77890691af061fac6fb0b1226d18a08db9fbac4a ;;
  *_NT-*-x86_64) name=windows-x86_64.zip; sum=d954fffb3095e75c8108b254e3f0ad9618962e6bc5d1117afbcc4fa1e36787ac ;;
  *) echo "no Nili release for this machine" >&2; exit 1 ;;
esac
mkdir -p "$1"
cd "$1"
curl -fsSL --retry 3 -o "$name" "https://github.com/nili-lang/nili/releases/download/$version/nili-$version-$name"
if command -v sha256sum >/dev/null; then
  echo "$sum  $name" | sha256sum -c
else
  echo "$sum  $name" | shasum -a 256 -c
fi
case $name in
  *.zip) 7z x -y -bso0 "$name" ;;
  *) tar -xzf "$name" ;;
esac
mv nili-"$version"-*/nili* .
