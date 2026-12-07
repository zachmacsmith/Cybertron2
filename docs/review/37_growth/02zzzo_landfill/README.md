# 02zzzo: the generator that fills and repairs, the evidence (7 Dec 2026)

For W-114 and `proposals/generator_fill_repair.md`. The c2viz session, at Zach's request ("a deep exploration and scoped redesign
of the generator ... fills and repair rather than just building and rejecting").

| File | What |
|---|---|
| `patch_scripts.md` | the 18 world-making scripts: what each adds or changes that the generator cannot express |
| `spec_and_checks.md` | the specification language as built and as designed; the checks and the four models of capacity; the call order |
| `results.md` | the prototype's results: the default-world baseline, the full siting and land sweep, the sized lake, the use stage (livelihoods drawn, the run gate in the loop) |

The prototype is `proto/landfill/` (`fill.py`: facts, joint siting, control points; `battery.py`: the sweep; `baseline.py`: default
worlds with people; `uses.py`: livelihoods drawn and the gate in the loop; `summary.py`: the tables). It changes nothing in `cybertron2/`.
