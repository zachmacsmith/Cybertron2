# Opus heads over Haiku households, against the three 5.5 monocultures (W-216)

Runs `mono_m1_heads` (Fallowmere, days 0 to 59) and `mono_m5_heads` (the Scattering, days 0 to 49), 29 Nov; each household head on
Opus 5.5, everyone else on Haiku 5.5, the seat passing with the headship (D5-26); no errors; both published to the dataset at
once (D5-27). Chart: `heads_vs_55.png` (`heads_vs_55.py`). Measures over days 0 to 29: `intermediate_measures.py`'s, run on all
eight arms.

| | Alive at end | Hunger deaths | Missed meals | Births | Food at end | Cost |
|---|---|---|---|---|---|---|
| Fallowmere, Opus heads (60 days) | 9 | 2 | 41 | 2 | 295 | $34.85 |
| Fallowmere, Opus 5.5 | 12 | 0 | 17 | 5 | 322 | $129.30 |
| Fallowmere, Sonnet 5.5 | 6 | 6 | 69 | 3 | 31 | $26.13 |
| Fallowmere, Haiku 5.5 | 1 | 9 | 61 | 0 | 115 | $1.86 |
| Scattering, Opus heads (50 days) | 10 | 9 | 82 | 6 | 126 | $33.84 |
| Scattering, Opus 5.5 | 9 | 9 | 72 | 10 | 214 | $112.52 |
| Scattering, Sonnet 5.5 | 0 (day 42) | 21 | 95 | 9 | 7 | $32.18 |
| Scattering, Haiku 5.5 | 0 (day 41) | 16 | 79 | 4 | 39 | $2.41 |

Old-age deaths fall on the same days in every arm (Fallowmere: Roger 49, Robert 52; the Scattering: Stephen 24), except Emma's in
Fallowmere, day 1 in the 5.5 arms and day 44 in the heads arm.

- **The seat passes as built.** Robert (Ashby) died of age on day 52 and Walter, his heir, is now on Opus; Ralph took the Fell headship
  and its seat. The Scattering's Holt was left with no head.
- **Survival sits with all-Opus, far above all-Haiku and all-Sonnet,** at about 27 to 30% of all-Opus's cost and about Sonnet's.
- **The food gain is mostly the engine, not the heads.** Over days 0 to 29 the heads arms sowed about what the Opus arms sowed (168
  against 187 in Fallowmere, 150 against 133 in the Scattering) and reaped about twice as much (558 against 330; 629 against 251):
  harvest per seed 3.35 and 4.2 against 1.77 and 1.87. The heads arms ran on the plough fix (D5-24: the plough breaks unbroken
  ground first, so seed goes on broken ground at ratio 4.5 and is not turned under); the 5.5 arms did not. The first harvest
  spike (Fallowmere about 400, the Scattering about 380, against Opus's 240 and 290) is that.
- **So the comparison that answers the question is not yet run:** an all-Haiku arm (and, for the ceiling, an all-Opus arm) on the
  current engine. All-Haiku costs about $2 a world for these spans.

## Which engine each arm ran on (asked 29 Nov; corrected the same day)

Each run's journal (`run.db`, meta `provenance`) holds the git commit, the dirty flag and a hash of every engine module at its start,
and each resume adds a segment with the code hash it resumed under. A first answer here, from the run log's times, was wrong; this
is from the journals:

| Arms | Commit at start | Code hash | Code changed on a resume |
|---|---|---|---|
| Fallowmere 5.5 (m1b_opus55, m1b_sonnet55, m1b_haiku55) | 008566eb, clean | 6a1e7be1 | no |
| The Scattering 5.5 (m5_opus55, m5_sonnet55, m5_haiku55) | 00c8cb9b, clean | 04de1f38 | no |
| Opus heads (mono_m1_heads, mono_m5_heads) | 3b00033b, clean | 52ffdb35 | no |
| Haiku controls (mono_m1_haiku55_e29, mono_m5_haiku55_e29) | 7e90723c, clean | 52ffdb35 | (running) |

Within each world the three 5.5 arms ran on one code throughout. The heads arms and the controls run on the identical engine code
(the same code hash; the commits between them touch no engine module). The arrival-view fix (d72ac82b) is in none of the
Scattering arms.
