#!/usr/bin/env bash
# Repeats to estimate each world's spread (Zach, 25 Dec: "queue 1 2 4 for now"; O-260, O-261 step 4). W-234.
#   lane 1: Fallowmere Sonnet 5.5 seeds 2312 and 2313 (alive at their last published day, 59) restored from the dataset and carried on
#           to day 99 on Fallowmere's engine (008566eb+backport), as the Haiku seed runs were (repeats.sh lanes 4-5)
#   lane 2: Fallowmere Sonnet 5.6 seeds 2312 and 2313, new, to day 99 on the same engine as its original (spec mono_m1_sonnet56.yaml,
#           the same as the original's run.json spec)
#   lanes 3-6: Wealdmarch all Haiku 5.5 on four new quiet run seeds (4996, 5818, 8435, 9160), to day 100 on v022, in parallel
#           as wealdmarch_6c-6e were (the five so far share seed 3984)
# Functions copied from repeats.sh (that file is running and is not edited).
M=/home/user/mono1; R=/home/user/Cybertron2; cd $M
log(){ echo "$(date -u +%FT%TZ) spread3 $*" >> $M/log.txt; }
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
( ext m1b_sonnet55_s2312 008566eb;   # s2313 moved to fix2313.sh (25 Dec: run twice at once after a restart)
  log "lane 1 done" ) &
( for s in 2312 2313; do one m1b_sonnet56_s$s 008566eb 99 $S5/mono_m1_sonnet56.yaml $s; done; log "lane 2 done" ) &
for s in 4996 5818 8435 9160; do ( one wealdmarch_6s${s}_ash-haiku55_reed-haiku55 v022 100 $B/wealdmarch_6s${s}_ash-haiku55_reed-haiku55.yaml ""; log "lane 6s$s done" ) & sleep 20; done
wait; log "all done"
