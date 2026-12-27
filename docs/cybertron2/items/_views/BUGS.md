# The engine bug register

Faults found in the engine and its interface, written down and **not fixed yet**: they are fixed after the engine's overhaul
(W-112), on the restructured code (Zach, 27 Dec: "a running collection of bugs, where I document them but not fix them yet,
because I can fix them later after restructuring the engine"). Thread: W4-4.

**This page is made from the entries** (`python3 tools/records.py render`); do not edit it. A bug is an entry of the records, one file each: `open BC-3`
shows one in full, with its evidence, the code and what a fix might be. Add one with `bug new`, a sighting with `bug seen`: how is in
`proposals/bug_register.md` §5. **Whether a version has a bug is worked out** from where it was seen, where its code was read, and which changes
fix it. *Confirmed*: read in the code and seen in a run. *Suspected*: one of the two.

Kinds: **engine** (the rules do the wrong thing), **interface** (the rules are right but what a person is told leads them wrong),
**report** (a line misstates what happened).

Days are given as the people see them (day 1 is the engine's day 0).

## What the fixes follow

Two of Zach's rules for the interface (27 Dec), which every fix here is written to and which a reader of a run checks against:

- **A failure says why (D4-126).** When an act fails, or does not do what the person meant, they are told why in the world's
  terms, so they can work out what to do differently: "the rain took more wood than you carried, and the fire would not catch";
  "you lay down at home, but every bed was taken". It explains and does not prescribe, and it is for the interface and the rules'
  mechanics, not for knowledge people are meant to find out. A silent failure, or a refusal whose reason is wrong or unhelpful,
  is an interface fault under this rule.
- **A refusal that breaks the plan wakes the person (D4-127).** When a refused act leaves the rest of the day's plan pointless,
  the person is asked again before the day goes on, as a refused departure under too heavy a load already is (D4-32). Which
  refusals do so is open: which refusals wake a person to change their plan (Q4-3).

## Entries

<!-- records:bugs -->

## Design questions the sweep raised (not faults)

- Everyone takes the same shared job: many mend one house or bury one body (953 of the repair refusals, 337 of 409 burial
  refusals), all refused correctly; who claims a shared task is a design call (`refusals.md` §3).

- From the draft wiki, each perhaps intended: wounds never heal; mills take only `grain`, so rye cannot be ground or baked; a
  household left with no grown member gets no head when a youth later grows up.

## Not bugs (kept so they are not found again)

- **"Your offer O2253 is already open" after "You offered O2253"** (Wealdmarch 10, day 8, Ranulf): his plan and his talk reply both
  carried the same three offers; the engine kept one of each, and they lapsed at night when he left (`close_offer ... lapsed`), as
  "open while you stay here" says. Noise in the report only.

## Earlier lists (found before this register; not yet moved here)

- Engine bugs found by the package inventory (Q-49).
- The 33 suspected engine faults found while writing the craft lines; first: manuring never uses its dung, the rough and capable
  lines promise failure odds that gathering and field work never roll, hunting weapons and dip nets never wear (Q-229).
- The fishing bugs the live runs exposed (Q-79), the lamprey's run size (Q-106), wording bugs in household names and meal lines
  (L-178).

BC-1 to BC-24 were this page's entries 1 to 24, in order. BC-6 to BC-23 come from the sweep of Wealdmarch 10 to 14
(`docs/review/38_space_engine/81_bug_sweep/`). BC-25 to BC-33 were its smaller ones; BC-34 to BC-40 were fixed before World 2.
Milk recorded for a herd with only a bull was left out: a stored figure under one, with no effect found in any run.

Current as of 27 Dec 2026.
