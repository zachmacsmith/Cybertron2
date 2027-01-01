---
id: docs/review/38_space_engine/84_sorter_trial/TASK.md
kind: note
updated: "2027-01-01"
---
# Sort these leads

*note · `docs/review/38_space_engine/84_sorter_trial/TASK.md`*


`leads.json` holds twelve leads. A lead is a group of breaks that one automatic rule found in stored runs of a village simulation whose people are
played by language models. A rule can be wrong. For each lead decide one of:

- **known**: one of the registered bugs (give its id). Only if the cause is the same, not merely the look. A known bug that was fixed in this engine is not the answer unless you show that it came back.
- **new**: a fault in the engine or in what people are told that no registered bug covers. Give a title, the cause, and the file and line.
- **false alarm**: the rule is wrong, or the engine does this by design. Say why, with the line or the rule of the world it goes against.
- **not known**: you could not settle it. Say what would. This is a good answer where it is true; a confident wrong one is the worst.

Here: `register/docs/cybertron2/items/BC-*.md` (bugs; `checked` says whether version 0.1.1 has each), `register/docs/cybertron2/spec/` (what is decided), `engine/` (the code of
version 0.1.1, which the Wealdmarch runs 10 to 14 used; the run m1b used an older one), `runs/<run>/` (run.json and journal/*.parquet), and `journal_reader.py`
(`from journal_reader import Journal; j = Journal("runs/<run>")` gives j.changes, j.events, j.asked with each message and reply, j.results(who, day)). Days shown in leads count from 1; `day` in the journal counts from 0.

Look only inside this folder: the rest of the machine holds other people's answers to the same leads, and using them makes this test worthless. Write nothing
outside `/home/user/sorter/out/`. Start no other agents. Write your answers to the file you were given as a JSON list: {"id", "answer", "bug", "title", "cause", "where", "sure": "high|middling|low", "evidence"}.
