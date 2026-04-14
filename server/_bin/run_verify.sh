#!/bin/bash
set -e

cd "$HOME"
mkdir -p "$HOME/.local/result"

python3 "$HOME/.local/bin/verify_auth.py" \
  --input "$HOME/.local/result/recovered_auth.txt" | tee "$HOME/.local/result/verify.log"

