# cybertron2: the engine on a graph of places

A multi-agent LLM society engine on a graph of places. Design, decisions and records: [docs/cybertron2/README.md](../docs/cybertron2/README.md).

## Run it

```
python -m cybertron2.engine run WORLD.yaml [--dir runs] [--experiment ID --arm ARM] [--days N] [--bots [POLICY]]
python -m cybertron2.engine replay runs/<name>
python -m cybertron2.engine publish RUN... [--push]
```

- Models are called through `claude -p` on the subscription (`LLM_BACKEND=claude_code`, the default) or the API
  (`LLM_BACKEND=api`).
- The engine names the run and prints where it is: `runs/20261224-131104_fallowmere_opus56` (start in UTC, world, models). A world file's
  `world:` is the place name used; `--experiment` is an id in [docs/cybertron2/experiments.yaml](../docs/cybertron2/experiments.yaml).
- `--bots` replaces every model with a scripted bot; `--bots POLICY` uses a livelihood's competent bots (`engine/bots_livelihood.py`).
  A smoke test and a check of the engine, not evidence about behaviour.
- `publish` writes runs to the Hugging Face dataset `zachmacsmith/cybertron2-runs`. It redacts this machine's ids, runs the privacy
  gate, and uploads only with `--push` and a write token in `HF_TOKEN`.
- The other commands (`resume`, `rewind`, `fork`, `continue`, `branches`, `export`, `import`): `python -m cybertron2.engine -h`.

## Packages

| Package | What it holds |
|---|---|
| `engine/` | the engine: the world state and its primitives, acts, the day and the night, senses, memory, prompts, the journal and replay, the run harness |
| `wild/` | wild animals, their ranges and hunting |
| `landgen/` | the land generator (worlds as a pipeline of stages, DA-1) |
| `peoplegen/` | the people generator: households, kin and founders |
| `capacity/` | what a world can feed, read from the engine's own rules (DA-2) |
| `infra/` | the model backend, the privacy scan and the dataset id, kept from Cybertron 1 |
| `specs/` | world files and the scripts that make them |
| `world_checks.py`, `fuel_budget.py` | analysis scripts used by world makers and tests |

## History

The first prototype (a round-loop engine started by `python -m cybertron2`, with `world.py`, `act.py`, `prompt.py`, `run.py` and
others at this package's top level) was removed on 8 Dec 2026 (overhaul build plan, step 1.2; DR-1). It is last present at commit
d526e831. Its runs on the dataset stay there; its two worlds (`hills_and_forest.yaml`, `forest_households.yaml`) went with it.
