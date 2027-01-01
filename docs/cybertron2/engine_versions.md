# Engine versions

The engine's version is `cybertron2.engine.ENGINE_VERSION` (D5-34). Every run records it in `run.json` (`engine_version`) and in its
journal's provenance (`version`). It is bumped with every change to what the engine does; each version below says what changed and
why, with the decision and the commit. Runs before the constant existed are placed by their commit.

The thread is W-223 (a running log of every engine change, to be reapplied to the restructured engine). Which commit is v0.1 is
asked in Q-252; the default taken is Fallowmere's, 008566eb.

| Version | Commit | Date | Runs on it |
|---|---|---|---|
| v0.0 | 00c8cb9b (code 04de1f38) | 23 Nov 2026 | the Scattering's monoculture runs (m5_*), older by 19 engine files (Q-252) |
| v0.1 | 008566eb | 26 Nov 2026 | Fallowmere's monoculture runs (m1b_*); the base of every Narrowdale run |
| v0.1.1 | 7ead9565 | 13 Dec 2026 | Narrowdale runs 7 to 10 (each on the engine as it stood at its start; runs 1 to 3 before the plough fix) |
| v0.1.2 | 75944e28 | 14 Dec 2026 | the third bicultural worlds' test runs (Twinmere 3 and 3b, Fairwater 3b) |
| v0.1.3 | 5349a3c2 | 14 Dec 2026 | none |
| v0.2.0 | 74df0361 | 14 Dec 2026 | Fairwater 3c (to day 16); the four paired runs' first start, stopped at days 1 to 3 for v0.2.1 |
| v0.2.1 | 2a8e8779 | 15 Dec 2026 | the four paired runs on Fairwater and Wealdmarch (W-227); Wealdmarch 4 to day 31, Wealdmarch 5 to day 34 or later |
| v0.2.2 | 1c7681be | 18 Dec 2026 | Wealdmarch 4 and 5 from where v0.2.1 stopped (W-227) |
| v0.2.3 | this branch, 19 Dec 2026 | 19 Dec 2026 | none (publishing only; Wealdmarch 4 and 5 keep running on v0.2.2) |

## v0.2.3 (19 Dec 2026; W-227)

- **Publishing streams a run's tables instead of holding them whole** (a fix, so a patch number): `export` read each journal
  table into memory at once and kept about three copies of it while redacting; the privacy scan then read each Parquet file back
  whole. Wealdmarch 5's checkpoints (552 rows, 2.6 GB compressed, at day 69) took the publish to 14 GB and it was killed for
  memory on 19 Dec. Export now reads and writes in batches (32 rows for the compressed tables, 50,000 for the rest), the scan reads
  one column a batch at a time, and the file hash reads in chunks. The tables are the same (checked on m1_sonnet45: every journal
  table equal, every view's hash equal, the scan's hits equal). What a run does is unchanged.

## v0.2.2 (18 Dec 2026; W-227)

- **A tool's refusal no longer crashes when the tool lies in a pile or a cart** (a fix, so a patch number): when one without a tool
  in hand tries a technique that needs one, the refusal names the store where a tool lies; it read every container one may take
  from as a building's store, and a pile or cart (a numbered container) raised a KeyError. Wealdmarch 4 crashed so at day 31 on
  18 Dec. The refusal now names the store only for a building's store, else says "there is one here". Nothing else changes: the
  case crashed before, so no earlier run could have gone through it.

## v0.2.1 (15 Dec 2026; W-227)

- **A keep rule's floor is one total across its goods** (a fix to what the engine does, so a patch number; Zach chose it on 15 Dec:
  fix and restart the paired runs from day 0): `keep {"goods", "at least": N}` held N of EACH good the rule names, and a good's
  name that is also a kind ("grain": grain, rye, beans, oats) names the kind. In Wealdmarch 5 on day 1 the Fieldings' head set
  "at least 100 grain"; the store held 100 grain and 31 beans, the rule held both, and Hugh, Isabel, Joan and Walter went hungry
  beside 131 of food. The floor is now one total filled from the first-named good on (a kind in its order, "*" the store's goods
  by name): "at least 100 grain" holds the 100 grain and leaves the beans; with 70 grain it holds the 70 and 30 beans. "all" is
  as before (`book._floor_of`, used by `held` and `holding`). Every earlier run had the old reading.

## v0.2.0 (14 Dec 2026; W-226)

- **A hungry meal line names the share rule that kept one's food for others** (a change to what a person is told, so a minor
  number): a `share` rule that gives goods to others (`who` not including the eater) keeps those goods from the eater's meal
  (D2-339). A hungry eater who held or could take them was told "there was not enough for everyone". Fairwater 3b's Maud set
  "grain to the children, Eva, Beatrix and Richard, in that order" on day 29, held 4 to 6 grain each night, ate none of it, and
  died of hunger on day 31 with that line each morning. The line now reads, for example, "your rule 1 (“the salt fish goes to
  children”) keeps the salt fish for others, so you ate none of the 0.3 salt fish you could reach" (`book.meal` returns the share
  rules that kept goods from the eater, `kept_for`; `night._meal_record` sets why "shared off").

## v0.1.3 (14 Dec 2026; W-226)

- **Sites a world places by hand:** `wild: {sites: [{kind, node, parcel}]}` puts a beaver lodge, heronry or rookery at the start
  beside those the keyed draw gives, on a parcel where its land suits it (`switches.sites_placed`, `wild._seed_sites`); a parcel
  that does not suit is refused. Why: the draw gives a lodge to 0.15 of villages, and only on a brook through wood or meadow,
  which the generator never lays, so no generated world had a lodge and "break a dam" and beaver trapping could not happen
  (Zach, 14 Dec: the worlds "should also try to utilize all the mechanics that exist in the world"). A world without the key
  loads as before (the switches test that every world is unchanged passes).

## v0.1.2 (14 Dec 2026; W-226)

- **Calibration (D5-33; proposals/calibration_v0_1_2.md):** conception succeeds more often; sowing returns more, at the base and
  at the ceiling good tending reaches; hunting and the other food sources tuned. The values and their reasons are in the proposal.
- **Every household known (D5-32, replacing D5-17):** at the start everyone knows every household, where it lives and which
  people it is of (the world's `peoples`), as people known to them and as pinned lines, one a people; a child born in the run
  grows up knowing what its mother knew. A new unit, `engine/households_known.py`, called from `perceive.seed_knowledge` and
  `world.p_born`. A world turns it off with `households_known: false`.
- **The version itself (D5-34):** `ENGINE_VERSION`, recorded in run.json and the journal's provenance.

## v0.1.1 (13 Dec 2026): the edits after v0.1

Each is a fix or a build under its thread; the reason is in the commit and the decision.

| Commit | Date | What changed | Why |
|---|---|---|---|
| d72ac82b | 26 Nov | the arrival view counts the others about the place, not the one arriving | a lone traveller read "one person about the place" beside "nobody else" |
| ecc4efde | 26 Nov | a hungry meal names the household's rule that kept the food back | the Meades starved told "nothing more" |
| 2c2473fa | 27 Nov | "build weir" where one stands says how to add to it | Fallowmere runs could not tell how to extend a weir |
| e3ac7473 | 27 Nov | a too-heavy-to-set-off reply's acts read as written, so "go" sets off | 0 departures from 108 lighten calls |
| a49a2096 | 27 Nov | the carry limits shown, and what carrying gear does (D5-2) | no pack basket was made; the limit was learnt only from refusals |
| 158f5623 | 28 Nov | the smoke act's line says what it does; "mend gear" names what mends | 71 "already tended" refusals in a Fallowmere arm |
| f71f132e | 28 Nov | written craft lines behind a world setting (off by default) | the craft-lines comparison arms |
| e04fc588 | 28 Nov | vermin's sudden illness scaled to the worlds' own rat densities (D5-15) | illness at x1.9 to x3 everywhere, not x1.3 |
| 84f03eac | 28 Nov | the woodshed's line says it is fitted in a building | a builder was refused building it on open ground |
| 42e2ad78 | 28 Nov | a claim on another's building or herd is a dispute with no rights; a household that dies out leaves its holdings to be claimed (D5-20) | the claim hole |
| d2592645 | 28 Nov | a 5-hour usage stop for runs, off unless set (D5-21) | runs ran past the usage window |
| bae7aca7 | 29 Nov | a run-born child holds its mother's goal; in a world of peoples, played by its mother's model (D5-22, D5-23) | children came of age with no goal |
| d21c09b8 | 29 Nov | a plough or hoe breaks unbroken ground before turning a standing crop under (D5-24) | 68% of seed was ploughed under (seed_return_findings.md) |
| 23213887 | 29 Nov | take never matches an ownerless set trap by any word (D5-25) | traps taken by mistake |
| e2b66a25 | 29 Nov | seat models: a household's head on one model, the rest on another (D5-26) | the heads arms |
| 9c0016eb | 3 Dec | the kept lines shown as "Your long-term memories" (D5-28) | Zach |
| 0ac02b0f | 12 Dec | "give ... for" a person one works for reads the container it draws on | a crash in Fallowmere Sonnet 5.5 seed 2313, day 38 |
| 54ea1b85 | 12 Dec | a plough or hoe asks before turning a standing crop under (D5-29) | sowings still ploughed under on full fields |
| 170105ee | 12 Dec | seat models limited to named households (D5-30) | Narrowdale runs 7 and 8 |
| 7ead9565 | 13 Dec | seat models as a list of blocks, one a people (D5-31) | Narrowdale runs 9 and 10 |

Current as of 14 Dec 2026 (D5-32 to D5-34).
