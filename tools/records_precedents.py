"""Precedents (WR-5; docs/cybertron2/proposals/precedents.md): how Zach has ruled on questions like this one, for an agent that cannot ask.

  precedent "the question", or an ask's id [-n 3]

Drawn from the decisions, the asks answered with a decision or Zach's words, and what Zach said in passing (the later-notes that quote him).
Each is shown with its weight, Zach's words, the reason if one was given, whether it was changed since, by what and which part, and the
closest newer rulings. What changed a ruling is printed first and whole, never cut: a cut list once hid it from five readers
(docs/review/43_threads/ruling_age.md). Whether a ruling fits the question is the agent's to say, on the line left for it.
"""
from __future__ import annotations

import collections
import math
import re

import records as R
import records_threads as T

STOP = set("""a an and are as at be been but by can could did do does for from had has have how i if in into is it its may more most must no not of on one only
or our own should so some such than that the their them then there these they this those to too up us was we were what when where which who why will with would
you your zach conversation nov dec oct""".split())
RULE = re.compile(r"(?i)\b(?:is|be|make|makes|made|as)\b[^.?!]{0,25}\b(?:a|the) (?:\w+ )?rule\b|from now on|from here on|standing permission|never again")
HEDGE = re.compile(r"(?i)\b(?:maybe|perhaps|i guess|for now|not sure|probably|i think|might|leaning)\b")
REASON = re.compile(r"(?i)\b(?:because|since|so that|so we|otherwise|the point (?:is|of|was)|the reason|that way|which means|in case|if not)\b")
PASSIVE = re.compile(r"(?i)\b((?:partly |in part )?(?:replaced|amended|superseded|narrowed|changed|revised|reversed|overruled)(?: in part)?(?:,? (?:partly|in part))?) by (" + R.ID_RE + r")(\s*\((?:[^()]|\([^()]*\))*\))?")
ACTIVE = re.compile(r"(?i)\b(?:replac|amend|supersed|narrow|revis|revers|overrul|overrid)\w*(?![\w ]* by\b)[^.;]{0,60}?\b(" + R.ID_RE + r")\b")
ALIKE = 0.10                                                  # below this a case is about something else, and is not shown


def stem(w) -> str:
    for s in ("ations", "ation", "ings", "ing", "ies", "ers", "ed", "es", "er", "ly", "s"):
        if w.endswith(s) and len(w) - len(s) >= 3:
            return w[: -len(s)]
    return w


def terms(text) -> collections.Counter:
    text = re.sub(r"\b" + R.ID_RE + r"\b|\S+\.(?:md|py)\S*", " ", text.lower().replace("_", " "))
    return collections.Counter(stem(w) for w in re.findall(r"[a-z][a-z'’]{2,}", text) if w not in STOP)


class Index:
    """The cases as weighted words, for likeness: rare words count, common ones hardly."""
    def __init__(self, texts):
        self.tf = tf = {i: terms(t) for i, t in texts.items()}
        self.df = collections.Counter(w for t in tf.values() for w in t)
        self.n = len(tf)
        self.v = {i: self.vec(t) for i, t in tf.items()}

    def vec(self, tf) -> dict:
        v = {w: (1 + math.log(k)) * math.log((self.n + 1) / (self.df[w] + 0.5)) for w, k in tf.items() if self.df[w]}
        n = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / n for w, x in v.items()}

    def nearest(self, v, ids=None) -> list:
        got = [(sum(x * self.v[i].get(w, 0) for w, x in v.items()), i) for i in (ids if ids is not None else self.v)]
        return sorted((x for x in got if x[0] > 0), key=lambda x: -x[0])


    def search(self, q) -> list:
        """The cases for a question, best first (BM25; b=0.3 did a little better than likeness on 20 questions with a known ruling)."""
        k, b, qs = 1.2, 0.3, terms(q)
        mean = sum(sum(t.values()) for t in self.tf.values()) / max(self.n, 1)
        near = {i for s, i in self.nearest(self.vec(qs)) if s >= ALIKE}
        got = []
        for i in near:
            t = self.tf[i]
            size = k * (1 - b + b * sum(t.values()) / mean)
            got.append((sum(math.log(1 + (self.n - self.df[w] + .5) / (self.df[w] + .5)) * t[w] * (k + 1) / (t[w] + size) for w in qs if t[w]), i))
        return [i for _, i in sorted(got, key=lambda x: (-x[0], x[1]))]


# ---------------------------------------------------------------------- the cases
def quotes(text) -> list:
    """What stands in quotation marks: Zach's words, where a source gives them."""
    return [q.strip() for q in re.findall(r"[\"“]([^\"”]{3,})[\"”]", str(text or "")) if len(q.split()) > 1 or q.lower().strip(".") in ("yes", "no")]


def cases(items) -> dict:
    out = {}
    for i, it in items.items():
        k = it["kind"]
        if k == "decision":
            asks = [items[q] for q in R.as_list(it.get("decides")) if q in items]
            q = quotes(T.said(it.get("source")))
            own = it.get("by") in (None, "zach") and (q or it.get("by") == "zach" or re.search(r"Zach|conversation", str(it.get("source", ""))))
            if own:
                out[i] = {"id": i, "it": it, "asked": "; ".join(R.title_of(a) for a in asks), "words": q, "kind": "ruling",
                          "text": " ".join([it.get("body", "")] * 2 + q + [R.title_of(a) + " " + a.get("body", "") for a in asks])}
        elif k == "ask" and it.get("by") == "zach" and it.get("answer") and not any(i in R.as_list(d.get("decides")) for d in items.values() if d["kind"] == "decision"):
            out[i] = {"id": i, "it": it, "asked": R.title_of(it), "words": [str(it["answer"])], "kind": "ruling", "text": it.get("body", "") + " " + str(it["answer"])}
        elif k == "deferred" and re.search(r"Zach[^\"“]{0,60}[\"“]", it.get("body", "")):
            q = [m for m in re.findall(r"Zach[^\"“]{0,60}[\"“]([^\"”]{3,})[\"”]", it["body"])]
            out[i] = {"id": i, "it": it, "asked": "", "words": q, "kind": "remark", "text": it["body"]}
    return out


def weight(c) -> tuple:
    """The lowest its words allow. Only Zach raises one: a `weight` on the item, set with his words."""
    it = c["it"]
    if it.get("weight"):
        return str(it["weight"]), "Zach's word"
    if c["kind"] == "remark":
        return "remark", "said in passing: use it to ask a better question, never act on it alone"
    w = " ".join(c["words"])
    if not w:
        return "remark", "recorded as Zach's, but none of his words are kept: do not act on it alone"
    if RULE.search(w):
        return "rule", "his words call it one: follow it"
    h = HEDGE.search(w)
    return "ruling", "one case: a default in a like case, marked provisional" + (f"; hedged (\"{h.group(0)}\")" if h else "")


def reason(c) -> str:
    for q in c["words"]:
        for s in re.split(r"(?<=[.?!])\s+", q):
            if REASON.search(s):
                return s
    return ""


def order(it) -> tuple:
    return (str(it.get("created", "")), float(it.get("seq", 0) or 0))


def changes(items) -> dict:
    """old id -> [(new id, whether only in part, the words that say so)], from links and from wording on either side."""
    out: dict = {}

    def add(old, new, part, words):
        if old == new or old not in items or new not in items or items[old]["kind"] != "decision" or order(items[old]) > order(items[new]):
            return
        cur = out.setdefault(old, {}).get(new, (False, []))
        said = cur[1] + ([words] if words and not any(words in w for w in cur[1]) else [])
        out[old][new] = (cur[0] or part, [w for w in said if not any(w != x and w in x for x in said)])

    for i, it in items.items():
        if it["kind"] != "decision":
            continue
        for o in R.as_list(it.get("replaces")):
            add(o, i, False, "")
        rep = str(it.get("replaces_text", ""))
        for f in (it.get("body", ""), str(it.get("notes", "")), rep):
            for m in PASSIVE.finditer(f):
                add(i, m.group(2), "part" in m.group(1).lower(), (m.group(3) or "").strip(" ()"))
            for s in re.split(r"(?<=[.;])\s+", f):
                for m in ACTIVE.finditer(s):
                    if R.kind_of(m.group(1)) == "decision":
                        add(m.group(1), i, bool(re.search(r"(?i)\bpart|'s\b", s)), s.strip(" *"))
        rest = PASSIVE.sub("", rep)
        for s in re.split(r";\s+", rest):
            for o in re.findall(r"\b" + R.ID_RE + r"\b", s):
                add(o, i, s.strip(" .") != o, s.strip() if s.strip(" .") != o else "")
    return {o: [(n, p, w) for n, (p, w) in sorted(d.items(), key=lambda x: order(items[x[0]]))] for o, d in out.items()}


def changed_lines(i, items, ch) -> list:
    out = []
    for new, part, words in ch.get(i, []):
        whole = items[i].get("state") == "replaced" and not part
        out.append(f"   CHANGED{'' if whole else ' IN PART'} by {new} ({items[new].get('created', '')}): {R.title_of(items[new])}"
                   + (f"\n      which part: {' / '.join(words)}" if words else "" if whole else "\n      which part: not recorded; read both"))
    return out


def cmd_precedent(q, n=3) -> int:
    items = R.load_items()
    cs, ch = cases(items), changes(items)
    ix = Index({i: c["text"] for i, c in cs.items()})
    if q in items:                                            # an ask by its id: its own words
        q = R.title_of(items[q]) + ". " + T.cut(items[q].get("body", ""), 600)
    hits = ix.search(q)
    if not hits:
        print("No precedent: nothing Zach ruled on is close enough in words. Try other words, or ask.")
        return 1
    print(f"Closest to: {T.cut(q, 200)}\n")
    for i in hits[:n]:
        c, it = cs[i], cs[i]["it"]
        w, why = weight(c)
        day = str(it.get("created") or "")
        verb = {"remark": "said"}.get(c["kind"], "ruled")
        print(f"{i} · {verb} {day or 'on a day not recorded'}" + (f", {T.days(day)} days ago" if day else "") + f" · {w.upper()} ({why})")
        for line in changed_lines(i, items, ch):
            print(line)
        if it.get("state") == "replaced" and i not in ch:
            print("   CHANGED: replaced, by what is not recorded")
        if c["asked"]:
            print("   the question: " + T.cut(c["asked"], 200))
        if c["kind"] == "ruling" and it["kind"] == "decision":
            print("   outcome: " + T.cut(it.get("body", ""), 420))
        print("   Zach's words: " + (" / ".join(f"\"{T.cut(x, 260)}\"" for x in c["words"][:2]) or "not kept"))
        print("   reason: " + (f"\"{T.cut(reason(c), 220)}\"" if reason(c) else "not given"))
        later = [x for x in ix.nearest(ix.v[i], [j for j, d in cs.items() if d["kind"] == "ruling" and d["it"]["kind"] == "decision" and j != i
                                                 and order(d["it"]) > order(it)])][:3] if day else []
        if later:
            print("   newer rulings closest to it:")
            for _, j in later:
                print(f"      {j}, {cs[j]['it'].get('created', '')}: {T.cut(R.title_of(cs[j]['it']), 110)}")
        print("   why it fits this question: (yours to fill in; if you cannot, it does not)\n")
    if hits[n:n + 5]:
        print("Next closest, in a line each (one in full: precedent \"...\" -n, or open its id):")
        for i in hits[n:n + 5]:
            by = [f"{new}{' in part' if part or items[i].get('state') != 'replaced' else ''}" for new, part, _ in ch.get(i, [])]
            print(f"   {i}, {cs[i]['it'].get('created', '')}, {weight(cs[i])[0]}" + (f", CHANGED by {', '.join(by)}" if by else "")
                  + f": {T.cut(R.title_of(cs[i]['it']), 110)}")
        print()
    print("A default taken from one of these is provisional and is not itself a precedent. Never for spending, publishing, deleting or starting runs: ask.")
    return 0
