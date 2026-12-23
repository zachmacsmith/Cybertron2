#!/usr/bin/env bash
# Wealdmarch runs 8 (resumed from its published journal, day 38), then 14, 9, 15, each to day 100 on v022 (1c7681be) through
# ladder_stop90.sh (W-230). Rebuilt 23 Dec in a new container; waits 30 minutes whenever the weekly window is at 90%.
M=/home/user/mono1; cd $M
log(){ echo "$(date -u +%FT%TZ) sonnet_chain2 $*" >> $M/log.txt; }
for A in wealdmarch_8_ash-heads-sonnet55_reed-haiku55 wealdmarch_14_ash-haiku55_reed-heads-sonnet55 \
         wealdmarch_9_ash-heads-opus55_reed-heads-sonnet55 wealdmarch_15_ash-heads-sonnet55_reed-heads-opus55; do
  [ -f $M/$A.done ] && continue
  while :; do
    while pgrep -f "cybertron2.engine resume .*$A .*--until d[0-9]+\.memory" > /dev/null && [ ! -f $M/$A.replayed ]; do sleep 60; done
    bash bin/ladder_stop90.sh $A v022 100
    d=$(wc -l < $M/$A/days.jsonl 2>/dev/null || echo 0)
    [ "$d" -ge 100 ] && { touch $M/$A.done; log "$A finished at day $d"; break; }
    grep -E '^day [0-9]+:' $M/$A.log 2>/dev/null | tail -1 | grep -q ' alive 0,' && { touch $M/$A.done; log "$A died out at day $d"; break; }
    log "$A: weekly window at 0.9, checking again in 30 minutes (day $d)"; sleep 1800
  done
done
log "all done"
