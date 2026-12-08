#!/bin/bash
# Stops the agent in any trial older than CAP minutes (CI's own backstop is 190). The trial is then graded on what it did.
export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
CAP=${1:-190}; Q=/Users/austingriffith/clawd/clawd-harness/projects/clawd-research/qwen4
while pgrep -f "ethevals run --config local-model" >/dev/null; do
  for C in $(docker ps --format '{{.Names}}' | grep -- '-main-'); do
    start=$(docker inspect -f '{{.State.StartedAt}}' $C | cut -d. -f1)
    age=$(( ( $(date -u +%s) - $(date -u -j -f '%Y-%m-%dT%H:%M:%S' "$start" +%s) ) / 60 ))
    if [ $age -ge $CAP ] && ! grep -q "capped $C" $Q/harbor.log; then
      echo "$(date '+%m-%d %H:%M:%S') capped $C at ${age} min" >> $Q/harbor.log
      docker exec -u root $C sh -c 'for p in /proc/[0-9]*; do case "$(tr "\0" " " < $p/cmdline 2>/dev/null)" in "opencode "*) kill ${p#/proc/};; esac; done; true'
    fi
  done
  sleep 60
done
