---
id: WA-15
kind: thread
state: done
updated: "2026-12-09"
---

# Overnight milestone 3 (WA-15)

*done, by agent (provisional) · arch · touched 9 Dec (today)*

> **Next:** read every herd write; name the operations

## What it is
Overnight milestone 3: the herds owner (one owner with named operations that mean something in the world; writes from outside banned; reads counted), then the report

## Done so far, and what is left
done 9 Dec: Done: the herds' owner, engine/owners/herds.py, a leaf (imports only tags); 31 named operations (load: seed, tags_at_start; coming to be: apart, break_off, p_new_herd, p_split_herd, tag_new; beasts: lose(n), calve, part, merge, gone, recount; body: hunger, gestate, lactate, sicken, ate; work: watch, tend, milk, driven; place: move, settle, along, strayed, onto_road, off_road, in_with; pack beasts: pack, led, unled, on_road_again); acts reach it by here.do. Counts: herd writes outside the owner 42 -> 0 (banned); reads 85 -> 109 (herds.py's own reads now count: [[QA-63 Whether the herd reads outside the owner may rise when the owner…|QA-63]]); wild into the engine 137 -> 138 statements, 27 -> 28 modules ([[QA-62 Whether the wild's imports into the engine may rise by one module|QA-62]]); largest cycle 44 -> 44 ([[QA-61 Where a record's owner lives and how acts reach it|QA-61]]); imports inside functions 424. Duplicated jobs made one, behaviour changes: lose(n) (a dead cow's milk goes with her; slaughter's cap one cow too low fixed), merge for rounded-up strays (their milk comes back). Tests through the operations. Commits 1dcebd116, a71b7363a, 38874e881, 2e4ad4502, 9d524717e. Report: docs/review/41_architecture/overnight_9dec.md.

**Next:** milestone 4, body and goods.


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- waits on: [[WA-14 Overnight milestone 2|Overnight milestone 2 (WA-14)]]
- under it: [[QA-61 Where a record's owner lives and how acts reach it|Where a record's owner lives and how acts reach it (QA-61)]] (closed)
- under it: [[QA-62 Whether the wild's imports into the engine may rise by one module|Whether the wild's imports into the engine may rise by one module (QA-62)]] (closed)
- under it: [[QA-63 Whether the herd reads outside the owner may rise when the owner…|Whether the herd reads outside the owner may rise when the owner… (QA-63)]] (closed)


## Mentioned by
- [[QA-61 Where a record's owner lives and how acts reach it|Where a record's owner lives and how acts reach it (QA-61)]]
- [[QA-62 Whether the wild's imports into the engine may rise by one module|Whether the wild's imports into the engine may rise by one module (QA-62)]]
- [[QA-63 Whether the herd reads outside the owner may rise when the owner…|Whether the herd reads outside the owner may rise when the owner… (QA-63)]]
- [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- [[WA-16 Overnight milestone 4|Overnight milestone 4 (WA-16)]]
