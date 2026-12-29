"""Nili Dive in a pseudo-terminal on any system, for play-check.py and
record-preview.py. The player presses real keys; what to press it reads from
the debug log, where the game says what the player behind the title would do.
Needs ptyprocess (on Windows pywinpty and pyte).
"""
import os
import re
import signal
import subprocess
import sys
import threading
import time

WINDOWS = sys.platform == "win32"
KEYS = {"up": "\x1b[A", "down": "\x1b[B", "right": "\x1b[C", "left": "\x1b[D",
        "enter": "\r", "esc": "\x1b", "space": " "}


class Dive:
    def __init__(self, program, home, cols=100, rows=30):
        self.log = os.path.join(home, "dive.log")
        open(self.log, "w").close()
        self.size = cols, rows
        self.output = []  # (seconds since the start, text)
        self.started = time.time()
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("VTE_", "TERM_PROGRAM", "KITTY_", "WT_", "TMUX"))}
        env.update(HOME=home, USERPROFILE=home, XDG_STATE_HOME=os.path.join(home, "state"),
                   LOG_LEVEL="debug", TERM="xterm-256color", COLORTERM="truecolor",
                   LANG="C.UTF-8", USER="player", LOGNAME="player")
        if WINDOWS or os.environ.get("DIVE_SCREEN"):  # the variable tries this elsewhere
            import pyte
            self.screen = pyte.Screen(cols, rows)
            self.stream = pyte.Stream(self.screen)
        if WINDOWS:
            from winpty import PtyProcess
            script = os.path.join(home, "dive.cmd")
            with open(script, "w") as file:
                file.write(f"@{subprocess.list2cmdline([program])} 2>\"{self.log}\"\n@set code=%errorlevel%\n"
                           # the console drops what it has not shown yet when it closes
                           "@ping -n 2 127.0.0.1 >nul\n@exit %code%\n")
            self.pty = PtyProcess.spawn(["cmd.exe", "/c", script], dimensions=(rows, cols), env=env)
        else:
            from ptyprocess import PtyProcessUnicode
            self.pty = PtyProcessUnicode.spawn(
                ["/bin/sh", "-c", 'log=$1; shift; exec "$@" 2>"$log"', "sh", self.log, program],
                dimensions=(rows, cols), env=env)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        while True:
            try:
                text = self.pty.read(65536)
            except Exception:
                return
            # the game asks how big the window is by going to its far corner
            if "9999H\x1b[6n" in text:
                self.answer(f"\x1b[{self.size[1]};{self.size[0]}R")
            elif "\x1b[6n" in text:
                self.answer("\x1b[1;1R")
            if "\x1b[c" in text:
                self.answer("\x1b[?62;22c")
            self.output.append((time.time() - self.started, text))

    def answer(self, text):
        try:
            self.pty.write(text)
        except Exception:
            pass  # the game has left, and its last output is still to be read

    def key(self, *names):
        for name in names:
            self.pty.write(KEYS.get(name, name))

    def shows(self, words):
        """Whether these words were drawn since the last look(); on Windows,
        whether they were on the screen: its console sends a picture in bits."""
        if self.screen:
            while self.fed < len(self.output):
                self.stream.feed(self.output[self.fed][1])
                self.fed += 1
                # some words stay for a moment only
                if self.fed > self.seen and any(words in line for line in self.screen.display):
                    return True
            return any(words in line for line in self.screen.display)
        text = "".join(t for _, t in list(self.output)[self.seen:])
        return words in re.sub(r"\x1b\[[0-9;?<>=]*[@-~]", "", text)

    seen = fed = 0
    screen = None

    def look(self):
        self.seen = len(self.output)

    def lines(self, event):
        with open(self.log, encoding="utf-8", errors="replace") as file:
            return re.findall(rf"^\d+ ({event}\b.*)$", file.read(), re.M)

    def numbers(self, event="state"):
        """The numbers of the last such line, {} without one."""
        lines = self.lines(event)
        return {k: int(v) for k, v in re.findall(r"(\w+)=(-?\d+)(?!,|\d)", lines[-1])} if lines else {}

    def wait(self, what, ready, seconds=20, act=None):
        end = time.time() + seconds
        while not ready():
            if time.time() > end or not self.pty.isalive():
                with open(self.log, encoding="utf-8", errors="replace") as file:
                    print(file.read()[-1500:])
                print(repr("".join(t for _, t in self.output)[-600:]))
                self.stop()
                sys.exit(f"MISSING: {what}")
            if act:
                act()
            while self.screen and self.fed < len(self.output):
                self.stream.feed(self.output[self.fed][1])
                self.fed += 1
            time.sleep(0.05)
        print(f"{time.time() - self.started:5.1f} s  {what}", flush=True)

    told = 0

    def follow(self):
        """Presses the keys the last hint names, once."""
        lines = self.lines("state")
        if len(lines) == self.told:
            return
        self.told = len(lines)
        x, y, dash = map(int, re.search(r"hint=(-?\d),(-?\d),(\d)", lines[-1]).groups())
        if x:
            self.key("right" if x > 0 else "left")
        if y:
            self.key("down" if y > 0 else "up")
        if dash:
            self.key("space")

    def play(self):
        """follow(), and another dive when the seal ran out of breath."""
        if len(self.lines("over")) == len(self.lines("begin")):
            self.key("enter")
            time.sleep(0.2)
        else:
            self.follow()

    def leaves(self, seconds=10):
        end = time.time() + seconds
        while self.pty.isalive() and time.time() < end:
            time.sleep(0.1)
        if self.pty.isalive():
            self.stop()
            sys.exit("DOES NOT EXIT")
        if self.pty.exitstatus:
            sys.exit(f"exit status {self.pty.exitstatus}")
        read = -1
        while read < len(self.output):
            read = len(self.output)
            time.sleep(0.5)

    def stop(self):
        if self.pty.isalive():
            self.pty.terminate(force=True) if WINDOWS else self.pty.kill(signal.SIGKILL)
