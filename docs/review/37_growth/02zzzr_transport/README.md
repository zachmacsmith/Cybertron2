# Moving goods: what people do in the runs, and transport as a test of coordination

1 Jan 2027. An exploration at Zach's ask ("What about transport and different ways of moving materials? ... mechanics that help ...
benchmarking specific coordination mechanisms etc that might not already be"). Nothing here is decided and nothing is built.

## How it was measured

99 published runs (one people: Fallowmere, the Scattering, World 0; two peoples: Marchwater, Narrowdale, Twinmere, Fairwater,
Wealdmarch). Each run's `journal/changes` was replayed from its start to get what each traveller held at every `depart` (3,766 trips),
its capacity by `World.capacity`'s rule, and every agreement. Limits: a cart is counted only on a road with a track; runs differ in
length and survivors, so counts between models are not rates; few runs a model.

## What was found

| Two-people worlds, 2,250 trips | Share of trips | Share of weight |
|---|---|---|
| on foot | 68% | 30% |
| pack basket | 19% | 20% |
| handcart | 12% | 46% |
| pack ox | 1% | 4% |

- One-people worlds (1,490 trips in Fallowmere and the Scattering) have no track and no cart: 82% on foot, 18% with a pack, 2 trips with an ox.
- Cart cargo by weight: grain 53%, firewood 16%, stone 5%, hay 5%, then straw, flour, withies, salt.
- Cart loads on a track: median 67 kg of about 125. To the market village 74 kg on average, from it 58.
- **Deals between villages are small.** 359 in the two-people worlds: the heavier side's median is 6 kg, 72% fit on one back (10 kg), 10% are over
  25 kg. Commonest: coin for grain, grain for salt, grain for work, cord for grain.
- A cart trip had a deal by its traveller within two days 27% of the time in Wealdmarch, against 14% on foot. Most cart trips move a household's own goods,
  gifts, or grain to the mill.
- 59% of Wealdmarch's closed offers lapsed (1,195 of 2,015); 53% of Millford's deals fell on the market day, one day in four.
- **Carts are lent, not hired.** The cart passed between households in 8 runs, 19 times. Two deals named terms: a loan against its return by a day, and a cart for
  two days' work. One more was promised for 3 cheese by speech (Wealdmarch 4, day 13). In Wealdmarch 10 (days 42 to 64) the Tillers lent
  two carts on through the Anglers, Fishers and another house, and lost track of whose was whose.
- **Model differences are large** (Wealdmarch, mean a run; cart trips on a track, deals between villages): Opus and Fable heads 46 and 54 (4 runs); Sonnet
  heads 15 and 22 (2); Sonnet over one people, Haiku the other 4 and 10 (2); all Haiku 1 and 3 (11).
- **Never used in 3,088 offers:** a repeating payment ("2 grain every 3 days"). Never possible: a carrier's contract (in
  spec/economy/agreements.md, absent from `agreements.py`).
- **Never in these worlds:** a trader household, a ford or a bridge on a road, an inn.

## Reading

**Corrected the same day, after Zach doubted it** ("whenever I checked they were always dropping things"). The first version said capacity is not the
main limit on trade. That was too strong: it read small deals as a lack of need, when the load limit itself keeps deals small. Both limits bind, and these
runs cannot say which binds more. Transport is still best built where moving something needs several parties to act together.

## What the load limit did, in the two Wealdmarch runs with Opus 5.6 heads (10 and 12)

Trips above are what people left with, after the limit had cut them down. The requests and replies show the cutting:

| Who was deciding | Tried to leave | Stopped as too heavy | Of those, stayed home |
|---|---|---|---|
| Opus 5.6 | 88 | 18 (20%) | 2 |
| Opus 5.5 | 97 | 35 (36%) | 7 |
| Haiku 5.5 | 582 | 228 (39%) | 98 |

- **Not all who stayed chose to.** 43 of the 107 had asked to travel in their answer to the too-heavy prompt and still did not go. 42 of them were refused a second time
  and not asked again: 21 were within 2 kg, and 20 loads had not dropped at all, 17 of them because goods given to one's own house "for my household" came out of its store
  (BD-4, BD-5).
- The middle excess was about 14 kg, more than a whole load on foot.
- Opus 5.6 plans ahead: of 89 day plans with a journey, 51 speak of weight and 43 give away or store something before going.
- 21 of 660 trips left over the limit, by goods gained after it was checked (the known fault BC-23).

**What people are told.** The day's page gives the total load ("weight 76 of the 10 you can travel with") and the rules give the limits. Two gaps:
- **What a unit weighs** is shown only in the too-heavy prompt. Ranulf guessed timber at 5 kg (it is 25); Walter remembered a harness as 45 (it is 12).
- **The cart is left out of the too-heavy prompt and the day's page.** Both give the limit on foot. All 33 too-heavy prompts to someone with a cart on a
  track were wrong, by 115 kg in most. 11 stayed home and 6 left with under 25 kg; the other 16 left with more. All 33 were
  over the true limit too, so a stop was right and the amount to set down was wrong.

So cart use above is understated by a fault in what people are told, by how much is not known.

## Oxen as carriers: what people are told (the same two runs)

Zach, 1 Jan: "whether they are even told correctly how things should work that they can lead animals ... This seems like knowledge that needs to (a) either
be better seeded as inherited knowledge and/or (b) be better signalled in the interface? Pack oxen and then also larger oxen cart should be things I think."

- **Told to everyone:** the go act says a pack ox carries 100 kg, and lists `"lead"?: a herd of yours here with an ox (a pack ox of your household's, with a
  harness)` among its options.
- **Never seen by any of the 235 people:** the plain line "a harness in hand leads a pack ox carrying far more than you" (`craft_lines.json`), and the
  trader's upbringing line on pack oxen (`founders.TR2`), because no household is a trader.
- **Upbringing teaches only the plough.** The ox keepers' line (`founders.py`, seen by 4 people a run) is about ploughing and winter hay.
- **Wrong or missing:** the option says the ox must be one's household's, but any ox there may be led (D4-114); nothing says beforehand that it eats a unit
  of hay (10 kg) a night where there is no grass; the too-heavy prompt said 10 in all 3 cases where the day's plan had been to lead an ox (100).
- **The harness is a barrier:** 12 kg, over the limit on foot, so fetching an ox from another village needs a pack or a cart first. Several households in run
  12 spent days on this.
- **Use:** 3 trips with an ox in the two runs (18 in all 19 Wealdmarch runs).

## Related

Trade between villages (W-89); transport and traders, built out (L-53); building on landmarks (L-5); carrying in the live runs
(02zzv_carrying_in_runs.md); the dependence ladder (proposals/dependence_ladder.md, L-50); proposals/transport_and_lodging.md.
