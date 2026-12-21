#!/usr/bin/env bash
# One arm of W4-3 on its original engine: start it, or go on with it if stopped (usage) or cut off, then publish it once finished.
#   run_one.sh <name> <days> <engine worktree key>
set -u
NAME="$1"; DAYS="$2"; ENG="$3"
BASE=/home/user/clrepeat/v2; OUT=$BASE/runs/$NAME; LOG=$BASE/log.txt
export LLM_BACKEND=claude_code CYBERTRON2_WEEK_STOP=${CYBERTRON2_WEEK_STOP:-0.99} HF_HUB_DISABLE_XET=1
cd /home/user/eng/$ENG || exit 2
[ -f "$OUT/.published" ] && exit 0
RC=1
if [ -d "$OUT" ] && [ ! -f "$OUT/.finished" ]; then
  echo "$(date -u +%FT%TZ) resume $NAME" >> $LOG
  rm -f "$OUT/STOPPED.md"
  python3 -m cybertron2.engine resume "$OUT" --from-last >> "$OUT.log" 2>&1; RC=$?
  if [ $RC -ne 0 ] && tail -3 "$OUT.log" | grep -q "no finished day\|no journal"; then
    echo "$(date -u +%FT%TZ) restart $NAME (nothing finished to go on from)" >> $LOG; rm -rf "$OUT"
  fi
fi
if [ ! -d "$OUT" ]; then
  echo "$(date -u +%FT%TZ) start $NAME ($DAYS days, engine $ENG $(git log -1 --format=%h))" >> $LOG
  python3 -m cybertron2.engine run "$BASE/specs/$NAME.yaml" --days "$DAYS" --out "$OUT" > "$OUT.log" 2>&1; RC=$?
fi
if [ -f "$OUT/STOPPED.md" ] || { [ $RC -ne 0 ] && [ ! -f "$OUT/.finished" ]; }; then
  echo "$(date -u +%FT%TZ) stopped $NAME rc=$RC $(tail -1 "$OUT.log" | cut -c1-200)" >> $LOG; exit 0
fi
touch "$OUT/.finished"
echo "$(date -u +%FT%TZ) end $NAME $(tail -1 "$OUT.log" | cut -c1-200)" >> $LOG
cd /home/user/c2bench && python3 -m cybertron2.engine publish "$OUT" --push --staging "$BASE/staging_$NAME" >> "$OUT.log" 2>&1 && touch "$OUT/.published"
echo "$(date -u +%FT%TZ) published $NAME rc=$? $(tail -1 "$OUT.log" | cut -c1-200)" >> $LOG
