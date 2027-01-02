# cybertron2: open questions and conflicts

Each item has an owner. This page is rendered from `docs/cybertron2/items/` by `tools/records.py`: write with the tool, never here.

**What goes here, and what does not (9 Nov):** this file holds **asks** (open questions, decisions and uncertainties for Zach or an
owner, and conflicts between documents that need a ruling) and **deferred** work ("Flagged for later": mechanics and systems to flesh
out properly later, not started; each row names what it waits on). Work **in progress** or **paused** (started, with something already
made) is in [WORK.md](WORK.md). Chores (spec write-ups owed, rows done but not struck through) are listed by `python3 tools/hygiene.py`.
An agent that goes ahead on a default closes the ask with `--by default`, so Zach can still change it.

## Conflicts between documents

| # | Conflict | Where | Proposed resolution | Owner |
|---|---|---|---|---|
<!-- records:conflicts -->

## Open questions (asks)

| # | Question | Where | Owner |
|---|---|---|---|
<!-- records:asks -->

## Offers and promises

What a session offered or promised Zach (D2-233, D2-239): each with its default and the date it applies, so an offer left
unanswered is neither lost nor re-asked. Written by `python3 tools/records.py new O ...`; closed with who settled it (D2-236).

| # | Offer or promise | Default | Default on | Owner |
|---|---|---|---|---|
<!-- records:offers -->

## Flagged for later (deferred)

Things Zach decided to add later, or parked, with where each is designed and what it waits on. Add a row whenever something is
flagged; strike it through when it is built or decided.

| # | Later | Decision | Designed in | Waits on | Owner |
|---|---|---|---|---|---|
<!-- records:deferred -->
