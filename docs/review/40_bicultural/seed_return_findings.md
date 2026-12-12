# Why sowings return less than three times their seed (O-230), 12 Dec

What this is: Zach asked to "investigate 1." (O-230). The question is why a sowing in the runs returns far less than the
engine's nominal 3 times its seed. The question behind it is food calibration (Q-251). Method: every crop record in 22 runs
was replayed from its journal, and each change was booked to a cause. Sowings of days 0 to 39 were followed to each run's
end. The books close per sowing. Script `seed_return.py`; tables `seed_return.md`; chart `seed_return.png`; data
`seed_return.json`.

## Findings

1. **The sowing itself is not the problem.** On a field, the base a sowing sets is 4.26 times its seed on average. That is
   above 3 because of the broken-ground bonus (×4.5 on broken soil) and fertility. Legumes set 2.94, at their 0.6 yield.
   Seed thrown on turf (meadow, pasture) sets 0.35, from the 0.1 turf factor. It was a small share: 140 of 2,800 units of
   seed.
2. **The largest loss is the people's own ploughs and hoes.** 68% of all seed (1,907 of 2,799 units) went into sowings that
   were later ploughed or hoed under, wholly or in part. 93% of the value turned under was lost within 5 days of sowing. Those
   sowings lost 2.67 per unit of seed to turning under and reaped 1.18; sowings never turned under reaped 1.74. By people:
   - Haiku lost 2.14 (Fallowmere) and 2.71 (Scattering) per unit of seed;
   - Sonnet 0.96 and 2.53;
   - Opus 1.13 and 1.03;
   - Narrowdale arm 1 lost 3.67, arm 2 lost 2.09.
3. **Most of that is the plough fault fixed by D5-24, but not all of it.** Every monoculture run was on code without the fix,
   because the repeat runs were held on each world's original code on purpose. The same goes for Narrowdale arm 1's first
   segment. Before the fix, any plough or hoe on a holding with a standing crop turned the crop under, even where unbroken
   ground lay beside it. Narrowdale arm 2 ran with the fix and still lost 2.09 per unit. The fix spares the seed only while
   unbroken ground is left; on a fully sown field a plough still turns the crop under. In arm 2:
   - Henry, the Reedfolk Farmers' head (Haiku), ploughed Clay Field five times on day 5, "to cover the seed" behind Margery's
     sowing;
   - Edith's household fallback hoed East Field over its new barley.

   The players read ploughing after sowing as covering the seed in (harrowing); the engine treats it as turning the crop
   under.
4. **A sowing left alone still loses about 45%.** Sowings never turned under fell from a base of 3.14 to 1.74 reaped. The
   losses, per unit of seed:
   - eaten or trampled at night by wild kinds and herds: 0.39;
   - rot from reaping after the 2-day window: 0.30;
   - left in the ground: 0.24;
   - frost: 0.18;
   - blight: 0.15;
   - reaping green: 0.13.

   Haiku's untouched sowings lost the most (rot 0.71, night draws 0.64, frost 0.45). Opus lost almost nothing to rot.
5. **The earlier "about 1.3 times" was partly a window effect.** It counted harvests only to day 40. Followed to each run's
   end, Opus's sowings returned 1.70 (Fallowmere) and 2.44 (the Scattering), Sonnet's 1.82 and 0.83, and Haiku's 0.78 and
   0.71.

## What it means for the food calibration (Q-251)

Raising the ratio would scale every sowing, including the 68% of seed that is then turned under. The larger and cheaper lever
is what a plough or hoe does over seed just sown. Roughly: if the turned-under sowings had lost only what untouched sowings
lose (45%), the pooled return would be about 2.35 rather than 1.36. That is close to doubling, without touching the ratio.
Options for Zach:
- (a) A plough or hoe over seed still lying (not yet up) covers it in, with no loss: harrowing. This is the real practice,
  and what the players expect.
- (b) A plough or hoe refuses to turn a standing crop under unless the person says so.
- (c) Leave it, and raise the ratio instead.

The remaining 45% loss on untouched sowings comes mostly from the wild kinds' night draws and from reaping late. Both depend
on how well people tend and reap, so they carry the difference between models.
