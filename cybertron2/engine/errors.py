"""The engine's two faults, in a module that imports nothing, so any module may raise them (world.py re-exports both)."""


class Refused(Exception):
    """An act the world does not allow (the agent is told why). `code`: why, in one word (results.CODES)."""

    def __init__(self, *args, code="unsorted"):
        super().__init__(*args)
        self.code = code


class PlaceError(Exception):
    """A primitive touched something not at the place it acts in: an engine fault (D4-35)."""
