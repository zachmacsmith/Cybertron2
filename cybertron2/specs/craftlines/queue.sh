#!/usr/bin/env bash
# The nine arms, shortest first, three at a time (W4-3).
cd /home/user/clrepeat
printf '%s\n' \
  "craftlines_world0_haiku55 25" \
  "craftlines_fallowmere_haiku55 60" \
  "craftlines_scattering_haiku55 50" \
  "craftlines_narrowdale_haiku55 60" \
  "craftlines_marchwater_haiku55 45" \
  "craftlines_twinmere_haiku55 60" \
  "craftlines_fairwater_haiku55 40" \
  "craftlines_wealdmarch_twopeoples_haiku55 100" \
  "craftlines_wealdmarch_onepeople_haiku55 100" \
| xargs -P 3 -L 1 bash /home/user/clrepeat/run_one.sh
echo "$(date -u +%FT%TZ) queue done" >> /home/user/clrepeat/log.txt
