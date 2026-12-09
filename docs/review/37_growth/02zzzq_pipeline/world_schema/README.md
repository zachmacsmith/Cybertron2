# The world format, measured (9 Dec; WV-8, A5; for proposals/world_schema.md)

- `shape.py` → `shape.json`: one build's stage layers (basin in a ring of hills, seed 12, people), each layer's structure and size.
- `gen_one.py`: build one world and write it as a world file (used for basin and coast, seed 12).
- `reads.py` → `reads_hand.json`, `reads_gen.json`: every key path `World(spec)` reads at load, by seed step (record ids as `*`),
  over the hand-made world files in `cybertron2/specs/` and the two generated worlds.
- `written.py`: the key paths a world file holds, against what the load reads.

Limits: the read walk misses wholesale C-level copies (`dict(x)`), and road ends keyed by place ids are not generalised. Run
from the repository root with `PYTHONHASHSEED=0`; the scripts' paths point at the session's scratch folder and are kept as
written.
