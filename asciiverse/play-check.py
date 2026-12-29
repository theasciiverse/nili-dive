"""Plays Nili Dive on any system, in about a minute: fish caught and brought
up, a rewind, a pause, a dive that is too long, and the best score still there
after starting again. Fails when something is not what it should be. For the
smoke workflow.

    python play-check.py PATH/TO/nili-dive
    (pip install ptyprocess; on Windows pywinpty pyte)
"""
import os
import sys
import tempfile
import time

from dive import Dive

program = os.path.abspath(sys.argv[1])
home = tempfile.mkdtemp()
kept = os.path.join(home, "state", "nili-dive", "best")

print("--- a game")
dive = Dive(program, home)
dive.wait("the title", lambda: dive.shows("Press Enter to dive"))
start = dive.lines("start")[0]
assert "100x30 best=0" in start, start
dive.key("enter")
dive.wait("the sea", lambda: dive.lines("begin") and dive.lines("state"))
began = time.time()
dive.wait("points brought up", lambda: dive.lines("banked"), 100, dive.play)
time.sleep(0.5)
steps = len(dive.lines("state"))
speed = steps / (time.time() - began)
print(f"         {speed:.1f} of 10 states a second, {len(dive.output)} pieces of output")
assert speed > 8, "the game runs too slowly"

print("--- a rewind and a pause")
first = dive.numbers("banked")["score"]
dive.look()
dive.key("u")
dive.wait("it says so", lambda: dive.shows("Rewinding"))
dive.wait("time goes back", lambda: dive.lines("rewound"))
# a first dive worth 1,000 points earns one more
left = 3 if first >= 1000 else 2
assert dive.lines("rewind") == [f"rewind left={left}"], dive.lines("rewind")
dive.wait("the rewinds left", lambda: dive.shows(f"{left} rewinds"))
dive.look()
dive.key("p")
dive.wait("paused", lambda: dive.shows("Paused"))
time.sleep(0.3)
before = len(dive.lines("state"))
time.sleep(0.8)
assert len(dive.lines("state")) == before, "the game goes on while paused"
dive.key("p")
dive.wait("it goes on", lambda: len(dive.lines("state")) > before)

print("--- out of breath")
dive.look()
dive.wait("points again", lambda: dive.numbers()["score"] > 0, 100, dive.play)
ends = len(dive.lines("over"))
dive.wait("the end", lambda: len(dive.lines("over")) > ends, 90, lambda: dive.key("down"))
dive.look()
over = dive.numbers("over")
print("        ", dive.lines("over")[-1])
dive.wait("the end on the screen", lambda: dive.shows("Your best dive yet") and dive.shows("dive again"))
dive.wait("the best score is kept", lambda: os.path.exists(kept))
with open(kept) as file:
    assert int(file.read()) == over["score"], "another score was kept"
dive.key("q")
dive.leaves()
ended = "".join(t for _, t in dive.output)
assert "\x1b[?1049l" in ended[-400:], repr(ended[-400:])

print("--- started again, at 56x18")
dive = Dive(program, home, 56, 18)
dive.wait("the best score", lambda: dive.shows(f"Your best is {over['score']:,}"))
dive.key("space")
dive.wait("the sea", lambda: dive.lines("begin"))
dive.wait("deeper", lambda: dive.numbers().get("y", 0) > 20, 20, dive.follow)
dive.key("q")
dive.wait("paused", lambda: dive.shows("Paused"))
dive.key("q")
dive.leaves()
print("ok")
