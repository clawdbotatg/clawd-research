#!/usr/bin/env python3
"""Prompt on stdin -> local Qwen4 (serve.sh) -> reply on stdout. Bare model, no tools."""
import json, os, sys, urllib.request
body = {"messages": [{"role": "user", "content": sys.stdin.read()}],
        "max_tokens": int(os.environ.get("QWEN_MAX_TOKENS", "16000"))}
req = urllib.request.Request(
    f"http://127.0.0.1:{os.environ.get('QWEN_PORT', '8089')}/v1/chat/completions",
    json.dumps(body).encode(), {"content-type": "application/json"})
with urllib.request.urlopen(req, timeout=1750) as r:
    d = json.load(r)
c = d["choices"][0]
print(c["message"]["content"] or "")
with open(os.environ.get("QWEN_LOG", "/dev/null"), "a") as f:
    f.write(json.dumps({"finish": c.get("finish_reason"), "usage": d.get("usage"), "think_chars": len(c["message"].get("reasoning_content") or "")}) + "\n")
