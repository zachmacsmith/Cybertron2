#!/usr/bin/env bash
# Fallowmere Sonnet 5.5 seed 2313 carried on to day 99 (Zach, 25 Dec: "just make it so that you can continue without crashing"; O-263).
# Its restore on 008566eb+backport (code 3bf13b45) stopped at d37.work with KeyError 'Emma' in _give: the original run crashed there too,
# on 12 Dec, and was resumed from d37.work on the fix 0ac02b0f (give from a party's store reads that container), code e3304f0e
# (its segments table). The worktree code/008566eb_give is 0ab97710 with that fix's verbs.py hunks applied: its code_sha is e3304f0e,
# the original's from day 37 on. The failed replay is kept as m1b_sonnet55_s2313.failed_replay. W-234. Functions from repeats.sh.
M=/home/user/mono1; R=/home/user/Cybertron2; cd $M
log(){ echo "$(date -u +%FT%TZ) give2313 $*" >> $M/log.txt; }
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
ext m1b_sonnet55_s2313 008566eb_give; log "done"
