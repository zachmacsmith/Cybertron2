#!/usr/bin/env bash
# seed_stop90.sh: ladder_stop90.sh with two more arguments, a spec path ($4, absolute) and a run seed ($5), for the repeat runs (24 Dec).
# A ladder world's run (W-226; args: run name, worktree, last day, default 60); otherwise narrowdale_stop90.sh as it was. Usage stops at 90% of the
# 5-hour window (pauses, resumes every 10 minutes, up to 60 times a phase) and 90% of the weekly window (stops) (Zach, 13 Dec).
# Published each time it pauses or stops with days not yet published (Zach, 13 Dec: "publish an update each time they hit a limit
# so we don't lose it between limits"), every 20 days while it runs, replacing the last (Zach, 13 Dec: "publish and replace the
# previous version every 20 days as well just in case"), and at the end (D5-27). An engine already going is waited for, not restarted.
M=/home/user/mono1; A=$1; C1=$2; LAST=${3:-60}; SEED=${5:-}
SPEC=${4:-cybertron2/specs/bicultural/$A.yaml}
export LLM_BACKEND=claude_code CYBERTRON2_WEEK_STOP=0.9 CYBERTRON2_FIVE_STOP=0.9
log(){ echo "$(date -u +%FT%TZ) ladder_stop90 $*" >> $M/log.txt; }
WEEKLY=
days(){ wc -l < $M/$A/days.jsonl 2>/dev/null || echo 0; }
PUB=$(cat $M/$A.published 2>/dev/null || echo 0)
publish(){   # publish if there are days since the last publish
  local d=$(days); [ "$d" -gt "$PUB" ] || return 0
  (cd /home/user/Cybertron2 && HF_HUB_DISABLE_XET=1 python3 -m cybertron2.engine publish $M/$A --push --staging $M/staging_$A >> $M/$A.publish.log 2>&1) \
    && { PUB=$d; echo $d > $M/$A.published; log "$A published at day $d ($1)"; }
}
watch(){   # while this run's engine is going: publish each 20 days past the last publish
  while pgrep -f "cybertron2.engine (run|resume) .*$A" > /dev/null; do
    [ "$(days)" -ge $((PUB + 20)) ] && publish "every 20 days"
    sleep 60
  done
}
gate(){   # before any engine starts: wait while the 5-hour window is at 90% or more; 1 if the weekly is (Zach, 13 Dec: a fresh engine
          # has no usage reading until its first call, so its own stop let a whole day through at each retry)
  while :; do
    read f s r < <(python3 $M/bin/usage_now.py 2>/dev/null)
    if [ -z "$f" ] || [ "$f" = unknown ]; then sleep 600; continue; fi
    python3 -c "import sys; sys.exit(0 if $s >= 0.9 else 1)" && { log "$A: weekly window at $s, stopping"; WEEKLY=1; return 1; }
    python3 -c "import sys; sys.exit(0 if $f < 0.9 else 1)" && return 0
    log "$A waiting: 5-hour window at $f"
    sleep 600
  done
}
engine(){   # $1 worktree, $2 last day: wait for this run's engine if one is going, else resume (or start) it
  if pgrep -f "cybertron2.engine (run|resume) .*$A" > /dev/null; then
    watch; return
  fi
  gate || return 1
  cd $M/code/$1 || exit 2
  if [ -f $M/$A/run.json ]; then
    python3 -m cybertron2.engine resume $M/$A --from-last --workers 6 --until d$2.memory >> $M/$A.log 2>&1 &
  else
    python3 -m cybertron2.engine run $SPEC --out $M/$A ${SEED:+--seed $SEED} --workers 6 --until d$2.memory >> $M/$A.log 2>&1 &
  fi
  sleep 5; watch; wait
}
phase(){   # $1 worktree, $2 last day
  log "$A to day $2 on $1"
  engine $1 $2
  for i in $(seq 1 60); do
    d=$(days); [ "$d" -ge $2 ] && return 0
    grep -E '^day [0-9]+:' $M/$A.log | tail -1 | grep -q ' alive 0,' && return 1
    { [ -n "$WEEKLY" ] || tail -n 5 $M/$A.log | grep -q "weekly window is"; } && { log "$A stopped at the weekly 90% stop, day $d"; return 1; }
    publish "paused at a limit"
    sleep 600
    engine $1 $2
  done
  return 1
}
phase $C1 $LAST
log "$A at day $(days)"
publish "stopped"
