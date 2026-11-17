# Matches struck blades to the strokes of the looping pattern. No hardware here.
#
# Time is an ever-growing position in cells ("abs"): loop number * span + cell in the loop.
# Each stroke of each pass is one "occurrence", numbered in time order:
#   id = loop number * (strokes per loop) + index of the stroke in the loop.
#
# Two pointers move forward only:
#   seen  first occurrence the clock has not reached yet
#   low   first occurrence not yet resolved (hit, or given up as missed)
# so every call costs a few steps, however long the piece is.


class Judge:
    def __init__(self, strokes, span):
        """strokes: [(cell, blade, hand)] sorted by cell, 0 <= cell < span."""
        self.strokes = strokes
        self.span = span
        self.m = len(strokes)
        self.seen = 0
        self.low = 0
        self.done = {}      # occurrence id -> True, only for ids >= low

    def time(self, k):
        return (k // self.m) * self.span + self.strokes[k % self.m][0]

    def blade(self, k):
        return self.strokes[k % self.m][1]

    def hand(self, k):
        return self.strokes[k % self.m][2]

    def start(self, pos):
        """Begin at pos: everything before it is forgotten, a stroke exactly at pos is still due."""
        self.done = {}
        self.seen = 0
        if self.m:
            k = int(pos // self.span) * self.m
            while self.time(k) < pos:
                k += 1
            self.seen = k
        self.low = self.seen

    def reached(self, pos):
        """Move the clock to pos; returns the ids of the occurrences it just reached."""
        out = []
        if self.m:
            while self.time(self.seen) <= pos:
                out.append(self.seen)
                self.seen += 1
        return out

    def forget(self):
        """Listening is off: nothing stays pending."""
        self.low = self.seen
        self.done = {}

    # --- wait mode ---------------------------------------------------------------------
    def hold(self, to):
        """The time of the first unhit occurrence at or before `to`, or None: the clock may not
        pass it."""
        if not self.m:
            return None
        while self.time(self.low) <= to:
            if self.low not in self.done:
                return self.time(self.low)
            del self.done[self.low]
            self.low += 1
        return None

    def pending(self):
        """Ids the clock has reached that still wait for their hit (wait mode: the lit blades)."""
        return [k for k in range(self.low, self.seen) if k not in self.done]

    def hit_wait(self, blade, pos, window):
        """A strike in wait mode: takes the earliest unhit occurrence of that blade up to
        pos + window (so a slightly early strike counts). True if one was taken."""
        if not self.m:
            return False
        k = self.low
        while self.time(k) <= pos + window:
            if k not in self.done and self.blade(k) == blade:
                self.done[k] = True
                return True
            k += 1
        return False

    # --- score mode --------------------------------------------------------------------
    def hit_timed(self, blade, at, window):
        """A strike at time `at`: takes the nearest unhit occurrence of that blade within
        +-window. Returns how late it was in cells (negative = early), or None if none fits."""
        if not self.m:
            return None
        best = None
        k = self.low
        while self.time(k) <= at + window:
            if k not in self.done and self.blade(k) == blade:
                d = at - self.time(k)
                if -window <= d <= window and (best is None or abs(d) < abs(best[1])):
                    best = (k, d)
            k += 1
        if best is None:
            return None
        self.done[best[0]] = True
        return best[1]

    def misses(self, pos, window):
        """Blades whose stroke is now more than `window` in the past without a hit."""
        out = []
        if self.m:
            while self.time(self.low) + window < pos:
                if self.low in self.done:
                    del self.done[self.low]
                else:
                    out.append(self.blade(self.low))
                self.low += 1
        return out
