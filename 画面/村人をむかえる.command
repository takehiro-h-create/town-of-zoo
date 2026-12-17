#!/bin/zsh
# ダブルクリックで：「村人をむかえる」（写真 → イラストの村人 → 村へ）を Safari で開く。
# 声の係・裏の係が動いていなければ起こす（村を開く.command と同じ）。写真は絵を作るAI（Gemini）にだけ送る。
cd "$(dirname "$0")"
MURA_PAGE="$(/usr/bin/python3 -c 'import urllib.parse;print(urllib.parse.quote("村人をむかえる.html"))')" ./村を開く.command
