#!/usr/bin/env bash
# Sonnet 5.5 in the Scattering to three runs over 100 days (Zach, 25 Dec: "queue so that sonnet 5.5 gets at least 3 runs in world 1
# (extending any of hte existing ones for their part of this)"). The original (seed 2311) died out on day 42 and seed 2312 on day 41,
# so both are complete; seed 2313 had 5 alive at its last published day (49): restored from the dataset and carried on to day 99 on
# the Scattering's engine (00c8cb9b+backport), as the Haiku seed runs were (repeats.sh lanes 4-5). W-234. Functions copied from
# repeats.sh (that file is running and is not edited).
M=/home/user/mono1; R=/home/user/Cybertron2; cd $M
log(){ echo "$(date -u +%FT%TZ) sonnet55x $*" >> $M/log.txt; }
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
ext m5_sonnet55_s2313 00c8cb9b; log "done"
