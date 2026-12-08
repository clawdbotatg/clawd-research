#!/bin/bash
# Full BuidlGuidl/ethevals board on local Qwen4 (Harbor). Resumes if rerun with the same output.
R=/Users/austingriffith/clawd/clawd-harness/projects/ethevals-buidlguidl
Q=/Users/austingriffith/clawd/clawd-harness/projects/clawd-research/qwen4
export CLAUDE_CODE_OAUTH_TOKEN=$(grep -m1 '^CLAUDE_TOKEN_SLOP_BUIDLGUIDL=' /Users/austingriffith/clawd/clawd-harness/.clawd-harness.env | cut -d= -f2-)
[ -f "$R/.env" ] && { K=$(grep -m1 '^ALCHEMY_API_KEY=' "$R/.env" | cut -d= -f2-); [ -n "$K" ] && export MAINNET_RPC_URL="https://eth-mainnet.g.alchemy.com/v2/$K"; }
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL CLAUDECODE CLAUDE_CONFIG_DIR
for v in $(env | grep -oE '^CLAUDE_CODE_[A-Z_]+' | grep -v OAUTH_TOKEN); do unset $v; done
export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
cd "$R" && echo "$(date '+%m-%d %H:%M:%S') start (rpc: ${MAINNET_RPC_URL:+set})" >> $Q/harbor.log
caffeinate -i /Users/austingriffith/.local/bin/uv run ethevals run --config local-model.yaml --modes internet vanilla --budget 0 --output results/qwen4 >> $Q/harbor-run.log 2>&1
echo "$(date '+%m-%d %H:%M:%S') exit $?" >> $Q/harbor.log
