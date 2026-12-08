---
id: docs/review/37_growth/02zzzq_pipeline/ranges/profile.md
kind: note
updated: "2026-12-08"
---
# Where a world's build time goes (8 Dec; WV-11, LV-3)

*note · `docs/review/37_growth/02zzzq_pipeline/ranges/profile.md`*


Three builds with people, one process each, no other load, profiled with cProfile (`ranges/prof.py`; the sweep's settings:
`days: 32`, `season_days: 8`, climate era steady, packs wild and water). Branch `claude/eloquent-cori-2382wu` at 84d6ba30.

| Build | Wall | People |
|---|---|---|
| basin in a ring of hills, seed 11 | 61.5 s | 38 |
| basin in a ring of hills, seed 12 | 63.5 s | 55 |
| coast, seed 13 | 64.6 s | 44 |

## By stage (basin, seed 12)

| Stage | Time | Of which |
|---|---|---|
| land | 3.5 s | |
| places | 7.4 s | roads' shortest paths 5.6 s (9 calls of `roads.dijkstra`) |
| holdings and the world's checks | 5.9 s | one engine World (`checks`) |
| people | 0.5 s | |
| work | 19.5 s | the run gate: two engine Worlds 12.9 s; `society.by_land`: one World 6.7 s |
| minds and the economy check | 18.7 s | `known_at_load`, `customs_and_lore`, `economy._world`: one World each, about 6 s each |
| finish | 6.2 s | `_predators`: one World 5.7 s |

## The finding

**79% of a build (50.2 of 63.5 s) is the engine's `World` being constructed eight times inside one build**, by seven callers:
the run gate (twice), `society.by_land`, `society.known_at_load`, `society.customs_and_lore`, `economy._world`, `write.checks` and
`write._predators`. Each construction runs `engine/wild.py: seed`, the wild layer's history before day 0 (ten years of
`ecology.step`, 2,560 steps), at about 5.8 s each: 46.6 s of the 63.5.

Inside that history, half the time is the climate's day weather (`climate.env` → `climate.day` → `_next`, 21.8 s), and of that 9.9 s
is `climate.rng`, a `random.Random` seeded anew 400,072 times; `round()` is called 20.6 million times (8.8 s).

**What the history reads** (`engine/wild.py` `seed`, `model`, `weather`): the world's wild land (`spec.wild.land`), the wild knobs,
the kinds and runs switched off, the calendar, the climate at each node, and the seed's draws. Not the people, holdings, buildings
or claims. So the eight constructions within one build compute the same history eight times, if nothing between them changes those
inputs; that is to be verified, not assumed (step 0 of `proposals/ranges.md`).

The same history is paid again when a run loads the world (the sweep's load times, 3.4 to 5.9 s a world).

**The coast build (seed 13) is the same, more so:** ten constructions (the run gate went more rounds), 55.3 of 64.6 s (86%), the
history 52.3 s of it; its roads took 2.6 s.

## What it means

- **Computed once a build**, the history leaves about 63.5 − 7 × 5.8 ≈ 23 s a build: roughly 2.7 times faster, with no change to
  what is built.
- **The rest:** roads' shortest paths (5.6 s), the climate's reseeded Random (a smaller share once the history runs once), and the
  remaining engine loads without the history (about 0.5 s each).
- **Parallel:** a build holds about 230 MB; this container has 4 cores and 15 GB, so 4 builds at once. Thirty seeds: about 8 minutes
  now (30 × 63 s / 4), about 3 minutes with the history once.
- **Land only** (`--upto land`): about 3.5 s a world, so 30 seeds of a land question in under a minute on 4 cores.
