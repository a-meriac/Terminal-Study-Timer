#Timer logic

import time

FOCUS, SHORT, LONG = "focus", "short", "long"

class Timer:
    #Cycles focus and break modes with a long break every 'rounds' sessions

    def __init__(self, focus, short, long, rounds, clock=time.monotonic):
        self.minutes = {FOCUS: focus, SHORT: short, LONG: long}
        self.rounds = rounds
        self.clock = clock
        self.done = 0
        self.set_phase(FOCUS)

    def set_phase(self, phase):
        self.phase = phase
        self.total = self.minutes[phase] * 60
        self._banked = 0.0
        self._since = None

    @property
    def running(self):
        return self._since is not None

    @property
    def elapsed(self):
        live = self.clock() - self._since if self.running else 0
        return min(self._banked + live, self.total)

    @property
    def remaining(self):
        return self.total - self.elapsed

    @property
    def finished(self):
        return self.remaining <= 0

    def start(self):
        if not self.running:
            self._since = self.clock()

    def pause(self):
        self._banked, self._since = self.elapsed, None

    def adjust(self, seconds):
        #Lengthen or shorten phase
        if self.remaining + seconds > 0:
            self.total += seconds

    def advance(self, completed=True):
        #Moves to next phase
        if self.phase == FOCUS:
            if completed:
                self.done += 1
            due_long = completed and self.done % self.rounds == 0
            self.set_phase(LONG if due_long else SHORT)
        else:
            self.set_phase(FOCUS)

