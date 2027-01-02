"""B4-5: a person whose model changes loses the memory they wrote. No model is called: every answer is the stub below.

Eelmouth small. Katherine Brook is played by Haiku, her household's head Oliver by Opus. On the last night of her stretch of days
she writes a memory; at the next dawn the headship is hers, so the seat's model plays her (life.seat_models). Does the page she
opens that day with hold what she wrote the night before? The second arm is the same world, the same change of model, with one line of
the spec changed so that every model keeps its memory in one way. `--all`: four more arms, and the next request to write (minutes).
Run from the repository's root: python3 .../world.py"""
import contextlib
import io
import json
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from checks import trials                                                   # noqa: E402
from checks.journal import Journal                                          # noqa: E402
from cybertron2.engine import converse, life as LF, run as R                # noqa: E402
from cybertron2.infra import llm                                            # noqa: E402

WHO, OLD_HEAD, HAIKU, OPUS, SONNET = "Katherine", "Oliver", "claude-haiku-5-5", "claude-opus-5-5", "claude-sonnet-5-5"
WROTE = "I owe Nichola two loaves and the net is hid under the third stair."
off = converse.Conversations(tempfile.mkdtemp(), chunk=3, backend="api").offset(WHO)
DAY = next(d for d in range(2, 9) if (d - off) % 3 == 0)                    # the first day of a stretch: a memory was written the night before


def stub(model, system, user, schema, thinking_budget, max_tokens):
    r = {"why": "", "actions": [], "memory": WROTE}                         # "memory" is read only when it was asked for
    return json.dumps(r), r, "", {}


def play(rest=HAIKU, head=OPUS, change=True, memory=None) -> dict:
    s = trials.copy.deepcopy(trials._base())
    s["days"], s["seat_models"] = DAY + (4 if "--all" in sys.argv else 1), {"head": head, "rest": rest}
    s["memory"] = {**s["memory"], **(memory or {})}
    dawn, apply_ = LF.dawn, llm._api

    def handed_over(w):                                                     # as on a death: the office passes before the dawn sets the models
        if change and w.d == DAY:
            hh = w.household_of(WHO)
            w.apply("office", None, inst=hh, field="head", value=WHO)
        return dawn(w)
    LF.dawn, llm._api = handed_over, stub
    try:
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
            (Path(t) / "s.json").write_text(json.dumps(s))
            R.run(str(Path(t) / "s.json"), t + "/run", backend="api", ungated=True, workers=4)
            j = Journal(t + "/run")
            page = next(q.message for q in j.asked if q.who == WHO and q.kind == "decision" and q.day == DAY)
            wrote = [q for q in j.asked if q.who == WHO and q.kind == "memory" and q.day == DAY - 1]
            ask = next((q.message for q in j.asked if q.who == WHO and q.kind == "memory" and q.day >= DAY), "")
            sw = [(c.day, c.a["value"]) for c in j.changes if c.primitive == "set" and c.a["ref"] == ["person", WHO] and c.a["field"] == "model"]
            m = json.loads((Path(t) / "run/state.json").read_text())["mind"][WHO]
    finally:
        LF.dawn, llm._api = dawn, apply_
    assert wrote and WROTE in str(wrote[0].reply), "no memory was written the night before"
    return {"shown": WROTE in page, "ask": "(nothing yet)" if "(nothing yet)" in ask else "holds it" if WROTE in ask else "-",
            "switched": [f"day {d + 1} to {v}" for d, v in sw], "in state": [k for k in ("own", "memory") if m.get(k)]}


def play_args(a: dict) -> dict:
    return play(**a)


FAULT, MENDED = "Haiku, then head on Opus", "the same, with memory.append_models: [] (every model rewrites one text)"
ARMS = {FAULT: {}, MENDED: {"memory": {"append_models": []}}}
if "--all" in sys.argv:
    ARMS |= {"no change of head": {"change": False}, "Sonnet, then head on Opus": {"rest": SONNET},
             "the same as the first, with memory.mode: append (every model keeps the queue)": {"memory": {"mode": "append"}},
             "Sonnet, then head on Haiku": {"rest": SONNET, "head": HAIKU}}

if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        got = dict(zip(ARMS, ex.map(play_args, ARMS.values())))
    for k, g in got.items():
        print(f"{'shown' if g['shown'] else 'LOST ':5}  {k}: {g}")
    print("gone" if got[FAULT]["shown"] else "STILL THERE")
