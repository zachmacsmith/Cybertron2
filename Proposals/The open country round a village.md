---
id: docs/cybertron2/proposals/village_land.md
kind: proposal
updated: "2027-01-02"
---
# The open country round a village

*proposal · partly accepted: DD-17 · `docs/cybertron2/proposals/village_land.md`*

> the open country already stored round each village becomes land to graze, mow and clear


**Status:** partly accepted: [[DD-17 Villages have room to grow|DD-17]] (villages have room to grow). How is open ([[QD-22 Whether the open country already stored round each village becomes…|QD-22]]). Design only.
**Owner:** agent-D (author). The generator and the wild layer are 37.2's, places and parcels 37.4's.

## Summary

A village can use about 11 to 23 plots, while the world already stores about 19 km² of open country round it. That country would become land to graze, mow and clear. What then limits a village is its work, its winter hay and its wolves, not a line on the map.

## Why

Zach, 2 Jan: "It seems not that realistic for there to be like 2 little fields at [home] but 75 next door. Unless they are surrounded by cliffs what is beyond the 2 little fields...? Not more fields? Why?"

**What is beyond them, in the world's own record** (`wild.land.areas`, the ring of 2.5 km):

| Village | Plots people can use | of them grass | Round it, km² | of which pasture and meadow |
|---|---|---|---|---|
| Ashby (Wealdmarch) | 18 | 1 meadow, 3 fen | 19.3 | 15.9 |
| Reedholme (Wealdmarch) | 18 | 1 meadow, 3 fen | 19.3 | 16.1 |
| Fallowmere (M1) | 19 | 7 | 19.3 | 18.1 |
| Highcairn (M5) | 14 | 3, and 2 heath | 19.4 | 18.1, mostly hill pasture |

At the generator's 2 ha a plot, Ashby's grass alone is about 800 plots. People can hunt and gather there; nobody can graze, mow, claim or clear it.

**Why it is so.** The generator gives a village what its starting people need: fields for their bread, one plot of meadow for two households, and **pasture of one plot a household plus one** (`landgen/settle.py`, `allocate`), however much grass lies round it. An empty place gets 97 cells because a file asks for them. So the
difference between 2 and 75 is a setting, not land.

## The proposal ([[QD-22 Whether the open country already stored round each village becomes…|QD-22]])

1. **The ring becomes parcels.** One large parcel for each kind of ground that really lies there: "the open grass beyond Ashby", "the heath", "the wood". Nobody holds them at the start. They are ordinary parcels, as Westvale's 71-plot pasture already is, so grazing, hay and gathering work as they do now.
2. **Clearing takes a plot at a time.** Today a whole parcel must be cleared before any of it is a field. Plots cleared from the open ground become a field of their own, held by whoever cleared them ([[D4-60 New ground can be cleared for fields|D4-60]]).
3. **What lies there decides.** A village in a wood has wood to fell and little grass; one under cliffs has neither. Those are the villages that must take their herds elsewhere, or trade.
4. **The home plots stay as they are:** fenced, near, and held.

**What limits growth instead**
- **Winter.** Grass feeds nothing then ([[DD-16 People can take a whole herd to another place on purpose|DD-16]]), so a herd is as large as the hay cut and the stalls built for it.
- **Work:** clearing, ploughing, mowing, minding.
- **Wolves and straying,** worse out in the open than by the houses.

**What it changes elsewhere, plainly**
- **Going a day away for grass is no longer needed by most villages.** It matters for villages in woods, hills or marsh, in the season of the high pastures, and for markets, sales and moving house.
- **Commons pressure goes** where grass is plentiful. A world meant to test a crowded common must be made on crowded land, on purpose.
- **Food is easier** if many clear land. In 73 runs of 40 days or more, ground was made field 25 times, in at most 15 runs, though empty rich land lay a day off; so it may be slow. The capacity check should count the work people have, not only the plots.

## Alternatives considered

- **Only raise the plots** (say from 18 to 40): simple, but still a guess, still an edge with nothing beyond it.
- **One continuous land** ([[LD-3 One continuous land, where people make the places|LD-3]]): benched by Zach.

## Open questions

- Whether the open country becomes usable this way ([[QD-22 Whether the open country already stored round each village becomes…|QD-22]]).
- **What a plot is.** 2 ha for the land, about 0.1 ha by what a field yields ([[W-96 Space unified everywhere|W-96]]). Until that is settled, 800 plots is the land's count; by yield it would be far more.
- Whether wild grazers and cattle then eat the same grass.

## Affects

`landgen/settle.py`, `landgen/write.py`, `farm.py` (clear), the wild layer's ring, the capacity check, worlds' files. Existing worlds are not changed; new versions are made when a run is wanted ([[LD-12 New versions of Wealdmarch, Fairwater and Twinmere with pasture…|LD-12]]).

## History

- 2 Jan 2027: written from Zach's question; [[DD-17 Villages have room to grow|DD-17]] decided the aim.

## Sources

`run.json` of wealdmarch_12, m1b_opus56, m5_opus56; `landgen/settle.py`; [clearing.md](clearing.md).
