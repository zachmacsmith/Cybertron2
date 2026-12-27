---
id: W-28
kind: thread
state: waiting
updated: "2026-12-22"
---

# The Cybertron 2 website (W-28)

*waiting · site (c2viz, session "Cybertron website") · touched 22 Dec (5 days ago)*

> **Next:** viewer files for the older runs published since 11 Dec

## What it is
The Cybertron 2 website: home, runs page, run explorer with each day's messages; viewer files on the Hub so it runs with no server (static on Netlify)

## Done so far, and what is left
built and pushed. Publishing a finished run with --push now also builds and uploads its viewer files from the local journal (redacted and scanned; --viewer / --no-viewer to force or skip), at Zach's request. --lean fetches only what the viewer reads; a build is about 12 times faster.

**Left:** viewer files for the older runs published since 11 Dec

## Where
- `main: c2viz/site/ (viewer_publish.py, static.py, server.py, run.html, web/), netlify.toml`
- `the Hub: `runs/<run>/viewer/`, `viewer/catalog.json``


## Mentioned by
- [[W-28b Build brief 4b written|Build brief 4b written (W-28b)]]
- [[L-129 A wiki of the world's rules, generated from the development process…|A wiki of the world's rules, generated from the development process… (L-129)]]
- [[Thread tracking a registry, hooks, checks and a commit schema|Thread tracking: a registry, hooks, checks and a commit schema]]
- *and 3 index or audit notes*
