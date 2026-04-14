#!/bin/bash
set -e

cd "$HOME"
mkdir -p "$HOME/.local/result"

python3 "$HOME/.local/bin/send_to_server.py" \
  --host server \
  --port 5003 \
  --files "$HOME/cover.wav" "$HOME/stego.wav" | tee "$HOME/.local/result/send.log"
