#!/usr/bin/env bash
# The repeat runs (Zach, 24 Dec: "do 1 and then 2 with also 3 in parallel from the start so it's cheapest. Run so we have 5 copies of
# each of the haiku runs in all 3 (both mono and wealdmarth). Some need to be extended while others started.") W-234.
#   lane 0: Wealdmarch run 14, then the Scattering repeats, Opus 5.6 and Opus 5.5 seeds 2312 and 2313 (1), then Sonnet 5.6 (2),
#           then Wealdmarch runs 9 and 15 (postponed behind them); one after the other
#   lanes 1-5: the Haiku 5.5 repeats, in parallel from the start (3): Wealdmarch 6c, 6d, 6e (identical copies of run 6, as 6b) and
#           the Scattering and Fallowmere seed runs still alive at their last published day, extended to day 99 as the seed-2311 runs were
# Engines matched by code hash: Scattering 00c8cb9b+backport (5da60413), Fallowmere 008566eb+backport (3bf13b45), Wealdmarch v022 (f771f49c).
M=/home/user/mono1; R=/home/user/Cybertron2; cd $M
log(){ echo "$(date -u +%FT%TZ) repeats $*" >> $M/log.txt; }
restore(){   # $1 run, $2 worktree: fetch the published journal and replay it with no model calls (RESTORE.md 3-5)
  local A=$1 W=$2
  [ -f $M/$A.replayed ] && return 0
  [ -d $M/$A ] || (cd $R && HF_HUB_DISABLE_XET=1 python3 -m cybertron2.engine fetch $A --out $M/$A >> $M/$A.replay.log 2>&1) || return 1
  local last=$(cd $R && python3 -c "import sqlite3;print(sqlite3.connect('$M/$A/run.db').execute(\"SELECT step FROM steps WHERE status='committed' ORDER BY rowid DESC LIMIT 1\").fetchone()[0])")
  (cd $M/code/$W && python3 -m cybertron2.engine resume $M/$A --workers 6 --until $last >> $M/$A.replay.log 2>&1) || return 1
  wc -l < $M/$A/days.jsonl > $M/$A.published; touch $M/$A.replayed; log "$A restored to $last"
}
one(){   # $1 run, $2 worktree, $3 last day, $4 spec (absolute; empty for a bicultural one), $5 seed: run it to its last day or its end
  local A=$1
  [ -f $M/$A.done ] && return 0
  while :; do
    bash $M/bin/seed_stop90.sh $A $2 $3 "$4" "$5"
    d=$(wc -l < $M/$A/days.jsonl 2>/dev/null || echo 0)
    [ "$d" -ge $3 ] && { touch $M/$A.done; log "$A finished at day $d"; return 0; }
    grep -hE '^day [0-9]+:' $M/$A.replay.log $M/$A.log 2>/dev/null | tail -1 | grep -q ' alive 0,' && { touch $M/$A.done; log "$A died out at day $d"; return 0; }
    log "$A: stopped at day $d (weekly window or error), checking again in 30 minutes"; sleep 1800
  done
}
ext(){ restore $1 $2 || { log "$1 restore failed"; return 1; }; one $1 $2 99 "" ""; }
S5=$R/cybertron2/specs/mono; B=$R/cybertron2/specs/bicultural
lane0(){
  while pgrep -f "ladder_stop90.sh wealdmarch_8_" > /dev/null; do sleep 60; done
  [ -d $M/wealdmarch_8_ash-heads-sonnet55_reed-haiku55 ] && [ "$(wc -l < $M/wealdmarch_8_ash-heads-sonnet55_reed-haiku55/days.jsonl)" -ge 100 ] && touch $M/wealdmarch_8_ash-heads-sonnet55_reed-haiku55.done
  one wealdmarch_14_ash-haiku55_reed-heads-sonnet55 v022 100 $B/wealdmarch_14_ash-haiku55_reed-heads-sonnet55.yaml ""
  for m in opus56 opus55 sonnet56; do for s in 2312 2313; do one m5_${m}_s$s 00c8cb9b 99 $S5/mono_m5_$m.yaml $s; done; done
  one wealdmarch_9_ash-heads-opus55_reed-heads-sonnet55 v022 100 $B/wealdmarch_9_ash-heads-opus55_reed-heads-sonnet55.yaml ""
  one wealdmarch_15_ash-heads-sonnet55_reed-heads-opus55 v022 100 $B/wealdmarch_15_ash-heads-sonnet55_reed-heads-opus55.yaml ""
  log "lane 0 done"
}
lane0 &
for x in c d e; do ( one wealdmarch_6${x}_ash-haiku55_reed-haiku55 v022 100 $B/wealdmarch_6${x}_ash-haiku55_reed-haiku55.yaml ""; log "lane 6$x done" ) & sleep 20; done
( ext m5_haiku55_s2313 00c8cb9b; ext m5_haiku55_s2314 00c8cb9b; ext m1b_haiku55_s2312 008566eb; log "lane 4 done" ) &
( ext m5_haiku55_s2315 00c8cb9b; ext m5_haiku55_s2316 00c8cb9b; ext m1b_haiku55_s2313 008566eb; ext m1b_haiku55_s2314 008566eb; log "lane 5 done" ) &
wait; log "all done"
