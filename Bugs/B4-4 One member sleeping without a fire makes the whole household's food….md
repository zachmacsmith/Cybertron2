---
id: B4-4
kind: bug
state: open
updated: "2027-01-01"
---

# One member sleeping without a fire makes the whole household's food… (B4-4)

*open · 37.4*

## Text
When a household's food is short, the engine splits it evenly. It works out what the store is worth once, with the fire of whichever member comes first by name. If that one sleeps outdoors or in a house with no fire, grain counts at under a third and beans at nothing, so a full store looks short. In Wealdmarch 13 on the night of day 36, Bennet slept outdoors; six others at Carpenter House, by a lit hearth, missed a meal and were told there was not enough for everyone, with 12.5 grain and 22 beans in the store before the meal and no rule holding them. Found by the rule 'hungry beside food'. The fix is to value the store by the fire of those who eat at it. Still in main (night.py:649).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[Leads what the checks find, sorted into the bug register by an…|Leads: what the checks find, sorted into the bug register by an…]]
- [[Mechanic trials small worlds that force one mechanic, and place a…|Mechanic trials: small worlds that force one mechanic, and place a…]]
- [[83. Twenty rules written blind from the wiki what they found, and…|83. Twenty rules written blind from the wiki: what they found, and…]]
