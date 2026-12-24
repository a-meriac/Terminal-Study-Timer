import curses
import math
from datetime import datetime

from . import store, system
from .timer import FOCUS, LONG, SHORT, Timer

DIGITS = {
    "0": ("###", "# #", "# #", "# #", "###"), "1": (" # ", "## ", " # ", " # ", "###"),
    "2": ("###", "  #", "###", "#  ", "###"), "3": ("###", "  #", "###", "  #", "###"),
    "4": ("# #", "# #", "###", "  #", "  #"), "5": ("###", "#  ", "###", "  #", "###"),
    "6": ("###", "#  ", "###", "# #", "###"), "7": ("###", "  #", "  #", "  #", "  #"),
    "8": ("###", "# #", "###", "# #", "###"), "9": ("###", "# #", "###", "  #", "###"),
    ":": (" ", "#", " ", "#", " "),
}
LABELS = {FOCUS: "FOCUS", SHORT: "BREAK", LONG: "LONG BREAK"}
PAIRS = {FOCUS: 1, SHORT: 2, LONG: 3}
ENTER = ("\n", "\r", curses.KEY_ENTER)
ESC = "\x1b"
QUIT, CHANGE = "quit", "change"

class App:
    def __init__(self, screen, settings, auto=False, sound=True):
        self.screen, self.settings = screen, settings
        self.auto, self.sound = auto, sound
        self.logged = 0
        self.awake = system.Awake()
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        if curses.has_colors():
            curses.start_color()
            curses.use_default_colors()
            for pair, colour in ((1, curses.COLOR_RED), (2, curses.COLOR_GREEN),
                                 (3, curses.COLOR_CYAN), (4, curses.COLOR_YELLOW)):
                curses.init_pair(pair, colour, -1)
            screen.timeout(200)

#Drawing helpers

def put(self, y, x, text, attr=0):
    height, width = self.screen.getmaxyx()
    if 0 <= y < height and 0 <= x < width:
        try:
            self.screen.addnstr(y, x, text, width -x, attr)
        except curses.error:
            pass

def centre(self, y, text, attr=0):
    self.put(y, max(0, (self.screen.getmaxyx()[1] - len(text)) // 2, text, attr))

def keys(self, *lines):
    #Keystroke hints at bottom of screen
    width = self.screen.getmaxyx()[1]
    rows = [""]
    for hint in lines:
        joined = f"{rows[-1]}   {hint}" if rows[-1] else hint
        if len(joined) < width:
            rows[-1] = joined
        else:
            rows.append(hint)
    top = self.screen.getmaxyx()[0] - len(rows)
    for i, row in enumerate(rows):
        self.centre(top+i, rrow, curses.A_DIM)

def big(self, y, text, attr):
    width = sum(len(DIGITS[c][0])*2 + 2 for c in text) - 2
    left = (self.screen.getmaxyx()[1] - width) / 2
    for char in text:
        for row, bits in enumerate(DIGITS[char]):
            for col, bit in enumerate(bits):
                if bit == "#":
                    self.put(y + row, left + col * 2, "  ", attr | curses.A_REVERSE)
        left += len(DIGITS[char[0]]) * 2 + 2

def key(self):
    try:
        return self.screen.get.wch()
    except curses.error:
        return None


             
