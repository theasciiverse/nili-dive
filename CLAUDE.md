# Nili Dive (Asciiverse packaging)

Tuna Kılıç's game of a seal and one breath of air (Nili, MIT), packaged for the
Asciiverse catalog (id `nili-dive`, kind `game`, genre `arcade`). Not our code:
keep our changes small and separate, and list every one in PATCHES.md. The game
stays as upstream made it.

- `upstream` is github.com/tuna4ll/nilidive (branch `main`; its tags are not
  fetched or pushed); ours is branch `asciiverse`, `origin`
  github.com/theasciiverse/nili-dive.
- Nili is upstream's own language. Its compiler is not installed on David's
  machines without his word: build in GitHub Actions with
  `gh workflow run asciiverse-release.yml -f tag=asciiverse`, then download the
  artifacts. The compiler's version and checksums are in `asciiverse/get-nili.sh`,
  its commit in `asciiverse/nili-for-intel.sh`: change both together.
- `tty.nili` is for Linux and macOS, `asciiverse/windows/tty.nili` for Windows:
  same functions, one change goes in both.
- Play it by script: `python3 asciiverse/play-check.py out/nili-dive` (a minute,
  its own scratch folder). It follows the hints in the debug log.
- The best score is in `$XDG_STATE_HOME/nili-dive/best`: run the game by hand
  with a throwaway `HOME` and `XDG_STATE_HOME`.
- Release: tag `v<version>-av.<n>`, push it, then run `asciiverse-smoke.yml` with
  that tag.
- Preview: `python3 asciiverse/record-preview.py out/nili-dive`.
- Catalog drafts: `asciiverse/nili-dive.toml` and `.md`, copied to hub.
