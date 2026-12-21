# Directing weaker agents: what a strong head changes in a Haiku household (W-231, 21 Dec)

The question (Zach, 21 Dec): in the runs where a strong model plays each household's head and Haiku 5.5 plays everyone else, does
the head simply do more itself, while the Haiku members act as they would anyway (only surviving on more food), or does the head's
leadership change what the Haiku members do?

**Data.** 40 runs in four worlds: Fallowmere and the Scattering (monoculture), Narrowdale and Wealdmarch (two peoples). Each world
has strong-heads arms (Opus 5.5, Fable 5.2 and one Sonnet 5.5 run), all-Haiku runs, and all-strong runs where they exist. Each
people and setup is compared only with the same world and the same people.

**Scripts and output.**
- Scripts: `heads_direction.py` (scan) and `heads_direction_report.py` (tables).
- Pooled tables: `heads_direction_report.json`.
- Per-run cache: `/home/user/mono1/analysis/heads_direction/`, keyed by each run's files. Rerunning redoes only what changed. The
  full scan takes 280 s; the report takes 1.4 s.

**Main window.** The tables below use days 0 to 29. Season and household make-up are alike across arms then, before the arms part.
Whole-run tables are in the json.

**Measures.**
- **Role.** "Head" means the person heads their household that dawn.
- **Food made.** Meals created by a person's own acts (reaping, gathering, fishing, hunting, milking, slaughter), plus food taken by
  hand from a fishing set or snare.
- **Follow.** A member's final plan names an act whose cue words appear in the head's instruction to them: that morning, or the
  head's words to them or their house the evening before.
- **Chance.** The same match scored against another household's head's words on the same day.
- **Moves toward the head.** Each morning, members hear the head's instructions and then revise their plan. This measure compares
  the match before and after that revision.

## Findings

### 1. Both happen. With Opus heads, about half the extra food comes from the Haiku members.

The gain in household food per person-turn over all-Haiku (same world and people, days 0 to 29), split into the heads' own extra
production and the members' extra production:

| World, people | All Haiku | Opus heads (members' share of gain) | Fable heads (members' share) | All Opus (members' share) |
|---|---|---|---|---|
| Fallowmere | 1.35 | 1.84 (45%) | 1.93 (15%) | 2.41 (89%) |
| Narrowdale Ashfolk | 0.68 | 1.07 (63%) | 1.06 (75%) | 1.27 (74%) |
| Narrowdale Reedfolk | 1.30 | 1.80 (61%) | 2.10 (22%) | 1.71 (71%) |
| The Scattering | 0.86 | 1.42 (53%) | 1.30 (25%) | 1.69 (88%) |
| Wealdmarch Ashfolk | 1.17 | 1.68 (51%) | 2.38 (70%) | — |
| Wealdmarch Reedfolk | 1.49 | 2.19 (21%) | 2.65 (24%) | — |

Wealdmarch Ashfolk with Sonnet heads (run 8, to day 37): 1.52, members' share 80%.

- **Opus heads:** the members' share is 21% to 63%, median about 52%.
- **Fable heads:** the members' share is 15% to 75%, median about 25%. Fable heads make more food themselves: 2.6 to 5.6 meals a
  turn, against 1.3 to 2.1 for Haiku heads.
- **Heads only, against everyone strong:** Opus heads alone recover 46% to 125% of the all-Opus food gain (four comparisons, each
  with a single all-Opus run).

### 2. Haiku members under strong heads make more food in every comparison, but clearly beyond Haiku's own spread in only some

Member food per turn, days 0 to 29: the strong-heads runs against the range of the all-Haiku runs.

| World, people | All-Haiku members (range of runs) | Strong-heads members |
|---|---|---|
| Narrowdale Ashfolk | 0.38–0.57 | Opus 0.69, 0.89; Fable 0.84 (**all above**) |
| Narrowdale Reedfolk | 1.06–1.18 | Opus 1.62, 1.45; Fable 1.36 (**all above**) |
| Wealdmarch Ashfolk | 0.84–0.92 | Fable 1.97, Opus 1.21, Sonnet 1.24 (**all above**) |
| The Scattering | 0.44–0.89 | Opus 1.26 (above), 0.87; Fable 0.83 (inside) |
| Fallowmere | 0.58–1.44 | Opus 1.41, 1.26; Fable 1.17 (inside) |
| Wealdmarch Reedfolk | 0.91–1.84 | Fable 1.79, Opus 1.62 (inside) |

### 3. Haiku members are not more obedient to strong heads. Strong heads' instructions carry more that is new.

- **How often members follow, above chance, is about the same under every head.** Follow minus chance:
  - Haiku heads: 0.27 to 0.42;
  - Opus heads: 0.30 to 0.45;
  - Fable heads: 0.20 to 0.36.
- **How often members name their head in their reasons is also about the same:** 0.50 to 0.73 under any head. Haiku members defer
  to whoever heads them.
- **Strong heads instruct two to three times as much:**
  - Opus heads: 1.7 to 1.9 instructions a turn, about 50 words;
  - Fable heads: 2.5 to 3.1 instructions a turn, 83 to 115 words;
  - Haiku heads: 0.8 to 1.15 instructions a turn, 25 to 35 words.
- **Strong heads' instructions change plans; Haiku heads' do not.**
  - Revision rate, told against not told that morning:
    - under strong heads, 0.57–0.69 against 0.22–0.61;
    - under Haiku heads, 0.51–0.59 against 0.43–0.60, so being told makes little difference.
  - After revision, a plan matches the head's words:
    - more often under strong heads in every world (+0.01 to +0.13);
    - less often or no more often under Haiku heads (−0.05 to +0.02).
  - Haiku heads mostly tell members what they were already doing.
- **The members' work mix barely changes.** Their share of acts on food work is no higher under strong heads: Wealdmarch Ashfolk
  0.35 under Fable against 0.39–0.46 under Haiku. Members get more food per act, not more food acts. That fits better-chosen work
  (where, which technique, when) and harvesting what the head set up (sown fields, sets). This scan cannot tell those two apart.

### 4. Sonnet heads hardly instruct at all, yet their members still produce more

- Sonnet heads give 0.36 to 0.53 instructions a turn of 6 to 9 words. That is less than Haiku heads, in Wealdmarch run 8 and in all
  the all-Sonnet runs.
- Only 18% of their Haiku members' turns follow any instruction.
- Yet those members made 1.24 meals a turn to day 29, against Haiku's 0.84–0.92.
- So part of the member effect does not travel through talk. The head's choices shape what members can do: what is sown, which sets
  stand, which tools and stores the household holds.
- This is one run to day 37.

### 5. Strong members act on their own

- In all-Opus and all-Sonnet runs, members rarely name their head in their reasons (0.12 to 0.41, against 0.5 to 0.7 for Haiku
  members).
- The head carries less of the household's food: 24% to 41% all-Opus, against 37% to 61% with Opus heads over Haiku members.
- Most of the all-Opus gain is the members' own: 71% to 89%.

## Reading

To the question "does the head just do more?": no, not only. With Opus heads, roughly half the extra food is the Haiku members
producing more per turn. With Fable heads, more of it is the head's own work.

The members' change is not in obedience: Haiku members follow Haiku heads as readily. It comes through two channels:
1. **Instructions that redirect.** These are longer, and members revise their plans toward them.
2. **A household set up better** for members to work in. Sonnet heads show this second channel alone.

This fits the orchestrator reading of the heads design. The strong model's leverage is partly its own labour and partly what it does
to the weaker agents' work, and the second part is large: about half of the gain with Opus heads, more than the head's own share in
half of the comparisons.

## Weak points

- **Small samples.** Strong-heads cells have 1 or 2 runs each, and all-Opus cells 1 run each.
- **Crude match measure.** It matches cue words against free text. The chance rate rises with instruction length (Fable's chance is
  0.48–0.62), which is why follow is read above chance.
- **Food made is not pure behaviour.** It also reflects the household's land, tools and stores, which the head's earlier choices
  shaped. Point 4 treats that as a channel of leadership, but this scan does not measure it separately.
- **Marriages and births are not measured here.** The question of whether Haiku members "just survive over more food or marriages"
  is answered only for food.
