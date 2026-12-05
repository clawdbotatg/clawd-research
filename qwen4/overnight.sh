#!/bin/bash
# Overnight ethevals on local Qwen4 through OpenCode (the published method for open models).
# Starts at 23:00, 4 evals at once, Sonnet judge, stops at 08:00 and puts the normal server back.
Q=/Users/austingriffith/clawd/clawd-harness/projects/clawd-research/qwen4
E=/Users/austingriffith/clawd/clawd-harness/projects/ethevals
LOG=$Q/overnight.log
say() { echo "$(date '+%m-%d %H:%M:%S') $*" >> "$LOG"; }
until_ts() { date -j -f "%Y-%m-%d %H:%M:%S" "$1" +%s; }

START=$(until_ts "$(date +%Y-%m-%d) 23:00:00"); now=$(date +%s)
[ "$START" -gt "$now" ] && { say "waiting until 23:00"; sleep $((START - now)); }
STOP=$(( START + 9*3600 ))   # 08:00

up() {  # up <ctx> <np>
  pkill -f "llama-server.*8089"; sleep 6
  QWEN_CTX=$1 nohup "$Q/serve.sh" -np "$2" > "$Q/server-overnight.log" 2>&1 &
  for i in $(seq 1 90); do sleep 2; curl -s -m 2 localhost:8089/health | grep -q '"ok"' && return 0; done
  return 1
}
CONC=4
if   up 524288 4; then CONC=4
elif up 262144 2; then CONC=2
else up 131072 1; CONC=1; fi
say "server up, concurrency $CONC, $(memory_pressure | tail -1)"

# preflight: can it write a file through opencode?
P=$(mktemp -d); ( cd "$P" && echo "Create a file named hi.txt containing exactly the word ok. Then reply done." | timeout 1200 opencode run --model local/qwen4-35b-a3b > "$Q/preflight.log" 2>&1 )
[ -f "$P/hi.txt" ] && say "preflight OK: file written" || say "preflight FAILED: no file written (see preflight.log) - running anyway"

# heat watchdog: pause the model 3 min if macOS reports thermal pressure
( while :; do t=$(pmset -g therm); lim=$(echo "$t" | awk -F= '/CPU_Speed_Limit/{gsub(/ /,"",$2);print $2}')
    if echo "$t" | grep -qiE "warning level.*[1-9]" || { [ -n "$lim" ] && [ "$lim" -lt 100 ]; }; then
      say "HOT: pausing 3 min"; pkill -STOP -x llama-server; sleep 180; pkill -CONT -x llama-server; fi
    sleep 30; done ) & WD=$!

cd "$E" && caffeinate -i /Users/austingriffith/.local/bin/uv run --with pyyaml python3 run.py \
  --name qwen4-35b-a3b --executor opencode --model local/qwen4-35b-a3b \
  --judge-cmd "$Q/judge.sh" --resume --concurrency "$CONC" >> "$Q/overnight-run.log" 2>&1 & RUN=$!
say "run started pid $RUN"
while kill -0 $RUN 2>/dev/null; do
  [ "$(date +%s)" -ge "$STOP" ] && { say "08:00 reached, stopping run"; pkill -f "run.py --name qwen4-35b-a3b"; pkill -f "opencode run --model local"; break; }
  sleep 60
done
kill $WD 2>/dev/null; pkill -CONT -x llama-server
pkill -f "opencode serve --service"; pkill -f "opencode-pty daemon"
say "run ended: $(tail -4 "$Q/overnight-run.log" | tr '\n' ' ' | cut -c1-300)"
up 131072 1 && say "normal server back on :8089"
