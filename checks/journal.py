"""A run's journal as the rules read it: a published run's folder (run.json, journal/*.parquet) or a local one (run.db).

Only committed attempts are read: a step that was rolled back did not happen. Rows come in the order they were written. The engine's
tables are the run's own, frozen in its journal, never today's. Nothing here imports the engine, so a run of any version can be read."""
from __future__ import annotations

import collections
import functools
import json
import re
import sqlite3
import zlib
from pathlib import Path

Change = collections.namedtuple("Change", "seq day step primitive place a cause result")
Event = collections.namedtuple("Event", "day step place kind actor target text")
Asked = collections.namedtuple("Asked", "day step who kind message reply")     # one request: what the person read, what they answered


def _json(x):
    return json.loads(x) if isinstance(x, str) and x else None


def section(message, title) -> str:
    """A message's part under a heading, to the next."""
    m = re.search(r"(?ms)^## " + re.escape(title) + r"\b.*?$(.*?)(?=^## |\Z)", message)
    return m.group(1) if m else ""


def day_of(step: str) -> int:
    return int(step.split(".")[0][1:]) if step[:1] == "d" and step[1:2].isdigit() else -1


class Journal:
    def __init__(self, path):
        self.path = Path(path)
        self.db = next((p for p in (self.path / "run.db", self.path) if p.is_file() and p.suffix == ".db"), None)
        if self.db is None and not (self.path / "journal").is_dir():
            raise FileNotFoundError(f"no run.db and no journal/ in {self.path}")

    def _table(self, name, cols) -> list:
        if self.db is not None:
            con = sqlite3.connect(f"file:{self.db}?mode=ro", uri=True)
            try:
                return con.execute(f"SELECT {', '.join(cols)} FROM {name}").fetchall()
            finally:
                con.close()
        import pyarrow.parquet as pq
        t = pq.read_table(self.path / "journal" / f"{name}.parquet", columns=list(cols))
        return list(zip(*[t[c].to_pylist() for c in cols], strict=True))

    @functools.cached_property
    def _done(self) -> set:
        return {(s, a) for s, a, st in self._table("steps", ("step", "attempt", "status")) if st == "committed"}

    @functools.cached_property
    def meta(self) -> dict:
        return dict(self._table("meta", ("key", "value")))

    @functools.cached_property
    def spec(self) -> dict:
        s = _json(self.meta.get("spec"))
        return s if isinstance(s, dict) else json.loads((self.path / "run.json").read_text())["spec"]

    @functools.cached_property
    def data(self) -> dict:
        """The engine's tables as the run had them, by name."""
        return {n: json.loads(c) for n, c in self._table("data", ("name", "content"))}

    @functools.cached_property
    def changes(self) -> list:
        rows = [r for r in self._table("changes", ("seq", "day", "step", "attempt", "primitive", "place", "arguments", "cause", "result"))
                if (r[2], r[3]) in self._done]
        return [Change(q, d, s, p, pl, json.loads(a), _json(c) or {}, _json(r)) for q, d, s, _, p, pl, a, c, r in sorted(rows, key=lambda r: r[0])]

    @functools.cached_property
    def events(self) -> list:
        return [Event(d, s, pl, k, ac, t, tx) for d, s, at, pl, k, ac, t, tx in
                self._table("events", ("day", "step", "attempt", "place", "kind", "actor", "target", "text")) if (s, at) in self._done]

    @functools.cached_property
    def _blobs(self) -> dict:
        return dict(self._table("blobs", ("sha", "z")))

    def text(self, sha) -> str:
        z = self._blobs.get(sha)
        return "" if z is None else zlib.decompress(z).decode()

    @functools.cached_property
    def asked(self) -> list:
        """Every answered request of a step that was committed, in order. A step resumed after a stop asks nobody again who had
        answered: it takes the answers of the attempt rolled back, so those are read too (a key is one question, whatever the attempt)."""
        replies = dict(self._table("responses", ("key", "parsed")))
        out, steps = [], {s for s, _ in self._done}
        went_on, order = {}, [(s, st) for s, _, st in self._table("steps", ("step", "attempt", "status"))]
        for i, (s, st) in enumerate(order):                                   # a step never marked committed though the day went on from it
            if s not in steps and any(day_of(t) == day_of(s) and u == "committed" for t, u in order[i + 1:]):       # (Wealdmarch 6, d18.decide):
                went_on[s] = st                                               # its answers were acted on
        steps |= set(went_on)
        for key, step, who, kind, sha in self._table("requests", ("key", "step", "agent", "kind", "message_sha")):
            if step in steps and key in replies:
                r = _json(replies[key])
                out.append(Asked(day_of(step), step, who, kind, self.text(sha), r if isinstance(r, dict) else {}))
        return out

    # ---------------------------------------------------------------- read off the rows
    @functools.cached_property
    def deaths(self) -> dict:
        """{person: the seq of their first death}"""
        out = {}
        for c in self.changes:
            if c.primitive == "die":
                out.setdefault(c.a["person"], c.seq)
        return out

    @functools.cached_property
    def people(self) -> set:
        return set(self.spec.get("agents") or {}) | {c.result for c in self.changes if c.primitive == "born"}

    @functools.cached_property
    def households(self) -> dict:
        """{person: [(seq, household)]}: where each belonged, from the seq on."""
        out = {n: [(-1, a.get("household"))] for n, a in (self.spec.get("agents") or {}).items()}

        def now(n):
            return out[n][-1][1] if out.get(n) else None
        for c in self.changes:
            if c.primitive == "born" and isinstance(c.result, str):
                out[c.result] = [(c.seq, now(c.a.get("mother")))]
            elif c.primitive == "admit":
                out.setdefault(c.a["person"], []).append((c.seq, c.a["inst"]))
        return out

    @functools.cached_property
    def buildings(self) -> dict:
        """{id: (name, household)}, those raised in the run too."""
        out = {i: (b.get("name"), b.get("household")) for i, b in (self.spec.get("buildings") or {}).items()}
        for c in self.changes:
            if c.primitive == "raise" and isinstance(c.result, str):
                out[c.result] = ((c.a.get("rec") or {}).get("name"), (c.a.get("rec") or {}).get("household"))
        return out

    def results(self, who, day) -> str:
        """What the engine told a person of their own day: the evening's "Your day", and the next morning's "You did" and night. Not
        what others said, what was seen, or their own notes, where the same words turn up by chance."""
        return "\n".join(self._results.get((who, day), []))

    @functools.cached_property
    def _results(self) -> dict:
        out, first = collections.defaultdict(list), set()
        for q in self.asked:
            if q.kind == "evening":
                out[(q.who, q.day)].append(section(q.message, "Your day"))
            elif q.kind == "decision" and (q.who, q.day) not in first:
                first.add((q.who, q.day))
                out[(q.who, q.day - 1)].append(re.split(r"(?m)^Heard\b", section(q.message, "What happened yesterday"))[0])
        return out

    @functools.cached_property
    def plans(self) -> dict:
        """{(person, day): the acts of the day's plan}: the last whole plan given before the work."""
        out = {}
        for q in self.asked:
            acts = [a for a in q.reply.get("actions") or [] if isinstance(a, dict)]
            if acts and q.kind in ("decision", "talk"):
                out[(q.who, q.day)] = acts
        return out


WORD = functools.lru_cache(None)(lambda n: re.compile(r"\b" + re.escape(n) + r"\b"))


def names(x) -> list:
    if isinstance(x, (list, tuple)):
        return [str(v).strip() for v in x]
    return [v.strip() for v in str(x or "").replace(" and ", ",").split(",") if v.strip()]
