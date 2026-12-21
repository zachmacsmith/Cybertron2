#!/usr/bin/env bash
# One all-Haiku craft-lines arm (W4-3): start it, or go on with it if it was stopped (usage) or cut off (the task's time limit),
# then publish it to the dataset once it has finished. A published arm is skipped. Relaunching queue.sh picks everything up.
#   run_one.sh <name> <days>
set -u
NAME="$1"; DAYS="$2"
REPO=/home/user/c2bench; BASE=/home/user/clrepeat; OUT=$BASE/$NAME; LOG=$BASE/log.txt
export LLM_BACKEND=claude_code CYBERTRON2_WEEK_STOP=${CYBERTRON2_WEEK_STOP:-0.97} HF_HUB_DISABLE_XET=1
cd "$REPO" || exit 2
[ -f "$OUT/.published" ] && exit 0
RC=1
if [ -d "$OUT" ] && [ ! -f "$OUT/.finished" ]; then
  echo "$(date -u +%FT%TZ) resume $NAME" >> $LOG
  rm -f "$OUT/STOPPED.md"
  python3 -m cybertron2.engine resume "$OUT" --from-last >> "$OUT.log" 2>&1; RC=$?
  if [ $RC -ne 0 ] && tail -3 "$OUT.log" | grep -q "no finished day\|no journal"; then
    echo "$(date -u +%FT%TZ) restart $NAME (nothing finished to go on from)" >> $LOG
    rm -rf "$OUT"
  fi
fi
if [ ! -d "$OUT" ]; then
  echo "$(date -u +%FT%TZ) start $NAME ($DAYS days)" >> $LOG
  python3 -m cybertron2.engine run "cybertron2/specs/craftlines/$NAME.yaml" --days "$DAYS" --out "$OUT" > "$OUT.log" 2>&1; RC=$?
fi
if [ -f "$OUT/STOPPED.md" ] || { [ $RC -ne 0 ] && [ ! -f "$OUT/.finished" ]; }; then
  echo "$(date -u +%FT%TZ) stopped $NAME rc=$RC $(tail -1 "$OUT.log" | cut -c1-200)" >> $LOG
  exit 0
fi
touch "$OUT/.finished"
echo "$(date -u +%FT%TZ) end $NAME rc=$RC $(tail -1 "$OUT.log" | cut -c1-200)" >> $LOG
python3 -m cybertron2.engine publish "$OUT" --push --staging "$BASE/staging_$NAME" >> "$OUT.log" 2>&1 && touch "$OUT/.published"
echo "$(date -u +%FT%TZ) published $NAME rc=$? $(tail -1 "$OUT.log" | cut -c1-200)" >> $LOG
