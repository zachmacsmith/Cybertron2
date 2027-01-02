---
id: BC-2
kind: bug
title: A fire in the open is accepted on a dry night's fuel, then silently fails in the rain
owner: "37.4"
state: open
created: "2026-12-27"
seq: 2
parent: ["W4-4"]
checked: [{"version": "0.1.0", "commit": "00c8cb9b6dba", "has": "yes", "where": "verbs.py:2945; night.py:459; run.py:644", "by": "site", "on": "2026-12-27"}, {"version": "0.1.1", "commit": "1c7681be53f5", "has": "yes", "where": "verbs.py:2963; night.py:459; run.py:672", "by": "site", "on": "2026-12-27"}]
note: Seen once by name (World 2, Opus 5.5 against Opus 5.6 heads, day 8). No count exists.
part: fire
reader_care: Some raw meals and cold nights on the road followed from people doing exactly what they were told was enough. Only people sleeping out who carry little spare fuel are affected.
reader_title: A campfire can fail in the rain without explanation
reader_what: Someone sleeping out is told how much fuel a fire needs, but the figure is for a dry night. Rain, snow or wind takes up to half as much again. If they carry too little, no fire is lit and nothing says why. When a wet night's fire does burn, the report still gives the dry figure.
seen: [{"run": "wealdmarch_10_ash-heads-opus55_reed-heads-opus56", "day": "8", "version": "0.1.1", "commit": "1c7681be53f5", "on": "2026-12-27"}]
size: some
sources: ["docs/review/44_wiki_check/v0.1.0/faults.json"]
sure: confirmed
sure_by: site, read in both engines 27 Dec
type: engine
---
- **What happens:** the `fire` act checks the fuel in hand against a dry night (1.5 heat) and says "You mean to light a fire
  tonight if you sleep out (1.5 heat: 3 firewood or 1.2 timber)". At night the fire burns 1.5 heat times the weather's fuel factor
  (rain, heavy rain and gale 1.5, snow 1.25), all or nothing. With fuel for a dry night but not a wet one, no fire is lit, no fuel
  is used, and no line says why; the person only reads "With no lit fire your grain went down raw and fed you little."
- **Evidence:** Wealdmarch 10, day 8: Ranulf gave 5 firewood to Fisher House as thanks for his bed, keeping about 3.5 ("At
  nightfall I start for home with a fire's worth of wood"); the act was accepted; that night it rained on the road ("the road was
  mud under the rain"); no firewood left his hands (no `destroy` of firewood at `d7.night`); he ate 2.5 grain raw (0.5 meals) and
  missed a meal.
- **Code:** the check, `cybertron2/engine/verbs.py:2948` (`_fire`: `need = heat.open`, no weather); the burn,
  `cybertron2/engine/night.py:460` (`open_fires`: `heat.open * weather_fuel`); the weather table, `data.py` `heat.weather`. The
  overhaul branch keeps the same check (`engine/verbs.py:1858`).
- **Why a fault:** the person did exactly what the engine said was enough. Two checks of one thing disagree, and the failure is
  silent.
- **Same root, a report fault:** "You lit a fire in the open (1.5 heat from what you carried)" (`run.py`, `night_lines`) always
  prints the dry night's heat, also on a wet night when 2.25 burned.
- **Under D4-126:** the silent failure is the fault; the night line should say why the fire did not catch.
- **Fix idea:** check against the night's weather when the act is taken (the weather is known by then), or warn that rain takes
  more; and a night line when a fire meant does not catch ("the rain took more fuel than you carried, and the fire would not
  catch"); print the heat that burned.
