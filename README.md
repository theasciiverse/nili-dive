# Nili Dive

You are a seal, the sea is full of fish, and you have one breath. Dive, catch
what you can, and get back up before your air runs out: only what you bring to
the surface counts.

![A seal catching fish in the terminal](dive.gif)

This is the Asciiverse edition: `PATCHES.md` lists what it changes. The game is
Tuna Kılıç's, from https://github.com/tuna4ll/nilidive

## Play

    av install nili-dive
    av play nili-dive

It runs on Linux, macOS and Windows, in a window of **56x18 or larger**; a
bigger one shows more of the sea. True color looks best, 256 colors work too. It
is one small program: a release archive from this repository works on its own.

## Keys

| Key | |
| --- | --- |
| Arrows or `W` `A` `S` `D` | Swim |
| `Space` | Dash, which costs air |
| `U` | Go back 4 seconds in time |
| `P` or `Esc` | Pause |
| `Enter` | Dive, or go on |
| `Q` | Pause, and once more to quit |

The more fish you bring up in one dive, the more each of them is worth: twice
the points from four fish, up to five times from sixteen. Better fish live
deeper, where it is dark and there are sharks and stinging jellyfish. You start
with three rewinds and earn more with points.

Your best score is kept in `$XDG_STATE_HOME/nili-dive/best`, which is
`~/.local/state/nili-dive/best` on most systems and
`%LOCALAPPDATA%\nili-dive\best` on Windows. The game is silent and never goes
online. `LOG_LEVEL=info nili-dive 2>dive.log` keeps a log of a session.

## Build

The game is written in [Nili](https://www.nili-lang.org), a young language by
the same author. With its compiler, 0.8.1, on Linux or an Apple silicon Mac:

    nili test tests.nili
    nili build main.nili -o nili-dive -O2

`asciiverse/build.sh` lays out the release archives, for Windows too.

MIT, see `LICENSE`; `THIRD-PARTY.md` has what else is in the programs.
