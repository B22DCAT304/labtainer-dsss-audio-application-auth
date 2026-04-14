#!/bin/bash
set -e

cd "$HOME"
mkdir -p "$HOME/.local/result"

python3 "$HOME/.local/bin/embed_auth.py" \
  --input "$HOME/cover.wav" \
  --auth "$HOME/auth.txt" \
  --key "$HOME/key.txt" \
  --output "$HOME/stego.wav" | tee "$HOME/.local/result/embed.log"

ls -l "$HOME/stego.wav" >> "$HOME/.local/result/embed.log"
file "$HOME/stego.wav" >> "$HOME/.local/result/embed.log"
