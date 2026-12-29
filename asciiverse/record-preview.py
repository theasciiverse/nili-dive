#!/usr/bin/env python3
"""Records the catalog preview, asciiverse/nili-dive.cast (hub/RECORDING.md):
a first dive for the small fish, then one down to the dark, a rewind when
something bites, and the way back up, at 100x30.

    python3 asciiverse/record-preview.py out/nili-dive [out.cast]

Plays until a take is right. The game draws 60 pictures a second; the cast has
10, with only the cells that changed enough to see. Needs ptyprocess.
"""
import json
import os
import re
import sys
import tempfile
import time

from dive import Dive

LONGEST, FPS, NEAR = 50, 10, 10
COLS, ROWS = 100, 30
program = os.path.abspath(sys.argv[1])
here = os.path.dirname(os.path.abspath(__file__))
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "nili-dive.cast")
CODE = re.compile(r"\x1b\[([0-9;?]*)([a-zA-Z])|([^\x1b])")


def pictures(output):
    """(seconds, {(row, column): (letter, ink, paper)}) after each picture."""
    cells, ink, paper, row, col, rest = {}, (0, 0, 0), (0, 0, 0), 0, 0, ""
    for at, text in output:
        frames = (rest + text).split("\x1b[?2026l")
        rest = frames.pop()
        for frame in frames:
            for code in CODE.finditer(frame):
                numbers, what, letter = code.groups()
                if letter:
                    cells[row, col] = letter, ink, paper
                    col += 1
                elif what == "H":
                    row, col = (int(n) - 1 for n in numbers.split(";"))
                elif what == "m" and numbers[:5] == "38;2;":
                    ink = tuple(map(int, numbers[5:].split(";")))
                elif what == "m" and numbers[:5] == "48;2;":
                    paper = tuple(map(int, numbers[5:].split(";")))
        if frames:
            yield at, cells


def close(a, b):
    return all(abs(x - y) <= NEAR for x, y in zip(a, b))


def lean(output):
    yield 0.0, "\x1b[?25l\x1b[2J"
    shown, due = {}, 0.0
    for at, cells in pictures(output):
        if at < due:
            continue
        due = max(due + 1 / FPS, at)
        out, last, ink, paper = [], None, None, None
        for place in sorted(cells):
            letter, front, back = cells[place]
            old = shown.get(place)
            if old and old[0] == letter and close(old[2], back) and (letter == " " or close(old[1], front)):
                continue
            shown[place] = cells[place]
            if last != (place[0], place[1] - 1):
                out.append(f"\x1b[{place[0] + 1};{place[1] + 1}H")
            if letter != " " and front != ink:
                ink = front
                out.append("\x1b[38;2;%d;%d;%dm" % ink)
            if back != paper:
                paper = back
                out.append("\x1b[48;2;%d;%d;%dm" % paper)
            out.append(letter)
            last = place
        if out:
            yield at, "".join(out)


def play(dive):
    """Plays one take, returns why it is no good, or nothing."""
    dive.wait("the title", lambda: dive.shows("Press Enter to dive"))
    time.sleep(2.2)
    dive.key("enter")
    dive.wait("the sea", lambda: dive.lines("state"))
    deep = back = False
    while time.time() - dive.started < LONGEST:
        time.sleep(0.04)
        if dive.lines("over"):
            return "out of breath"
        now, dives = dive.numbers(), len(dive.lines("banked"))
        if dives == 0:
            if dive.lines("hurt"):
                return "hurt on the first dive"
            dive.follow()
        elif not deep:
            # down, wherever the fish are
            if now["air"] > 95 or now["y"] > 15:
                dive.key("down")
            deep = now["y"] > 175
            time.sleep(0.08)
        elif dives == 1:
            if dive.lines("hurt") and not back:
                time.sleep(0.7)
                dive.key("u")
                back = True
                time.sleep(1.8)
            else:
                dive.follow()
        else:
            time.sleep(2.5)
            if dive.numbers("banked")["points"] < 200:
                return "a small catch"
            return None if back else "nothing bit"
    return "too long"


for take in range(1, 80):
    dive = Dive(program, tempfile.mkdtemp(), COLS, ROWS)
    trouble = play(dive)
    end = time.time() - dive.started
    dive.stop()
    print(f"take {take}: {end:.0f} s, {trouble or 'good'}, {dive.lines('banked')}", flush=True)
    if not trouble:
        break
else:
    sys.exit("none of the takes was right")

began = int(open(dive.log).read().split()[0])
for line in open(dive.log):
    if re.match(r"\d+ (?!state )", line):
        at, what = line.split(" ", 1)
        print(f"  {(int(at) - began) / 1000:5.1f} {what.strip()}")
header = {"version": 3, "term": {"cols": COLS, "rows": ROWS, "type": "xterm-256color"},
          "timestamp": int(time.time()), "idle_time_limit": 2.0,
          "command": "nili-dive", "title": "Nili Dive",
          "env": {"TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "C.UTF-8"}}
with open(target, "w", encoding="utf-8") as file:
    file.write(json.dumps(header) + "\n")
    before = 0.0
    for at, text in lean([o for o in list(dive.output) if o[0] <= end]):
        file.write(json.dumps([round(at - before, 3), "o", text], ensure_ascii=False) + "\n")
        before = at
    # the last picture stands still for a while
    file.write(json.dumps([round(end - before + 1, 3), "o", "\x1b[?25l"]) + "\n")
print(f"{target}: {end:.0f} s, {os.path.getsize(target) / 1e6:.1f} MB")
