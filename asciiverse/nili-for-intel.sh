#!/bin/sh
# There is no Nili release for Macs with an Intel processor, but the compiler
# can make programs for them. This builds it from the source of the release in
# get-nili.sh, with one more line that takes the target from NILI_TRIPLE.
#   asciiverse/nili-for-intel.sh NILI DIR    (on an Apple silicon Mac, with
#                                             brew's llvm and lld)
# The compiler is then DIR/build/nili-stage1.
set -eu
nili=$1
commit=25a866f330266613678eac07612073b2fa35edbc # v0.8.1
git init -q "$2"
cd "$2"
git fetch -q --depth 1 https://github.com/nili-lang/nili "$commit"
git checkout -q FETCH_HEAD
python3 - <<'P'
path = "src/codegen/codegen.nili"
text = open(path).read()
head = "pub func host_triple() -> String {\n"
assert text.count(head) == 1
open(path, "w").write(text.replace(head, head + '    if let Some(named) = os.env("NILI_TRIPLE") {\n        return named;\n    }\n'))
P
make NILI="$nili" LLVM_CONFIG="$(brew --prefix llvm)/bin/llvm-config" LLD_DIR="$(brew --prefix lld)/lib" build/nili-stage1
