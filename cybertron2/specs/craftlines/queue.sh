#!/usr/bin/env bash
# W4-3: the nine arms on their original engines, shortest first, three at a time. Relaunch to pick up stopped or cut-off arms.
printf '%s\n' \
  "craftlines_world0_haiku55 25 w0" \
  "craftlines_scattering_haiku55 40 e29" \
  "craftlines_fallowmere_haiku55 60 e29" \
  "craftlines_narrowdale_haiku55 45 nd" \
  "craftlines_marchwater_haiku55 45 mw" \
  "craftlines_twinmere_haiku55 60 tm" \
  "craftlines_fairwater_haiku55 40 fw" \
  "craftlines_wealdmarch_twopeoples_haiku55 100 wm" \
  "craftlines_wealdmarch_onepeople_haiku55 100 wm" \
| xargs -P 3 -L 1 bash /home/user/clrepeat/v2/run_one.sh
echo "$(date -u +%FT%TZ) queue pass done" >> /home/user/clrepeat/v2/log.txt
