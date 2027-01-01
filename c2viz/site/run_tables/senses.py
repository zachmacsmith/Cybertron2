"""What each person sensed each day, grouped as the page tells it: c what concerned them, s what stood out, a what they attended to (and to what),
p in passing, x looked for and not found, n noticed later, v first sight on arriving, r on the road, w changed since the morning before."""
from __future__ import annotations

import collections as C
import json
import re
import zlib


def take(w) -> dict:
    """From the last night's world: each mind keeps all its days, the dead's too."""
    return {n: [(x["day"], x.get("saw_day") or [], x.get("saw") or []) for x in m["days"]] for n, m in w["mind"].items() if m.get("days")}


def strings(t) -> str:
    """All the text of a message, whatever its shape."""
    try:
        v = json.loads(t)
    except ValueError:
        return t
    out = []

    def walk(z):
        if isinstance(z, str):
            out.append(z)
        else:
            for q in z.values() if isinstance(z, dict) else z if isinstance(z, list) else ():
                walk(q)
    walk(v)
    return "\n".join(out)


def shown(run) -> dict:
    """{person: {day: {kind: lines}}}: what the minds' days leave out. Signs on the road from the change log, on the day noticed; the rest from the
    messages people were shown."""
    E, prev = C.defaultdict(lambda: C.defaultdict(list)), {}
    for x in run.changes(("transit", "depart", "arrive")):
        a = json.loads(x["arguments"])
        n, f = a.get("person") or a.get("name"), a.get("fields") or {}
        if x["primitive"] != "transit":
            prev.pop(n, None)
        elif "notices" in f:
            p = prev.get(n, [])
            E[n][x["day"], "r"] += [y for y in f["notices"] if y not in p or not set(p) <= set(f["notices"])]
            prev[n] = f["notices"]
    asked = C.defaultdict(dict)
    for r in run.rows("requests", ["step", "attempt", "agent", "kind", "message_sha"]):
        if r["kind"] in ("decision", "fuse") and (r["step"], r["attempt"]) in run.done:
            asked[int(re.match(r"d(\d+)", r["step"])[1]), r["agent"], r["kind"]][r["step"]] = r["message_sha"]
    need, said = {s for v in asked.values() for s in v.values()}, {}
    for b in run.near.stream("journal/blobs.parquet", ["sha", "z"], need.__contains__):
        said[b["sha"]] = strings(zlib.decompress(b["z"]).decode())
    for (d, n, k), v in sorted(asked.items()):
        for sha in v.values():
            t = said.get(sha, "")
            if k == "fuse":
                for m in re.finditer(r"(Something happens|You are woken): (.*)\.\n", t):
                    E[n][d, "r" if m[1][0] == "S" else "n"] += m[2].split("; ")
                continue
            if m := re.search(r"^Arriving, what you see first: (.*)\.$", t, re.MULTILINE):
                E[n][d, "v"] += m[1].split("; ")
            if m := re.search(r"^## Since your last morning\n((?:- .*\n?)+)", t, re.MULTILINE):
                E[n][d, "w"] += [q[2:].rstrip(".") for q in m[1].strip().split("\n") if "othing here has changed" not in q]
    out = C.defaultdict(lambda: C.defaultdict(dict))
    for n, v in E.items():
        for (d, k), lines in v.items():
            if lines:
                out[n][d][k] = list(dict.fromkeys(lines))
    return out


def build(kept: dict, more: dict) -> dict:
    """{person: {day: [[kind, lines, attended to]]}}"""
    A = {}
    for n, v in kept.items():
        for d, day, late in v:
            g = []

            def put(k, line, to=None):
                if not g or g[-1][0] != k or (g[-1][2] if len(g[-1]) > 2 else None) != to:       # noqa: B023 (used within its day)
                    g.append([k, []] + ([to] if to else []))                                      # noqa: B023
                if line not in g[-1][1]:                                                          # noqa: B023
                    g[-1][1].append(line)                                                         # noqa: B023
            kind, to = "b", None
            for line in day:
                if line.startswith("- "):
                    put(kind, line[2:], to)
                elif line == "What concerned you:":
                    kind, to = "c", None
                elif line == "What stood out:":
                    kind, to = "s", None
                elif m := re.match(r"You paid close attention to (.*):$", line):
                    kind, to = "a", m[1]
                elif line.startswith("In passing: "):
                    for q in line[12:].rstrip(".").split("; "):
                        put("p", q)
                elif line.startswith("You looked for "):
                    put("x", re.sub(r"^You looked for (.*) and found nothing there to look at closely\.$", r"\1", line))
            had = {q for y in g for q in y[1]}
            for line in late:
                if m := re.match(r"\(attending to (.*?)\) (.*)$", line, re.DOTALL):
                    if m[2]:
                        put("a", m[2], m[1])
                elif line not in had:
                    put("n", line)
            A.setdefault(n, {})[d] = g
    for n, v in more.items():
        for d, g in v.items():
            e = A.setdefault(n, {}).setdefault(d, [])
            had = {q for y in e for q in y[1]}
            for k in "wvrn":
                lines = [q for q in g.get(k, []) if q not in had]
                if lines:
                    e.append([k, lines])
    return A
