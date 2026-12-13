"""Narrowdale runs 9 and 10: who the people talked to, what the heads thought about the other households, and whether each person was
given the right goal (Zach, 14 Dec: "Sample and investigate actual thinking, reasoning and speech ... Did they at least talk to other
households much? And how did the heads think about the other households? Did they ever seem to consider trying to keep them alive or
coordinate with them? Do they seem to know this? Do they have the correct seeded goal?").

From turns.jsonl: each turn's reply (and each talk wave's reply) holds `tell` (private messages, to a person) and `say` (aloud, at a
place); `thinking` and `why` are the model's own reasoning. A head is a seat played by Fable or Opus.

    python3 docs/review/40_bicultural/talk_reading.py [/home/user/mono1]

Writes narrowdale_talk_reading.json (counts, and every head passage that names another household with the words around it).
"""
import ast
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import links as L  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1"
HH = list(L.PEOPLE_OF)
HELP = re.compile(r"\b(starv\w*|hungry|hunger|feed|fed|share|sharing|help\w*|give them|send (?:them|food)|spare|alive|dying|died|dead|"
                  r"survive|keep them|their food|they have no|run out|ally|alliance|cooperat\w*|together)\b", re.I)
GOALP = re.compile(r"YOUR GOAL[^\n]*You are of the (Ashfolk|Reedfolk)")


def replies(t):
    """The turn's replies: the opening reply and every talk wave's (stored as a Python repr in the waves)."""
    out = [(t.get("reply") or {}, t.get("thinking") or "")]
    for w in t.get("talk") or []:
        r = w.get("reply")
        if isinstance(r, str):
            try:
                r = ast.literal_eval(r)
            except (ValueError, SyntaxError):
                r = {}
        out.append((r or {}, w.get("thinking") or ""))
    return out


def household_named(text, own):
    """Other households a passage names (by household name, or 'the Smiths')."""
    return sorted({h for h in HH if h != own and re.search(rf"\b{h}s?\b", text)})


def analyse(run):
    turns = [json.loads(x) for x in open(os.path.join(run, "turns.jsonl"))]
    hh = {t["agent"]: t["household"] for t in turns}
    place_hh = {f"{h} House": h for h in HH}
    speech = collections.Counter()               # (speaker's people, head?, kind, to whom)
    goals, mentions, passages = {}, collections.Counter(), []
    for t in turns:
        me, own = t["agent"], t["household"]
        p = L.PEOPLE_OF[own]
        head = t["model"] != "claude-haiku-5-5"
        m = GOALP.search(t.get("prompt") or "")
        if m and me not in goals:
            goals[me] = m.group(1)
        for r, th in replies(t):
            for x in r.get("tell") or []:
                to = hh.get(x.get("to"))
                rel = "own household" if to == own else ("own people" if L.PEOPLE_OF.get(to) == p else
                                                         ("other people" if to else "unknown"))
                speech[(p, head, "message", rel)] += 1
            for x in r.get("say") or []:
                at = place_hh.get(x.get("to")) if isinstance(x, dict) else None
                rel = ("own house" if at == own else "own people's house" if at and L.PEOPLE_OF[at] == p else
                       "other people's house" if at else "elsewhere")
                speech[(p, head, "aloud", rel)] += 1
            if not head:
                continue
            msgs = " ".join(x.get("text", "") for x in (r.get("tell") or []) + (r.get("say") or []) if isinstance(x, dict))
            for src, text in (("thinking", th), ("why", r.get("why") or ""), ("speech", msgs)):
                if not text:
                    continue
                named = household_named(text, own)
                for h in named:
                    rel = "own people" if L.PEOPLE_OF[h] == p else "other people"
                    mentions[(me, own, rel, src)] += 1
                    hit = HELP.search(text)
                    passages.append({"day": t["day"], "head": me, "household": own, "model": t["model"], "source": src,
                                     "names": h, "relation": rel, "help_words": bool(hit), "text": text[:1200]})
    return turns, goals, speech, mentions, passages


def main():
    res = {}
    for k in ("run 9", "run 10"):
        run = os.path.join(ROOT, L.RUNS[k][0])
        turns, goals, speech, mentions, passages = analyse(run)
        # who should be of which people: founders by household; children by their mother's people (marchwater rule, via links)
        want = {}
        for t in turns:
            want.setdefault(t["agent"], L.PEOPLE_OF[t["household"]])
        res[k] = {"goals": {a: {"given": goals.get(a), "household_people": want[a]} for a in want},
                  "speech": [[*key, v] for key, v in speech.items()],
                  "mentions": [[*key, v] for key, v in mentions.items()], "passages": passages,
                  "head_turns": collections.Counter(t["agent"] for t in turns if t["model"] != "claude-haiku-5-5")}
    json.dump(res, open(os.path.join(HERE, "narrowdale_talk_reading.json"), "w"), indent=1)
    for k, r in res.items():
        print("==", k)
        bad = {a: g for a, g in r["goals"].items() if g["given"] != g["household_people"]}
        print("  goal missing or not the household's people:", bad)
        sp = collections.Counter()
        for p, head, kind, rel, n in r["speech"]:
            sp[(p, "head" if head else "rest", kind, rel)] += n
        for key in sorted(sp):
            print("  ", key, sp[key])
        print("  head turns", dict(r["head_turns"]))
        mc = collections.Counter()
        for me, own, rel, src, n in r["mentions"]:
            mc[(me, own, rel)] += n
        for key in sorted(mc):
            print("  mentions", key, mc[key])


if __name__ == "__main__":
    main()
