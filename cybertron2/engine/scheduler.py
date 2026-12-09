"""The scheduler (DA-16): events at a day and a time within it, run in order when they fall due.

Its borders: only the run (run.py) uses it. The run puts the day's events (day.DAY) on it and asks it what comes next. Nothing else
reads its queue, so it can be swapped for another without touching the rest of the engine. The queue is the run's own, never part
of the world's state: a resumed run builds it again from the day it starts at.

An event names the journal step it belongs to: the run opens a step at its first event and commits it after its last, so a step
can span several events (the night's parts are events of the step "night") and an event of no step is the runner's own business.
An event put on it once (not recurring) lives only in this run's memory: a one-off event that must survive a resume will need
writing to the journal first (LA-4, WA-3).
"""
from __future__ import annotations

import heapq
import itertools
from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    day: int
    time: int                                                             # the minute of the day it stands at
    name: str
    step: str | None                                                      # the journal step it runs in; None: none
    every: int | None                                                     # days until it comes again; None: once


class Scheduler:
    """A queue of events ordered by day, time within the day, and the order they were put on it."""

    def __init__(self):
        self._q: list = []
        self._n = itertools.count()

    def at(self, day: int, time: int, name: str, step: str | None = None, every: int | None = None) -> None:
        heapq.heappush(self._q, (int(day), int(time), next(self._n), Event(int(day), int(time), name, step, every)))

    def daily(self, first_day: int, events) -> None:
        """Events [(name, time, step)] from `first_day` on, each coming again the next day."""
        for name, time, step in events:
            self.at(first_day, time, name, step, every=1)

    def run(self, until_day: int):
        """The events in order, each as it falls due, up to the start of `until_day`; a recurring one is put back for its next day
        when it is taken. The caller stops early by leaving the loop."""
        while self._q and self._q[0][0] < until_day:
            _, _, _, ev = heapq.heappop(self._q)
            if ev.every:
                self.at(ev.day + ev.every, ev.time, ev.name, ev.step, ev.every)
            yield ev
