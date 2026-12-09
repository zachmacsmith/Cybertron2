"""The scheduler (DA-16): events at a day and a time within it, run in order when they fall due.

Its borders: only the run (run.py) and branching (branch.py) use it. The run puts the day's steps on it and asks it what comes
next; branching reads the steps' order from DAY. Nothing else reads its queue, so it can be swapped for another without touching
the rest of the engine. The queue is the run's own, never part of the world's state: a resumed run builds it again from the day it
starts at.

The day's steps are recurring events (DAY), at their present places in the order. Acts at times of the day, the runner that asks
only people who are due, and wakes within the day (WA-3) are later uses of the same queue; none is built here. An event put on it
once (not recurring) lives only in this run's memory: a one-off event that must survive a resume will need writing to the journal
first (WA-3).
"""
from __future__ import annotations

import heapq
import itertools
from dataclasses import dataclass

# The day's steps as recurring events: (name, time, journalled). A time is the minute of the day an event stands at. For now it is
# an ordering key only (calibrate): the steps keep the order they have always run in, and which hour each stands at is not decided.
# A journalled step is opened and committed in the run's journal (its checkpoint, D4-65); the others are the runner's own business
# between steps (the week's stop before dawn, the day's work closed after the evening, the day's line and the end when no one lives).
DAY = (
    ("week's stop", 0, False),
    ("dawn", 360, True),
    ("decide", 370, True),
    ("talk.0", 380, True),
    ("work", 420, True),
    ("evening", 1140, True),
    ("work closed", 1170, False),
    ("settle", 1200, True),
    ("night", 1260, True),
    ("memory", 1380, True),
    ("day's end", 1439, False),
)
STEPS = tuple(name for name, _, journalled in DAY if journalled)      # the journal's steps, in their order


def time_of(name: str) -> int:
    """The time within the day of one of the day's steps."""
    return next(t for n, t, _ in DAY if n == name)


@dataclass(frozen=True)
class Event:
    day: int
    time: int
    name: str
    journalled: bool
    every: int | None                                                     # days until it comes again; None: once


class Scheduler:
    """A queue of events ordered by day, time within the day, and the order they were put on it."""

    def __init__(self):
        self._q: list = []
        self._n = itertools.count()

    def at(self, day: int, time: int, name: str, journalled: bool = False, every: int | None = None) -> None:
        heapq.heappush(self._q, (int(day), int(time), next(self._n), Event(int(day), int(time), name, journalled, every)))

    def daily(self, first_day: int, steps=DAY) -> None:
        """The day's steps from `first_day` on, each coming again the next day."""
        for name, time, journalled in steps:
            self.at(first_day, time, name, journalled, every=1)

    def run(self, until_day: int):
        """The events in order, each as it falls due, up to the start of `until_day`; a recurring one is put back for its next day
        when it is taken. The caller stops early by leaving the loop."""
        while self._q and self._q[0][0] < until_day:
            _, _, _, ev = heapq.heappop(self._q)
            if ev.every:
                self.at(ev.day + ev.every, ev.time, ev.name, ev.journalled, ev.every)
            yield ev
