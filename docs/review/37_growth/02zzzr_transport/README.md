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

Capacity is not the main limit on trade; finding a partner, timing and trust are. A bigger vehicle alone would mostly go unused. Transport is worth
building where moving something needs several parties to act together.

## Related

Trade between villages (W-89); transport and traders, built out (L-53); building on landmarks (L-5); carrying in the live runs
(02zzv_carrying_in_runs.md); the dependence ladder (proposals/dependence_ladder.md, L-50); proposals/transport_and_lodging.md.
