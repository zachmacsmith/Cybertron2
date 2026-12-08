# Legacy paths against the worlds Zach runs (build plan step 1.1, 8 Dec 2026)

Session arch, WA-8. Step 1.1 of [proposals/overhaul_build_plan.md](../../cybertron2/proposals/overhaul_build_plan.md): each legacy
path, with the worlds that use it, before anything is removed (DR-1: substitute, don't layer; DA-8: cutting code as an aim).

**The worlds** are the ones Zach named on 8 Dec ("the ones used for monocultural runs or very big shared runs"):
- World 0b (`tests/fixtures/world0b_sonnet55.yaml`, a copy of bench's);
- Fallowmere (m1) and the Scattering (m5), on bench's branch `claude/fervent-carson-601q18` only;
- the peoples world w4 (`specs/peoples/w4.yaml`);
- the multi-model runs world (`specs/water/runs_models.yaml`);
- Eelmouth (`specs/nutrition/eelmouth.yaml`).

**How measured:** each world was played by bots for six days on main (d526e831), under coverage.py. Eelmouth used the runs
livelihood's bots, the rest the plain bots. Bots reach less than models do; acts especially (§3).

## 1. Two bundles of settings

| Setting | World 0b | m1 | m5 | Eelmouth | peoples w4 | runs_models | All 150 world files with people |
|---|---|---|---|---|---|---|---|
| `prompt` | core | core | core | core | (old) | (old) | old 148, core 2 |
| `learning` | record | record | record | record | (old) | (old) | old 146, record 4 |
| `skills` | full depth | full | full | full | (none) | (none) | none 146 |
| `evening`, `tags`, `ages`, `view: beliefs` | on | on | on | on | on | on | on 132 to 134; off 16 to 18 |

- **The new bundle** (core prompt, learning as one record, skills) is used by four of the six worlds.
- **The old bundle** is used by the other two and by almost every other world file.
- **The worlds with no evening or tags** (16 to 18 files) are none of the six.

## 2. What the six worlds reach

Of 36,203 statements in `cybertron2/`:

| Reached by | Statements | Share |
|---|---|---|
| the four new-bundle worlds | 15,572 | 43% |
| only the two old-bundle worlds | 382 | 1% |
| none of the six | 20,249 | 55% |

The code only the old bundle reaches is small. Most is in `prompt.py` (108), `knowledge.py` (51, the old learning path),
`farm.py` (39) and `lore.py` (34).

## 3. The legacy paths

| Path | Where | Used by the six | Lines | Recommendation |
|---|---|---|---|---|
| **The first prototype**: the round-loop engine of October, still started by `python -m cybertron2` | `cybertron2/{__main__,act,combat,perceive,prompt,report,run,world}.py`, its test `tests/test_cybertron2.py`, its two worlds `specs/hills_and_forest.yaml` and `specs/forest_households.yaml` | none: reached by none of the six | 1,726 with its test | **Remove (1.2).** target.md §15 already retires it to a tag. The engine's publisher uses only three constants from `publish_hf.py`; they move into `engine/exchange.py`. |
| **The old prompt** (its system prompt, turn prompt and 38-verb list) | `CORE.on` false: `prompt.py`, `core.py`; a second copy of the morning's lines (`prompt.py:741` against the live `view.py:32`) | peoples w4, runs_models | 108 statements reached only by them; more in branches none of the six reach | **Zach's choice:** move w4 and runs_models to the core prompt (a change of what their agents read) and remove it, or keep it as a named arm with a condition for its removal (DR-1). The 146 other old-prompt worlds then freeze at a commit. |
| **The old learning path** | `knowledge.py` without `learning: record` | peoples w4, runs_models | 51 reached only by them | goes with the old prompt: the same two worlds |
| **The book's old rule kinds** (`OLD_KINDS`, read as before D2-339 and converted) | `book.py:40`, `:823` | the check runs; the conversion never fires in the six | a few dozen | **Remove** once no stored world or journal holds old kinds (DR-1: old runs reproduce at their commit) |
| **Worlds without the evening, tags or the beliefs view** | `evening`, `tags`, `view` off: about 25 sites | none of the six | not counted | **Remove with Q-101's answer:** the 16 to 18 files freeze at a commit |
| **The wild food fallback** (named by the critic, 8 Dec) | not located by search | — | — | to find before deciding |

## 4. What the 55% unreached is, and is not

It is not all dead code. Three kinds are mixed in:
1. **Build-time code inside the engine package:**
   - `founders.py` (1,411 statements), `generate.py` (391) and `livelihoods.py` (319) run when a world is made, not when it runs;
   - with `landgen/` and `peoplegen/` (5,000), and `capacity/`.

   They belong to the build stage (DA-1). They are used, just not by a run.
2. **What bots do not do:**
   - `verbs.py` 1,727 of 2,475 unreached;
   - `book.py` 620 of 1,193;
   - `roads.py` 505 of 642;
   - `agreements.py` 264 of 345.

   Models write rules, travel, trade and agree; the plain bots mostly do not. These are not evidence of dead code until an act tour
   or a replay of a model run has been measured.
3. **Code nothing uses:** the prototype (§3) is the clear case. The rest is found only after (2) is measured, then listed for
   Zach (DA-8's deletion step).

## 5. Order of removal

1. **The prototype** (1.2): nothing in the six worlds uses it. One pull request.
2. **The old prompt and the old learning path** (1.4): Zach chose to move w4 and runs_models (DA-10). Done before 1.3, since the
   old prompt's act list (`verbs.py:104`) still teaches the old kinds.
3. **The old rule kinds** (1.3). The six kinds go; reading a condition written as words stays until a model run shows it unused.
4. **Worlds without the evening, tags or the beliefs view** (1.5), with Q-101.

*Current as of 8 Dec 2026 (main d526e831).*
