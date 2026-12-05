# Qwen 4 on the Mac (2026-12-05)

Only one open Qwen 4 model exists: Qwen4-35B-A3B (Apache 2.0, out 2026-12-03).
Qwen4-Max is API-only. The 27B, Flash and Plus weights are not out.

## Run it

- Start: `./serve.sh` — llama.cpp (needs >= 1.1.1), full-precision BF16 from
  `unsloth/Qwen4-35B-A3B-GGUF`, 113 GB on disk, about 88 GB RAM, 48 tok/s on the M3 Max.
- Chat: http://localhost:8089 — API: `http://127.0.0.1:8089/v1` (OpenAI-style, no key).
- Script: `echo "prompt" | ./ask.py`. Set `QWEN_MAX_TOKENS` high (40000): it thinks
  for a long time, and a low cap gives an empty reply.
- Stop: `pkill -f "llama-server.*8089"`.
- One request at a time. Don't use `PORT`/`CTX` env names; the harness sets `PORT`.

## Is it Opus 4.8 level? No.

| Test | Qwen 4 | Compare |
|---|---|---|
| simple-eval (60 easy tasks) | 96.7 | Opus 4.8 90, Haiku 4.5 98.3 — test is too easy to separate them |
| ethevals (100) | 63 of 88 graded | Opus 5.5 89, Sonnet 5.5 85, Haiku 4.5 62 |

ethevals was the bare model with no tools, Sonnet as judge. It was stopped early:
12 evals were never regraded. First pass: concepts 24/25, transactions 18/25,
building 6/25, security 13/25 (15 empty replies from a 16k token cap; the rerun
with 40k had moved the total from 61 to 63 when stopped). The 6 build-a-file evals fail without tools.
Result file: `projects/ethevals/results/qwen4-35b-a3b.json` (not committed).

Outside numbers agree: Alibaba's table beats Opus 4.8 on a few agent tests
(DeepSWE 61.8 vs 59.0) and loses badly on repo-scale coding (NL2Repo 51.7 vs 69.4).
Artificial Analysis index 25; Plotly data bench tied 48th of 65.

## "Obliterated" = abliterated

Weights edited to remove the direction that makes the model refuse. No retraining.
OBLITERATED and Heretic are two such builds. Heretic's own tests show a cost
(GPQA down 4 points, more loops). Not downloaded.
