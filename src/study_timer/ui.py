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