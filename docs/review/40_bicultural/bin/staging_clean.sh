#!/usr/bin/env bash
# Removes publish staging folders untouched for 10 minutes while no publish is running (rebuilt 23 Dec).
M=/home/user/mono1
while :; do
  if ! pgrep -f "cybertron2.engine publish" > /dev/null; then
    for d in $(find $M -maxdepth 1 -name 'staging_*' -type d -mmin +10); do rm -rf "$d"; echo "$(date -u +%FT%TZ) staging_clean removed $d" >> $M/log.txt; done
  fi
  sleep 300
done
