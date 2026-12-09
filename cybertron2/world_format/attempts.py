"""The attempts log: one line for every world a script tried, kept or not, and why (DV-5; world_as_built.md §2.6, level 2).

A seed loop that keeps the first world passing its own wishes is a draw conditioned on those wishes; the log keeps the draws it did
not keep, so a reader can see what the kept world was chosen from. `<store>/attempts/<series>.jsonl`, appended, never rewritten.
A refused attempt is not stored whole: under the same code it is remade from its statement and seed.

    log = Attempts("water/lake")
    for seed in seeds:
        ...
        log.add(statement, seed, "refused", reason="capacity", measures={...})
        ...
        att = log.add(statement, seed, "kept", measures={...})
        W.write(..., attempt=att)          # the built world's manifest points back to this line
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from cybertron2 import world_format as WF

OUTCOMES = ("kept", "refused", "set aside", "error", "passed")   # passed: every check met, not kept (the loop had one already)


class Attempts:
    def __init__(self, series: str, root: Path | None = None):
        self.series = series
        self.path = Path(root or WF.store()) / "attempts" / (series.replace("/", "__") + ".jsonl")
        self.n = len(self.path.read_text().splitlines()) if self.path.exists() else 0   # numbered across runs: the log is
        self._code = None                                                  # appended, so a second run's first try is not "1" again

    def add(self, statement: dict | None, seed, outcome: str, reason=None, measures: dict | None = None) -> dict:
        """One attempt: its statement's hash, seed, outcome (kept, refused by the generator's checks, set aside by the script's own
        wish, error), the reason in words and the measures that decided it. Returns the line, for the kept world's manifest."""
        if outcome not in OUTCOMES:
            raise ValueError(f"outcome {outcome!r}: one of {OUTCOMES}")
        if self._code is None:
            self._code = WF.code()
        self.n += 1
        line = {"series": self.series, "try": self.n, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "by": Path(sys.argv[0]).name, "statement": WF.statement_hash(statement) if statement is not None else None,   # as the manifest names it
                "family": WF.family_hash(statement) if statement is not None else None,          # every seed of the statement
                "seed": seed, "outcome": outcome, "reason": reason, "measures": WF.canon(measures or {}),
                "git": self._code["git"], "dirty": self._code["dirty"], "generator_sha": self._code["generator_sha"],
                "code_sha": self._code["code_sha"]}                       # all of cybertron2: the generator reads the engine too
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a") as f:
            f.write(json.dumps(line, default=str) + "\n")
        return line


def read(series: str, root: Path | None = None) -> list[dict]:
    p = Path(root or WF.store()) / "attempts" / (series.replace("/", "__") + ".jsonl")
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
