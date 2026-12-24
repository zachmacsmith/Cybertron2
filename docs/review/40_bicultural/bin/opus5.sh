#!/usr/bin/env bash
# World 1 (the Scattering) with every person Opus 5, seed 2311, to day 99 on 00c8cb9b + backport (5da60413), alongside the Haiku
# repeats (Zach, 24 Dec: "Do I now alongside haiku"; W-234).
M=/home/user/mono1; A=m5_opus5; cd $M
log(){ echo "$(date -u +%FT%TZ) opus5 $*" >> $M/log.txt; }
while [ ! -f $M/$A.done ]; do
  bash bin/seed_stop90.sh $A 00c8cb9b 99 /home/user/Cybertron2/cybertron2/specs/mono/mono_m5_opus5.yaml ""
  d=$(wc -l < $M/$A/days.jsonl 2>/dev/null || echo 0)
  [ "$d" -ge 99 ] && { touch $M/$A.done; log "$A finished at day $d"; break; }
  grep -E '^day [0-9]+:' $M/$A.log 2>/dev/null | tail -1 | grep -q ' alive 0,' && { touch $M/$A.done; log "$A died out at day $d"; break; }
  log "$A: stopped at day $d (weekly window or error), checking again in 30 minutes"; sleep 1800
done
log "all done"
