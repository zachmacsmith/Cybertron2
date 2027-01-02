"""Digests of one published run for the bug sweep (W4-4): what each person was told and what they did, the engine's refusals, and
the passages where a person sounds confused, so a reader can find interface faults, weird behaviour and physical nonsense.
    python3 digest.py <run folder (with run.json and journal/)> <out folder>
Writes: persondays.jsonl (one line a request: key, day, step, agent, model, kind, the results lines the message reported, the
reply's why, actions, tell, say and memory), refusals.tsv, refusal_patterns.txt (refusals grouped by their reason with numbers and
names blanked, most common first, with examples), confusion.jsonl (replies whose words suggest the person is puzzled, contradicted
or working around something) and README.txt (what each file is)."""
import collections, json, os, re, sys, zlib

import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

CONFUSED = re.compile(
    r"\b(cannot|can't|could not|couldn't|unable|not sure|unsure|unclear|confus\w*|strange|odd(ly)?|puzzl\w*|somehow|mystery|"
    r"no way to|refused|was refused|did not reach|didn't reach|went missing|vanished|disappeared|less than (there was|I expected)|"
    r"should have|expected|but (the|it|there|my|I)|yet (the|it|there|I)|although|even though|despite|for some reason|does not let|"
    r"won't let|will not let|not allowed|no option|only way|workaround|work around|again\b|still (no|not)|bug|error|glitch|"
    r"impossible|makes no sense|doesn't make sense|wrong|mistak\w*|misread|I thought|it seems|seems to|apparently|"
    r"not (listed|shown|offered)|is not here|nobody called)\b", re.I)


def blobs_for(path, shas):
    t = pq.read_table(path)
    sub = t.filter(pc.is_in(t["sha"], value_set=pa.array(sorted(shas))))
    return {s: zlib.decompress(z).decode() for s, z in zip(sub["sha"].to_pylist(), sub["z"].to_pylist())}


def results_lines(msg):
    """The lines the message reports as results of the person's own acts and the engine's refusals."""
    out = []
    for line in msg.splitlines():
        s = line.strip()
        if s.startswith(("You did:", "- Refused", "Refused:")) or "Refused:" in s:
            out.append(s[:2000])
    return out


def norm(reason):
    r = re.sub(r"\d+(\.\d+)?", "N", reason)
    r = re.sub(r"'[^']*'|“[^”]*”|\"[^\"]*\"", "'X'", r)
    r = re.sub(r"\b[A-Z][a-z]+(?: [A-Z][a-z]+)*\b", "Name", r)
    return r.strip()


def main(run, out):
    os.makedirs(out, exist_ok=True)
    j = os.path.join(run, "journal")
    rq = pd.read_parquet(os.path.join(j, "requests.parquet"))
    rs = pd.read_parquet(os.path.join(j, "responses.parquet"), columns=["key", "parsed"])
    parsed = dict(zip(rs.key, rs.parsed))
    msgs = blobs_for(os.path.join(j, "blobs.parquet"), set(rq.message_sha.dropna()))
    refusals, conf = [], []
    with open(os.path.join(out, "persondays.jsonl"), "w") as f:
        for r in rq.itertuples():
            day = int(str(r.step).split(".")[0][1:]) + 1 if str(r.step).startswith("d") else None
            msg = msgs.get(r.message_sha, "")
            p = parsed.get(r.key)
            if isinstance(p, str):
                try:
                    p = json.loads(p)
                except Exception:
                    p = {"raw": p}
            p = p if isinstance(p, dict) else {}
            res = results_lines(msg)
            rec = {"key": r.key, "day_shown": day, "step": r.step, "agent": r.agent, "model": str(r.responder).replace("model:", ""),
                   "kind": r.kind, "results_reported": res, "why": p.get("why"), "actions": p.get("actions"), "tell": p.get("tell"),
                   "say": p.get("say"), "memory": (p.get("memory") or "")[:1500] or None}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            for line in res:
                for m in re.finditer(r"Refused: ([a-z ]+?): (.*?)(?= Refused: |$| You | - )", line):
                    refusals.append((day, r.agent, rec["model"], r.key, m.group(1), m.group(2)[:300]))
            words = " ".join(str(x) for x in (p.get("why"), json.dumps(p.get("tell") or ""), json.dumps(p.get("say") or ""),
                                              (p.get("memory") or "")[:3000]))
            hits = sorted({m.group(0).lower() for m in CONFUSED.finditer(words)})
            if hits:
                conf.append({"key": r.key, "day_shown": day, "agent": r.agent, "model": rec["model"], "kind": r.kind, "hits": hits,
                             "why": p.get("why"), "tell": p.get("tell"), "say": p.get("say"),
                             "memory_excerpt": (p.get("memory") or "")[:1200] or None, "results_reported": res})
    pd.DataFrame(refusals, columns=["day_shown", "agent", "model", "key", "act", "reason"]).drop_duplicates().to_csv(
        os.path.join(out, "refusals.tsv"), sep="\t", index=False)
    groups = collections.defaultdict(list)
    for x in dict.fromkeys(refusals):
        groups[(x[4], norm(x[5]))].append(x)
    with open(os.path.join(out, "refusal_patterns.txt"), "w") as f:
        for (act, pat), xs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            people = len({x[1] for x in xs})
            f.write(f"{len(xs):6}  {people:3} people  {act}: {pat}\n")
            for x in xs[:3]:
                f.write(f"          e.g. day {x[0]} {x[1]} ({x[2]}): {x[5]}   [{x[3]}]\n")
    with open(os.path.join(out, "confusion.jsonl"), "w") as f:
        for c in conf:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    with open(os.path.join(out, "README.txt"), "w") as f:
        f.write(__doc__ + f"\nRun: {run}\nRequests: {len(rq)}; refusals: {len(set(refusals))}; refusal patterns: {len(groups)}; "
                f"replies with confusion words: {len(conf)}.\nThe raw journal is in {j} (events.parquet, changes.parquet, "
                "steps.parquet, requests.parquet, responses.parquet, blobs.parquet: zlib-compressed texts by sha; a request's "
                "message_sha and system_sha name its texts).\n")
    print(out, len(rq), "requests;", len(set(refusals)), "refusals;", len(groups), "patterns;", len(conf), "confusion replies")


if __name__ == "__main__":
    main(*sys.argv[1:3])
