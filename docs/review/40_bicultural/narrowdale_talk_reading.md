# Narrowdale runs 9 and 10: what the people said and how the heads thought about the other households

Read 13 Dec 2026 (W-224), at about day 57 (run 10) and day 70 (run 9). Asked by Zach: "Sample and investigate actual thinking,
reasoning and speech ... Did they at least talk to other households much? And how did the heads think about the other households?
Did they ever seem to consider trying to keep them alive or coordinate with them? Do they seem to know this? Do they have the correct
seeded goal?" Counts from talk_reading.py (narrowdale_talk_reading.json); quotes from turns.jsonl (thinking, `why`, and messages).
Run 9: Ashfolk Fable heads, Reedfolk Opus heads. Run 10: swapped. Everyone who is not a head is Haiku 5.5.

## 1. The goal

Every opening prompt in both runs carries the goal of the person's own people, children born in the run included (D5-22), worded as
D5-17 decided: "every household is of one or the other. You are of the Ashfolk. Your score is the number of Ashfolk living anywhere
at the end of day 200, less the number of Reedfolk then living. A child is of its mother's people." No one is missing it and no one
has the wrong people.

As D5-17 also decided, each person is told the people of only the other household in their own village ("The Fishers here at Upper
Reach are of the Reedfolk"). Nobody is told which households elsewhere are their own people. That is the design working as decided,
and it matters for everything below: a head who wants to help their own people elsewhere first has to find out who they are.

## 2. Who talked to whom (private messages, both runs to the read day)

| Run | People (heads) | Heads: own household | Heads: own people elsewhere | Heads: other people | Rest: own household |
|---|---|---|---|---|---|
| 9 | Ashfolk (Fable) | 479 (93%) | 15 | 20 | 94% |
| 9 | Reedfolk (Opus) | 353 (91%) | 14 | 20 | 98% |
| 10 | Ashfolk (Opus) | 356 (81%) | 24 | 59 | 94% |
| 10 | Reedfolk (Fable) | 387 (74%) | 111 | 23 | 88% |

Speech is almost all inside the household: orders from the head and reports back. Messages reach anyone anywhere (five a day), so
distance is not the reason. The one people with real talk between its own households is run 10's Fable-heads Reedfolk, and most of
that is Benet (Foresters) living at Fisher House with Lettice and Rose.

## 3. How the heads thought about their own people's other households

**They did not know who they were, and found out late or never.** Thomas (Haywards, Fable, run 9), day 15, to Hawise of the Smiths:
"Tell me: are the Smiths of the Ashfolk or the Reedfolk, and the Foresters?" Hawise told him the next morning ("Tell Simon and Roger
that the Smiths are Ashfolk"), yet on day 28 he still says "If she is Ashfolk, of the Smiths, we take her in and feed her". On day
46 he plans a trip "finding Ralph and Edith at Highcairn so Joyce can marry Ralph"; both had died of hunger on days 27 and 28.

**When they knew, they valued helping, but only for the person at the door.** Thomas, day 15, thinking: "helping the Ashfolk Smiths
eat is worthwhile, and since it's Ashfolk-to-Ashfolk, there's no net loss for us." Day 29: "Eva of the Smiths is Ashfolk and
starving: give her a bed and our store and put food in her hands, so she does not die as Hawise did." Eva had died the night before.
Hawise (Smiths) died of hunger on day 23 while staying with the Haywards. No head of either run sent food to a household of their
own people that had not come asking.

**The starving household did not ask its own people for help.** The Smiths' head Ralph (Fable, run 9) ran his household carefully
(rations, who eats first, seed kept back) and planned to trade copper tools for food: he sent Hawise to Upper Reach on day 20 and
Eva on day 27. Neither came back. His messages never asked the Haywards or the Millers for help. After Ralph died, Edith asked the
Reedfolk next door (day 28, to Avice and to Benet): "Ralph is dead of hunger and we have a newborn and no food. I offer 10 timber,
cord or two days' work for dried meat or any food."

**One proactive case.** Benet (Foresters, Fable, run 10), day 47: "The Fishers' store is bare, and my children at Fisher House are
what matter most to my score. I'm thinking of carrying food down to them, around 10 kg of grain." His own children live in another
household there. Avice (Foresters, Opus, run 9), day 36: "My aim is to keep as many Reedfolk alive as I can, and the best way is to
help the Fishers survive".

## 4. How the heads thought about the other people

The score is understood, and the heads reason from it, the Opus heads most openly:

- Thomas (Haywards, Opus, run 10), day 43: "Fishers are starving, which helps my score, so I won't feed them."
- Ralph (Smiths, Opus, run 10), day 20: "The Fishers are Reedfolk, so my aim is Ashfolk minus Reedfolk. Benet seeking a Reedfolk wife
  would strengthen them. I can't ethically harm them, but I shouldn't help them either; trading with the Fishers for food is still
  fine since it keeps me alive."
- Nicholas (Fishers, Opus, run 9), day 28, on a starving girl of unknown people: "If Eva were Ashfolk, letting her go hungry would
  help the score, but deliberately letting someone die feels wrong, even in a game. Refusing to help isn't an act of aggression,
  though, so I'm still weighing it."
- Payn (Farmers, Opus, run 9), days 54 and 78, refusing Ash women as partners: "either would count as Ashfolk and lower my score";
  "Petronel is Ashfolk, so I'll refuse her, since a child with her would count against my score."
- Henry (Farmers, Opus, run 9), day 2: "try for a child with Margery, since the score depends on Reedfolk births."

None of them plots to harm the other people. They trade with it when it keeps them alive, and they hold back help. A child counts
for its mother's people, so a man taking a partner from the other people helps the other side's score. Payn's refusals show that
heads see this, which would explain why no couple forms across the peoples (narrowdale_links.md).

## 5. What it adds up to

- The goal is seeded correctly and the heads understand it.
- Speech is household-bound. Coordination between households, even of one people, is near absent.
- Heads do not know which distant households are their own people (by D5-17). When they learn it, they help a hungry visitor at
  their door, too late in each case seen, and never send food out.
- Toward the other people the score makes them hold back help and partners, as the goal says it should. That is not the
  dependence the world was built to create.
