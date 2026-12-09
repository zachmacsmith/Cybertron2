---
id: QA-65
kind: ask
state: closed
updated: "2026-12-09"
---

# Whether a house's fire burns from its store and the woodpile at its… (QA-65)

*closed, by default (provisional) · arch*

## The question
Found while making fuel burning one operation ([[LR-1 Jobs written several times whose copies disagree, each to be made one…|LR-1]]; forests.burn through goods.use_up). night.py: a house or camp fire tries the store, then each woodpile, and burns from the first that alone holds the heat. process.py: a smokehouse's fire pools its store and woodpiles. prompt.py tells a person the pooled figure ('its store and its woodpile'). Pooling the house fire is a change to the world (more nights lit), so it is not made in a move.

**Zach's answer:** default taken: kept as it is (one store alone), since pooling changes the world and the overnight run changes behaviour only where a duplicated job is made one; the change is one line (night.py: FO.burn over [stock] + piles at once) when Zach wants it


## Linked
- parent: [[WA-16 Overnight milestone 4|Overnight milestone 4 (WA-16)]]
