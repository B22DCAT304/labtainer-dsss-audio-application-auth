#!/bin/bash
set -e

cd "$HOME"
mkdir -p "$HOME/.local/result"

python3 "$HOME/.local/bin/extract_auth.py" \
  --cover "$HOME/inbox/cover.wav" \
  --stego "$HOME/inbox/stego.wav" \
  --key "$HOME/key.txt" \
  --output "$HOME/.local/result/recovered_auth.txt" | tee "$HOME/.local/result/extract.log"
