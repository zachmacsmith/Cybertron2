"""The dataset's front page on Hugging Face (README.md): what is there, in short, worked out from the run catalogue, the experiments and the
engine's versions, so it is never edited by hand. It is written again with every upload of tables (tables.put_up).

    python -m cybertron2.engine card            print it, as the dataset stands now
    python -m cybertron2.engine card --push     and put it up

It lists experiments, not runs: `charts/catalog.json` and the website list those."""
from __future__ import annotations

import collections
import json

from cybertron2.infra import versions as VN

CODE = "https://github.com/zachmacsmith/Cybertron2"
WIKI = CODE + "/tree/main/docs/cybertron2/wiki"
OLD = "runs/README.md"                            # the index each upload used to write beside the runs
BENCHMARK = "society-eval-"

# The description is Zach's own, from zachmacsmith.com/projects: change it there first, and never reword it here.
HEAD = """---
license: cc-by-4.0
pretty_name: Cybertron 2 runs
tags:
- multi-agent
- llm-agents
- simulation
- agent-society
---

# Cybertron 2 runs

Rebuilding AI societies from the bottom up, from needs and households, with more decisions left to the models.

Cybertron 2 rebuilds AI societies from the bottom up: agents are given rich needs and a proper world to inhabit. Every agent exists at a place,
needs a steady supply of food and shelter, and can sense, act in and be affected by its surroundings, but it sees only where it stands and must
travel to learn more. Needs create motivation without telling agents what to want, and turn resources into real leverage: prime farming land, a
keen observation or a sought-after skill can all be traded, gatekept or fought over. Societies start from households and build up. In some runs,
finding partners created its own marriage market of gift-giving, with some parents arranging marriages while their children were still young.

Its main direction is SocietyEval, a benchmark for long-horizon, multi-agent capabilities, scored by population growth over long horizons. Even
preliminary runs where one model plays every agent clearly separate models, and the differences trace back to real decisions: when to reap, how
much fish to preserve, whether to carry food to a neighbouring village for the winter. Households led by Opus with Haiku members kept most of the
all-Opus outcome at about a quarter of the cost.

Code: [github.com/zachmacsmith/Cybertron2](https://github.com/zachmacsmith/Cybertron2). These runs are not comparable with the Cybertron 1 runs in
[charter-runs](https://huggingface.co/datasets/zachmacsmith/charter-runs).
"""

FILES = """
## Files

| Path | What it holds |
|---|---|
| `charts/catalog.json` | Every run with a journal: world, models, engine version, outcome, and the runs it compares with |
| `charts/experiments.json` | The experiments, and which runs belong to each |
| `charts/<run>.json` | One run in numbers a day |
| `runs/<run>/tables/*.parquet` | Tables for analysis: people, nights, meals, goods, acts, trades, diaries and more (`index.json` describes each) |
| `runs/<run>/journal/*.parquet` | The full record, enough to replay or continue the run |

Early runs have no journal, only text files such as `turns.jsonl`.

## Load

```python
import json
import pandas as pd
from huggingface_hub import hf_hub_download

repo = "zachmacsmith/cybertron2-runs"
runs = json.load(open(hf_hub_download(repo, "charts/catalog.json", repo_type="dataset")))["runs"]
nights = pd.read_parquet(f"hf://datasets/{repo}/runs/m5_opus56/tables/nights.parquet")
```

A whole run, from a checkout of the code:

```bash
python -m cybertron2.engine fetch m5_opus56 --out my_run
```
"""


def _cell(x) -> str:
    return " ".join(str(x).split()).replace("|", "\\|")


def _table(head, rows) -> str:
    line = lambda r: "| " + " | ".join(map(_cell, r)) + " |"
    return "\n".join([line(head), "|" + "---|" * len(head), *map(line, rows)]) + "\n"


def _count(n, one) -> str:
    return f"{n:,} {one}{'' if n == 1 else 's'}"


def _benchmarks(X, by) -> str:
    """Each set named as the benchmark: its worlds, who the model plays, the models and the engine, from the runs that count."""
    out = ""
    for i, x in (X.get("sets") or {}).items():
        if not i.startswith(BENCHMARK):
            continue
        rows = []
        for s in x["setups"]:
            setup = X["setups"][s]
            counts = (x.get("counts") or {}).get(s)
            runs = [r for r in setup["runs"] if counts is None or r["run"] in counts]
            played = {m for r in runs for m in r["models"]}
            on = sorted({(by.get(r["run"], {}).get("engine") or {}).get("version") or "not numbered" for r in runs})
            rows.append([setup["world"], "Everyone" if setup["plays"] == "everyone" else "Household heads of one people",
                         ", ".join([m for m in x["models"] if m in played] + sorted(played - set(x["models"]))), len(runs), ", ".join(on)])
        out += f"\n## {x['title']}\n\n{x['question']}\n\n" + _table(["World", "The model plays", "Models", "Runs", "Engine"], rows)
    return out


def _engines(runs, known) -> str:
    on = collections.Counter((r.get("engine") or {}).get("version") for r in runs)
    rows = [[f"[{v}]({WIKI}/{v})", _cell(me["headline"])[:1].upper() + _cell(me["headline"])[1:], on[v]] for v, me in known.items()]
    rows += [["Not numbered", "Test engines", sum(n for v, n in on.items() if v not in known)]]
    return "\n## Engine versions\n\nEach numbered version links to how its world works.\n\n" + _table(["Version", "What it is", "Runs"], rows) if known else ""


def _experiments(X) -> str:
    out = ""
    for a, title in (X.get("areas") or {}).items():
        mine = [x for x in X["experiments"] if x["area"] == a]
        if mine:
            out += f"\n### {title}\n\n" + _table(["Experiment", "Question", "Runs"], [[x["title"], x["question"], len({r["run"] for r in x["runs"]})] for x in mine])
    return "\n## Experiments\n" + out if out else ""


def card(runs: list, X: dict, folders: int, known=None) -> str:
    """`runs` are the catalogue's lines, with their versions; `X` is charts/experiments.json; `folders` counts every run there."""
    known = VN.versions() if known is None else known
    by, total = {r["name"]: r for r in runs}, lambda k: sum(r.get(k) or 0 for r in runs)
    facts = [["Runs", f"{folders:,}"], ["With a full journal", f"{len(runs):,}"], ["Experiments", len(X.get("experiments") or ())],
             ["Days lived, all agents", f"{total('person_days'):,}"], ["Cost of model calls", f"${total('cost_usd'):,.0f}"],
             ["Latest run started", max((r.get("started") or "")[:10] for r in runs) if runs else "none"]]
    return (HEAD + "\n" + _table(["In all", ""], facts) + "\nDays and cost count only runs with a full journal.\n"
            + _benchmarks(X, by) + _engines(runs, known) + _experiments(X) + FILES)


def now(repo: str, revision: str, runs: list) -> str:
    """The card for the dataset at a revision, with these catalogue lines."""
    from huggingface_hub import HfApi, hf_hub_download
    from huggingface_hub.errors import EntryNotFoundError
    try:
        with open(hf_hub_download(repo_id=repo, filename="charts/experiments.json", repo_type="dataset", revision=revision)) as f:
            X = json.load(f)
    except EntryNotFoundError:
        X = {}
    there = {x.path.split("/")[-1] for x in HfApi().list_repo_tree(repo, "runs", repo_type="dataset", revision=revision) if not hasattr(x, "size")}
    return card(runs, X, len(there | {r["name"] for r in runs}))


def main(push=False, repo=None) -> None:
    from huggingface_hub import (
        CommitOperationAdd,
        CommitOperationDelete,
        HfApi,
        hf_hub_download,
    )

    from cybertron2.infra import publish as P
    api, repo = HfApi(), repo or P.default_repo()
    sha = api.dataset_info(repo).sha
    with open(hf_hub_download(repo_id=repo, filename="charts/catalog.json", repo_type="dataset", revision=sha)) as f:
        runs = json.load(f)["runs"]
    text = now(repo, sha, runs)
    if not push:
        print(text)
        return
    ops = [CommitOperationAdd("README.md", text.encode())]
    if api.file_exists(repo, OLD, repo_type="dataset", revision=sha):
        ops.append(CommitOperationDelete(OLD))
    api.create_commit(repo, ops, commit_message="the dataset's front page", repo_type="dataset", parent_commit=sha)
    print("updated: README.md")
