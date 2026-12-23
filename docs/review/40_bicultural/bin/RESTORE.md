# Restoring the run queues in a new container (23 Dec)

A new cloud container keeps only what was pushed. The runs are on Hugging Face and resume from there:

1. `pip install pyarrow huggingface_hub`; `mkdir -p /home/user/mono1/bin /home/user/mono1/code`; copy this folder's scripts to
   /home/user/mono1/bin.
2. Engines, matched by the code hash in each run's `segments` table:
   - Wealdmarch v022: `git worktree add --detach /home/user/mono1/code/1c7681be 1c7681be` (code f771f49ca3b92ab8), and
     `ln -s 1c7681be /home/user/mono1/code/v022`.
   - The Scattering extension: `git worktree add --detach /home/user/mono1/code/00c8cb9b 00c8cb9b`, then in it
     `git am docs/review/39_monoculture/heads_backport_00c8cb9b.patch` (code 5da604138ff64c15).
3. `python3 -m cybertron2.engine fetch <run> --out /home/user/mono1/<run>` rebuilds run.db from the published journal.
4. Replay it with no model calls, which rewrites the day logs: from the engine's worktree,
   `python3 -m cybertron2.engine resume /home/user/mono1/<run> --workers 6 --until d<last published day>.memory`.
5. Write the published day count (lines of days.jsonl) to `<run>.published`, then start the queue scripts.
