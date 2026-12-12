#!/usr/bin/env bash
# One repeat of a monoculture arm with another seed (Zach, 11 Dec: variation across runs): arg 1 the arm's spec name (e.g. mono_m1_haiku55),
# arg 2 the run's name, arg 3 the seed, arg 4 the last day, arg 5 the engine worktree. Pauses at 90% of the 5-hour window and resumes
# 10 minutes later for up to 10 hours; stops at 90% of the weekly window; publishes when it stops (D5-27).
M=/home/user/mono1; S=$1; A=$2; SEED=$3; U=$4; C=$5
SPEC=/home/user/Cybertron2/cybertron2/specs/mono/$S.yaml
cd $C || exit 2
export LLM_BACKEND=claude_code CYBERTRON2_WEEK_STOP=0.9 CYBERTRON2_FIVE_STOP=0.9
log(){ echo "$(date -u +%FT%TZ) rep $*" >> $M/log.txt; }
log "resume $A ($S, seed $SEED) to day $U on $(git -C $C rev-parse --short HEAD) after the container was replaced"
python3 -m cybertron2.engine resume $M/$A --from-last --workers 4 --until d${U}.memory >> $M/$A.log 2>&1
for i in $(seq 1 60); do
  d=$(wc -l < $M/$A/days.jsonl 2>/dev/null || echo 0); [ "$d" -ge $((U + 1)) ] && break
  grep -E '^day [0-9]+:' $M/$A.log | tail -1 | grep -q ' alive 0,' && break
  tail -n 5 $M/$A.log | grep -q "weekly window is" && { log "$A stopped at the weekly 90% stop, day $d"; break; }
  sleep 600
  python3 -m cybertron2.engine resume $M/$A --from-last --workers 4 --until d${U}.memory >> $M/$A.log 2>&1
done
log "$A at day $(wc -l < $M/$A/days.jsonl 2>/dev/null || echo 0)"
cd /home/user/Cybertron2 && HF_HUB_DISABLE_XET=1 python3 -m cybertron2.engine publish $M/$A --push --staging $M/staging_$A >> $M/$A.publish.log 2>&1 && log "$A published at day $(wc -l < $M/$A/days.jsonl)"
