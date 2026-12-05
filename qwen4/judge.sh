#!/bin/bash
# ethevals judge: claude -p sonnet on the slop-buidlguidl subscription token (read at run time, never copied).
F=/Users/austingriffith/clawd/clawd-harness/.clawd-harness-uploads/paste-6d8e2786-claude-tokens-SKILL.md
export CLAUDE_CODE_OAUTH_TOKEN=$(grep -m1 '^CLAUDE_TOKEN_SLOP_BUIDLGUIDL=' "$F" | cut -d= -f2-)
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL CLAUDE_CONFIG_DIR CLAUDECODE
exec claude -p --model sonnet --strict-mcp-config --disallowedTools Bash,Edit,Write,WebFetch,WebSearch
