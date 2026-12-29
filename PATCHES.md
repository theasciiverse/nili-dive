# Changes from upstream

This is the Asciiverse packaging of
[Nili Dive](https://github.com/tuna4ll/nilidive) by Tuna Kılıç, a game for the
terminal in Nili (MIT, `LICENSE`). Upstream is the `upstream` remote; this build
is its v1.0.0, `main` at fea0753 (December 22, 2026). The `asciiverse` branch
carries the changes below. The sea, its rules and its pictures are upstream's.

## Code

- **Windows** (`tty.nili`, `asciiverse/windows/tty.nili`, new; `term.nili`,
  `main.nili`): upstream runs on Windows only in WSL. The calls that read keys,
  write frames and sleep are in a file of their own now, with a second version
  for the Windows console. On Linux and macOS they are the same as before.
  The Windows file also has a `sincos`, which LLVM asks for and Windows lacks.
- **Best score** (`main.nili`): kept in `$XDG_STATE_HOME/nili-dive/best`, not in
  `~/.nili-dive`. A score from there is taken over once.
- **Narrow windows** (`main.nili`): below 66 columns the hint to swim up was
  written over the depth and the rewinds; it is two lines higher there.
- **Session log** (`session.nili`, new; `main.nili`): `LOG_LEVEL=info` writes the
  events of a game to stderr, `debug` also its state ten times a second.

The game opens no connections and looks for no updates.

## Packaging

- Upstream's workflow is removed on this branch (it releases on tags like ours).
- `.github/workflows/asciiverse-release.yml`, `asciiverse/build.sh`,
  `asciiverse/get-nili.sh`, `asciiverse/nili-for-intel.sh`,
  `asciiverse/statx.c` (new): av archives for
  Linux (static, x86-64 and ARM64), macOS (Apple silicon and Intel) and Windows
  (x64), plus SHA256SUMS, on a `*-av.*` tag. Nili is release v0.8.1, checked by
  its SHA-256. There is no Nili for Intel Macs, so that program is made on Apple
  silicon by a compiler built from Nili's v0.8.1 source with one line added.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py`,
  `asciiverse/play-check.py`, `asciiverse/dive.py` (new): hub's smoke test against
  this repo's own release, then a game played by script.
- `asciiverse/record-preview.py` (new): the catalog preview.
- `asciiverse/nili-dive.toml`, `.md`, `.cast` (new): the catalog manifest, store
  page and preview.
- `README.md` is about this edition; `CLAUDE.md`, `PATCHES.md`, `UPSTREAM.md` and
  `THIRD-PARTY.md` are new.
