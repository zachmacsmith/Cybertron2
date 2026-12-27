# What worlds leave off, counted (27 Dec 2026)

**Thread:** WR-6 (DR-6). Made with `tools/world_settings.py`, which replaces the first rough count. The list of settings, with what a world loses without each, is
`tools/world_settings.yaml`; the engine reading one that is not on it fails a test. No world was changed.

| Built, and a world must ask for it | Worlds on `main`, of 50 | Worlds on the benchmark's branch, of 265 | Published runs, of 193 |
|---|---|---|---|
| The next day planned at the hearth (`evening: plan`) | none | none | none |
| Memory asked for in the evening (off on purpose, D4-80) | none | none | none |
| Crafts described in written sentences (`craft_lines`) | none | 2 | 8 |
| **The varied weather (`climate`)** | 11 | 22 | **30** |
| Founders who start with a livelihood's crafts and tools (`skills`) | 4 | 96 | 120 |
| Water and fishing | 15 | 119 | 128 |
| Wild animals, and buildings that wear in levels | 14 | 106 | 130 |
| Births and children | 31 | 160 | 146 |
| People's own notes, on the world's terms (`memory`) | 15 | 213 | 171 |
| Ages told | 28 | 226 | 185 |

## What it shows

1. **The varied weather is the clear case.** None of the 19 Wealdmarch, 11 Narrowdale, 23 `m5` and 20 `m1` runs had it. The 30 that did: 10 of the first live runs, 12 of the World 0 family, 3 water runs and 5 others.
2. **The fault runs the other way too: five settings do nothing on `main`.** `view`, `tags`, `learning`, `prompt` and `gates` are named by up to 189 of the 193 runs' worlds, and `evening: true` is another.
   They were made always on, or taken out, and the worlds still say them. Harmless today, but a reader would think they choose something.
3. **No misspelt setting** was found on `main` (three old names on the benchmark's branch, and `gate` in 3 runs, are read by nothing).

## Limits

- A run is counted by what its world's file said, not by what its engine then did: older engines read `learning` and `prompt`.
- 40 of the 233 published folders keep no world file in a journal, so they are not counted.
- Whether a feature was left off on purpose is not known, except the two marked so in the list. That is the next step, and needs the loader (agreed with arch and the generator's owner first)
  and Zach's answer on whether features are on by default (QR-9).
