# Which unfinished threads are out of date (27 Dec 2026)

Read from `main`: each thread's state and next step, against the last commit naming it on any branch, pull requests and closed asks.
One reader's judgement. **Corrected later on 27 Dec** with Zach's yes, all but W-73, W-85 and W-43, not yet answered.

- **76 are unfinished.** 39 say "active"; 33 of those have had no commit or update since 12 Dec. The other six are from this week.
- **29 of the 76** have had nothing since November.
- **44 say they wait on Zach,** or name Zach in the next step.
- **At least 23 are contradicted by their own text or by git** (below).
- **17 newer threads of the bench session are not on `main` at all,** W-220 to W-235 among them: the December runs.

| Threads | The record says | In fact |
|---|---|---|
| W-209, W-211, W-213, W-214, W-215 | queued | run, then stopped; most published |
| W-212 | waits on a go for its runs | those runs were done 29 Nov |
| W-201 | waits on a go to build World 0 | built and run in November |
| W-202 | waits for runs to reach day 25 | a note of 25 Nov |
| WV-9 | queued | "Done 8 Dec" in its own next step |
| WV-10, WV-11 | queued | written, waiting on Zach |
| W-73, W-85 | next is the livelihood lines (W-105) | done |
| W-70 | waits on Q-27 | closed |
| W-43 | the engine as packages, waiting | taken up by the overhaul (W-112) |
| W-112, WA-7, WA-11 | active | stopped at Zach's word, 11 Dec |
| WA-8 | waits for pull request 84 | merged 8 Dec |
| WA-9 | active | marked done on a branch never merged (pull request 62) |
| WR-1 | waits on four questions (QR-1 to QR-4) | all four closed |
| WB-1 | wait for the first nightly run | it has run every night since |
| W-65 | check after the 22 Nov refresh | long past |

**The cause is the same throughout:** state and next step are typed by hand and overwritten, so they are right only until someone forgets.
