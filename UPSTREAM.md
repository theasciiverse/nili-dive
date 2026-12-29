# For upstream

What could go back to [tuna4ll/nilidive](https://github.com/tuna4ll/nilidive).
Nothing has been sent; David decides.

1. Native Windows: everything but reading keys, writing frames, sleeping and the
   shell around the game already works there. `asciiverse/windows/tty.nili` has
   those calls for the Windows console.
2. A Linux ARM64 program: Nili has a release for it since 0.8.
3. Linked with musl in place of glibc, the static Linux program is smaller and
   carries no LGPL code.
4. The best score in `$XDG_STATE_HOME` in place of the home folder.

For [Nili](https://github.com/nili-lang/nili) itself:

5. A program that takes the sine and the cosine of one angle does not link on
   Windows without clang: LLVM turns the two into `sincos`, which `ucrtbase.dll`
   does not have.
6. Programs for Intel Macs: the linker and the runtime are ready for them, only
   the target is fixed to the machine the compiler runs on
   (`asciiverse/nili-for-intel.sh`). The cache of the runtime needs the target
   in its name then.
