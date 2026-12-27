---
id: QA-58
kind: ask
state: open
updated: "2026-12-09"
---

# How the night's parts go onto the scheduler (QA-58)

*open · arch*

## The question
Wave 1.2 (PR 92) put the day's eight steps on the scheduler; the night is still one step whose function N.night runs about fifteen parts in order (weather, sleeping places, fires, meals, spoilage, lots finished, camps, breaks, growth, skill fading, the wild, offers lapsing). The parts share one record the run reads after. (a) is structural and buildable now; (b) changes the journal's step keys, so branch points and checkpoint counts change; (c) extends the scheduler with an event that holds parts inside one bracket. Recommend (a) now, with (c) when wakes ([[WA-3 Reacting within the day|WA-3]]) need acts at night.

**Recommended:** a

**Default:** default taken (9 Dec, on the overhaul branch): each part its own scheduled event (b): the night split in place first with no change, then onto the scheduler, step keys alone differing


## Linked
- parent: [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]


## Mentioned by
- [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]
- *and 1 index or audit notes*
