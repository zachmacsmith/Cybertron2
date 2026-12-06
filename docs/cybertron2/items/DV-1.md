---
id: DV-1
kind: decision
owner: c2viz
state: live
by: zach
created: "2026-12-06"
seq: 495
parent: ["WV-1"]
area: process/how_we_work
date: 6 Dec
source: "conversation (6 Dec: \"Why can IDs clash at all? Can we not make it so that all IDs are prefixed in some way by something identifying which agent does it from here on? Make that a rule that everyone knows. (6 Dec)\")"
---
**Every new record id (thread, ask, offer, deferral, conflict and decision) carries the code of the session that made it, between its kind and its number (W2-n by 37.2, Q4-n by 37.4, WV-n by the c2viz session; codes kept in tools/records.py, given to a new session before it records anything); each session numbers only its own series, so two sessions can never take the same id on any branch; ids made before 6 Dec keep their bare form**
