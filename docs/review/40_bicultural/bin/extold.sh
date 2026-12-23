#!/usr/bin/env bash
# The Scattering Sonnet 5 run (m5_sonnet5) carried on from its published day 50 to day 99 on 00c8cb9b + the seat_models patch (code 5da60413) (W-232, O-246).
M=/home/user/mono1; cd $M
log(){ echo "$(date -u +%FT%TZ) extold $*" >> $M/log.txt; }
for A in m5_sonnet5; do
  [ -f $M/$A.done ] && continue
  while :; do
    while pgrep -f "cybertron2.engine resume .*$A .*--until d[0-9]+\.memory" > /dev/null && [ ! -f $M/$A.replayed ]; do sleep 60; done
    bash bin/ladder_stop90.sh $A 00c8cb9b 99
    d=$(wc -l < $M/$A/days.jsonl 2>/dev/null || echo 0)
    [ "$d" -ge 99 ] && { touch $M/$A.done; log "$A finished at day $d"; break; }
    grep -E '^day [0-9]+:' $M/$A.log 2>/dev/null | tail -1 | grep -q ' alive 0,' && { touch $M/$A.done; log "$A died out at day $d"; break; }
    log "$A: weekly window at 0.9, checking again in 30 minutes (day $d)"; sleep 1800
  done
done
log "all done"
