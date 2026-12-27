---
id: QE-5
kind: ask
title: "Private answers in the morning's talk mostly never reach the person who asked: whether to fix it now or with the engine's rework"
owner: site
state: closed
by: agent
created: "2026-12-27"
seq: 243
parent: ["W-112"]
bears_on: ["W-28"]
answer: Written into the bug register as entry 24 and left until after the engine's rework, by the standing rule (D4-125)
table: asks
---
**(Closed 27 Dec: asked in error: the rule already covered it.)** **Private answers in the morning's talk mostly never reach the person who asked: whether to fix it now or with the engine's rework**: In m5_opus56, 767 of 1,306 private answers (59%) were left out of the asker's next morning message, because prompt.py:401 drops private words except when a three-day stretch opens. Fixing it changes play, so new runs would not compare cleanly with the published ones. Evidence: docs/review/44_wiki_check/spec_v_code.md
