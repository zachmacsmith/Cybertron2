---
id: docs/cybertron2/proposals/site_run_files.md
kind: proposal
updated: "2027-01-01"
---
# The run page's files on the Hub: tables arranged by day, rather than many small files

*proposal · discussion (QE-6) · `docs/cybertron2/proposals/site_run_files.md`*

> The new site's run page needs a run's words, thoughts, senses, holdings, memories and map a day at a time. Three ways of storing them were built for two runs and timed: small JSON files, tables (Parquet) arranged by day and read in parts, and one packed file. Tables come within about 0.1 s of small 


**Status:** discussion ([[QE-6 Whether to put the new site's extra files on Hugging Face|QE-6]])
**Owner:** site ([[W-28 The Cybertron 2 website|W-28]])

## Summary

The new site's run page needs a run's words, thoughts, senses, holdings, memories and map a day at a time. Three ways of storing them were
built for two runs and timed: small JSON files, tables (Parquet) arranged by day and read in parts, and one packed file. Tables come within
about 0.1 s of small files on a home connection with 9 files in place of about 180 to 280, and analyses can read them too. Recommended: tables.

## The proposal

Seven tables a run: `replies`, `messages`, `thinking`, `senses`, `holdings` (a group of rows each ten days), `minds` (a group each person), `map`
(a group each day). Beside them `index.json` (where each group lies) and `feet.bin` (every table's footer in one file, which saves a trip).
The page keeps `core.json` and `head.json`. The browser reads them with hyparquet and fzstd (24 KB compressed).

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

## Alternatives considered

- Small files: fastest by a little, about 80-175 more a run, of no use to analyses.
- One packed file: as fast, two files a run, but only the site can read it.

## Open questions

- Which existing tables (`tables/diaries`, `views/messages`, `views/holdings`) and the 100 `viewer/day` files these could replace.
- Search reads everything said in the run whichever way it is stored.
- The general builder, tried so far on two runs from scratch scripts.

## Affects

`c2viz/site/society/`, `c2viz/site/viewer_publish.py`, run_data_interface.md (the view tables).

## History

- 2027-01-01: written, after Zach asked whether the earlier storage redesign was not enough, and to build and compare.

## Sources

`docs/review/45_site_run_files/` (the builder, the reader and the timing scripts).
