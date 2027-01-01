---
id: docs/cybertron2/proposals/site_run_files.md
kind: proposal
updated: "2027-01-01"
---
# The run page's files on the Hub: tables arranged by day, rather than many small files

*proposal · accepted: DE-7 · `docs/cybertron2/proposals/site_run_files.md`*

> The new site's run page needs a run's words, thoughts, senses, holdings, memories and map a day at a time. Three ways of storing them were built for two runs and timed: small JSON files, tables (Parquet) arranged by day and read in parts, and one packed file. Tables come within about 0.1 s of small 


**Status:** accepted: [[DE-7 Every published run has page files, runsrunsite|DE-7]]
**Owner:** site ([[W-28 The Cybertron 2 website|W-28]])

## Summary

The new site's run page needs a run's words, thoughts, senses, holdings, memories and map a day at a time. Three ways of storing them were
built for two runs and timed: small JSON files, tables (Parquet) arranged by day and read in parts, and one packed file. Tables come within
about 0.1 s of small files on a home connection with 9 files in place of about 180 to 280, and analyses can read them too. Recommended: tables.

## The proposal

Seven tables a run: `replies`, `messages`, `thinking`, `senses`, `holdings` (a group of rows each ten days), `minds` (a group each person), `map`
(a group each day). Beside them `index.json` (where each group lies) and `feet.bin` (every table's footer in one file, which saves a trip).
The page keeps `core.json` and `head.json` (with the map's ground laid out once, by `layout.js`) and takes `more.json` (counts of things held,
ground, household rules). All of it lies in `runs/<run>/site/`. The browser reads them with hyparquet and fzstd (24 KB compressed).

## Why: measured 1 Jan 2027

Simulated Hub delays (90 + 60 ms), median of up to three loads, seconds until the view is complete:

| View | Run | Small files | Tables | Tables, footers together | One packed file |
|---|---|---|---|---|---|
| Transcript, home | Opus 5.6, World 1 | 1.06 | 1.24 | 1.09 | 1.06 |
| Transcript, home | World 2 | 1.34 | 1.54 | 1.38 | 1.32 |
| Profile, home | Opus 5.6, World 1 | 1.35 | 1.38 | 1.22 | 1.22 |
| Profile, home | World 2 | 1.52 | 1.60 | 1.46 | 1.37 |
| Search, home | Opus 5.6, World 1 | 1.69 | 1.92 | 1.77 | 1.73 |
| Search, home | World 2 | 2.80 | 3.10 | 2.97 | 3.00 |
| Transcript, phone | World 2 | 3.09 | 3.41 | 3.60 | 3.21 |
| Search, phone | World 2 | 7.96 | 8.85 | 8.52 | 8.44 |

- The data read back is the same as the small files', except that a person who sensed nothing that day has no row.
- On the real Hub a browser can read part of a published table: about 0.2 s a part, the same as a small file, with no extra permission request.
- The run page's tables are not on the Hub, so the views themselves were not timed there.

## Tried on ten runs, 1 Jan 2027

The builder is `c2viz/site/run_tables/`: `python -m c2viz.site.run_tables RUN...` reads a run from the dataset and writes its files here; it uploads nothing.
The new site now reads only these files. Times are seconds to a complete view on simulated home broadband (Hub delays 90 + 60 ms).

| Run | Days, people | Files | Charts | Transcript | Profile | Map |
|---|---|---|---|---|---|---|
| `m5_opus56`, World 1 | 100, 33 | 9.0 MB | 1.0 | 1.6 | 1.6 | 16.3 |
| `wealdmarch_10_...`, World 2 | 100, 129 | 21 MB | 1.1 | 1.8 | 1.6 | 8.2 |
| `m5_haiku45`, World 1 | 37, 19 | 2.7 MB | 0.9 | 1.4 | 1.5 | 17.1 |
| `m1b_haiku55`, World 3 | 99, 12 | 3.4 MB | 0.9 | 1.4 | 1.5 | 15.1 |
| `craftlines_fallowmere_haiku55` | 60, 12 | 2.9 MB | 0.8 | 1.4 | 1.4 | 12.9 |
| `water_runs_models_r1`, nine models | 30, 67 | 5.7 MB | 0.9 | 1.6 | 1.5 | 5.7 |
| `narrowdale_1_...`, two peoples | 46, 34 | 3.1 MB | 0.9 | 1.4 | 1.4 | 5.6 |
| `fairwater_4_...`, two peoples | 5, 36 | 0.8 MB | 0.8 | 1.4 | 1.4 | 6.3 |
| `p1_brookend` | 32, 8 | 0.7 MB | 0.8 | 1.4 | 1.4 | 1.9 |
| `gp_copper_memory` | 6, 4 | 0.1 MB | 0.8 | 1.3 | 1.3 | 1.8 |

- About 55 views of each run were opened in a browser: none threw or failed to load. In the four largest worlds the map passed the 40 s limit
  with several pages drawing at once; those times are before its ground was stored.
- People alive, births and deaths agree with the published charts on every day of every run; food held is within 0.5 meals.
- The published day files (`viewer/day`) leave some foods out of the store totals in two older runs (up to 90 meals), so food is counted from the
  goods themselves. The present site's explorer still shows the wrong totals for those runs.
- Every run together would be about 0.7 GB, going by person-days. A run takes seconds to a few minutes to build; the World 2 run took ten, nine of them
  drawing map days the dataset lacked (it has 38 of 100).
- `charts/all.json` (every run's daily numbers) is on the Hub: the home page takes 6 requests in place of 123.

## Alternatives considered

- Small files: fastest by a little, about 80-175 more a run, of no use to analyses.
- One packed file: as fast, two files a run, but only the site can read it.

## Open questions

- Which existing tables (`tables/diaries`, `views/messages`, `views/holdings`) and the 100 `viewer/day` files these could replace.
- Search reads everything said in the run whichever way it is stored.
- The map's first picture takes 13 to 17 s in the large worlds.
- Four runs were published again on 25 Dec without new tables or charts ([[QE-7 Whether to replace the charts and tables of four runs that were…|QE-7]]), so the comparison charts stop early for them; their page files were made
  from tables built fresh. Remaking theirs on the Hub replaces files there, so it waits for Zach.
- 113 of the older `viewer/head.json` files carry the folder path of the machine that built them. The page files do not, and their upload now refuses one.

## Affects

`c2viz/site/society/`, `c2viz/site/viewer_publish.py`, run_data_interface.md (the view tables).

## History

- 2027-01-01: written, after Zach asked whether the earlier storage redesign was not enough, and to build and compare.
- 2027-01-01: the general builder written and tried on ten runs (Zach: "Yes try on multiple other runs"); the combined charts file added to the Hub.
- 2027-01-01, later: built for all 183 runs in 52 minutes (488 MB) and put on the Hub (Zach: "build the runs and open the PR"). A run being published
  now gets its page files by itself (`run_tables.__main__.after_publish`). People alive agrees with the published charts on every shared day of every run. [[DE-7 Every published run has page files, runsrunsite|DE-7]].

## Sources

`docs/review/45_site_run_files/` (the first comparison's builder and reader; the timing, walking and checking scripts).
