# Bug sweep of the latest Wealdmarch runs (W4-4)

Cheaper models (Sonnet 5.5) read the journals of Wealdmarch 10 to 14 (64 people, 100 days, engine v0.2.2) for bugs, weird
behaviour, a confusing interface and physical nonsense (Zach, 27 Dec). What they find is checked against the code before it goes
into the register, `docs/cybertron2/bugs.md`.

- `digest.py`: turns a published run into the readers' files (refusals grouped by reason, replies that sound puzzled, every
  person-day's results and reply).
- `BRIEF.md`: what every reader is told.
- Five readers, one angle each: refusals across the runs; confusion in the Opus-headed runs (10, 12); confusion in the
  Sonnet-headed runs (11, 13); how Haiku players use the interface (14 and the members elsewhere); physical consistency checked by
  program. Their findings are added here when they finish.
