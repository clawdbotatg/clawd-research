#!/bin/bash
# Qwen4-35B-A3B, full precision (BF16), on llama.cpp. OpenAI API on :8089.
# Needs llama.cpp >= 1.1.1 (b12977). The 41 GB n-gram table stays on SSD.
D=$(ls -d ~/.cache/huggingface/hub/models--unsloth--Qwen4-35B-A3B-GGUF/snapshots/* | tail -1)
exec llama-server \
  --model "$D/BF16/Qwen4-35B-A3B-BF16-00001-of-00003.gguf" \
  --mmproj "$D/mmproj-BF16.gguf" \
  --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU \
  --spec-type draft-mtp --spec-draft-n-max 2 \
  -c "${QWEN_CTX:-131072}" -np 1 \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 \
  --host 127.0.0.1 --port "${QWEN_PORT:-8089}" "$@"
