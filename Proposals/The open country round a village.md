---
id: docs/cybertron2/proposals/village_land.md
kind: proposal
updated: "2027-01-02"
---
# The open country round a village

*proposal · partly accepted: DD-17, DD-18 · `docs/cybertron2/proposals/village_land.md`*

> the open country already stored round each village becomes land to graze, mow and clear


**Status:** partly accepted: [[DD-17 Villages have room to grow|DD-17]] (villages have room to grow), [[DD-18 A place's land is what people there can reach, use and be back from…|DD-18]] (a place's land is what can be reached in a day). The parts below are the design for it. Design only. The fault is [[BD-15 A village's land is cut to what its starting families need, not what…|BD-15]].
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

**It was decided, and it contradicts the meaning of a place.** [[D4-11 Node scale if you could go there and be back before nightfall, it is…|D4-11]]: "if you could go there and be back before nightfall, it is the same node". [[D2-181 (Roads and region amended by D2-182.)|D2-181]] then sized each settlement's land "by its capacity target, not by its reach", and [[D2-161 Seed nodes below what they sustain|D2-161]] aimed for people at 60 to 70% of it "so growth presses later". The code does what
[[D2-181 (Roads and region amended by D2-182.)|D2-181]] said. [[DD-18 A place's land is what people there can reach, use and be back from…|DD-18]] replaces that part.

## Is this why populations stall? Mostly not, in the runs so far

Zach, 2 Jan: this "is likely why population levels almost always level off or plummet rather than rise". Checked on the runs of 80 days or more:

| | What was found |
|---|---|
| Shape | in Wealdmarch (64 at the start) numbers rise to 73 to 107 in the first year or so, then fall to 3 to 52 |
| Cause of death | starvation 1,156, old age 345, fever 97, sudden illness 48 |
| Fields | weak models starved with at most 32 to 53% of village fields under crop in any season; the best four reached 68 to 79%, in spring |
| Grain | on the median starving day the 15 Wealdmarch runs held from 780 to 5,500 grain in all, at about 1 a person a day. In the best run: 19,500 reaped in 100 days, 8,500 eaten, over 7,000 in store at the end, 20 people starved |
| After the crash | numbers went on falling though fields now lay empty |

- **So people starve beside grain.** Land was not the first limit in these runs: who has the grain was. Why it does not reach the hungry is its own question ([[QD-23 Whether to look into why people starve while grain lies in other…|QD-23]]).
- **The fence may still play a part, through who holds the land.** Eight of Wealdmarch's sixteen households are craft houses given 2 or 3 plots. They were 16 of the 20 starved in run 10, and 30 of 45 in run 12 (47 of 103 in run 13). With no free ground near, a poor house cannot make itself a field. Likely, not shown.
- **One sign for it:** Opus 5.6 in M1 sowed 38 plots beyond its village's fields over the run, and nobody there starved. One run.
- **It is a real ceiling later.** The world check put the two peoples' farm villages at about 195 people each at good work. Better players or longer runs would meet it.
- Small worlds are held by births too: that run went from 12 to 16 and back to 14 with no hunger at all ([[Q-250 Whether births are too low for a population to grow|Q-250]]).

## The proposal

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

## Land as a knob for how hard a place is

Zach, 2 Jan: this belongs to the world generation redesign he will come back to; land would be "one of the key productivity factors I can tweak to see how arduous each place is", beside fertility. So building this waits on that redesign ([[WV-6 The generator redesign|WV-6]]; the knobs are [[QV-21 The generator's knobs|QV-21]]), and the farming and herd numbers depend on it in turn.

To keep [[DD-18 A place's land is what people there can reach, use and be back from…|DD-18]] true, the knob should choose **what lies within reach** (a narrow valley, a wood, poor heath), not draw a line across land that is there.

## Alternatives considered

- **Only raise the plots** (say from 18 to 40): simple, but still a guess, still an edge with nothing beyond it.
- **One continuous land** ([[LD-3 One continuous land, where people make the places|LD-3]]): benched by Zach.

## Open questions

- Why people starve beside grain ([[QD-23 Whether to look into why people starve while grain lies in other…|QD-23]]).
- **What a plot is.** 2 ha for the land, about 0.1 ha by what a field yields ([[W-96 Space unified everywhere|W-96]]). Until that is settled, 800 plots is the land's count; by yield it would be far more.
- Whether wild grazers and cattle then eat the same grass.

## Affects

`landgen/settle.py`, `landgen/write.py`, `farm.py` (clear), the wild layer's ring, the capacity check, worlds' files. Existing worlds are not changed; new versions are made when a run is wanted ([[LD-12 New versions of Wealdmarch, Fairwater and Twinmere with pasture…|LD-12]]).

## History

- 2 Jan 2027: accepted in part: [[DD-18 A place's land is what people there can reach, use and be back from…|DD-18]] (A place's land is what people there can reach, use and be back from in a day, no).
- 2 Jan 2027, later: Zach: a place should be what can be reached in a day ([[DD-18 A place's land is what people there can reach, use and be back from…|DD-18]], answering [[QD-22 Whether the open country already stored round each village becomes…|QD-22]]). Checked whether the limit explains the falling populations: mostly not, so far.
- 2 Jan 2027: written from Zach's question; [[DD-17 Villages have room to grow|DD-17]] decided the aim.

## Sources

`run.json` of wealdmarch_12, m1b_opus56, m5_opus56; `landgen/settle.py`; [clearing.md](clearing.md); counts by `docs/review/42_transport/village_land_*.py`.
