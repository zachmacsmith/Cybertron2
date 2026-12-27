---
id: BC-2
kind: bug
state: open
updated: "2026-12-27"
---

# A fire in the open is accepted on a dry night's fuel, then silently… (BC-2)

*open · 37.4*

## Text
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
- **Under [[D4-126 When an act fails or does not do what the person meant, what they are…|D4-126]]:** the silent failure is the fault; the night line should say why the fire did not catch.
- **Fix idea:** check against the night's weather when the act is taken (the weather is known by then), or warn that rain takes
  more; and a night line when a fire meant does not catch ("the rain took more fuel than you carried, and the fire would not
  catch"); print the heat that burned.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
