#!/bin/zsh
# ダブルクリックで：声の係（手元の小さい係）が動いていなければ起こし、Safari で村を開く。
cd "$(dirname "$0")"
# 声の係が古い中身のまま動いていたら（新しい口 /mukae を知らない）、声の係だけ起こし直す
# （声の係かどうかは、/genki の返事に「nise」の欄がある事で見分ける。ほかの物なら止めない）
if /usr/bin/curl -s -m 2 http://127.0.0.1:8781/genki | /usr/bin/grep -q '"nise"' && ! /usr/bin/curl -s -m 2 http://127.0.0.1:8781/mukae/mihon | /usr/bin/grep -q '"ok": true'; then
  for P in $(/usr/sbin/lsof -nP -t -iTCP:8781 -sTCP:LISTEN 2>/dev/null); do kill $P; done; sleep 0.6
fi
if ! /usr/bin/curl -s -m 2 http://127.0.0.1:8781/genki >/dev/null; then
  /usr/bin/nohup /usr/bin/python3 道具/声の係.py >/dev/null 2>&1 &
  for i in 1 2 3 4 5 6 7 8 9 10; do sleep 0.3; /usr/bin/curl -s -m 1 http://127.0.0.1:8781/genki >/dev/null && break; done
fi
# 裏の係（返事を考える小さいAI。裏の作り役の持ち物。ここでは起こすだけで、中は触らない）。起きるまで十数秒かかるので待たずに村を開く。
# その間に話しかけても村は止まらない（仮の返事になる）。
URA="$(cd ../裏 2>/dev/null && pwd)"; URA_PY="${TOZ_PYTHON:-$URA/../.venv/bin/python}"   # 頭脳を動かす Python（README「動かし方」で作る .venv。TOZ_PYTHON で替えられる）
if ! /usr/bin/curl -s -m 2 http://127.0.0.1:8780/genki >/dev/null; then
  if [ -f "$URA/kakari.py" ] && [ -x "$URA_PY" ]; then
    (cd "$URA" && HF_HUB_OFFLINE=1 KAKARI_SAKKI=${KAKARI_SAKKI:-1} /usr/bin/nohup "$URA_PY" kakari.py >/dev/null 2>&1 &)
    echo "裏の係：起こしました（十数秒で返事ができるようになります）"
  else echo "裏の係が見つかりません（村は開きます。返事は仮の字になります）"; fi
else echo "裏の係：動いています"; fi
# 携帯の受け口（同じ Wi-Fi の携帯から QR で写真を送る口・ポート 8790）。MURA_KEITAI=0 なら起こさない
if [ "${MURA_KEITAI:-1}" != 0 ] && ! /usr/bin/curl -s -m 2 -o /dev/null http://127.0.0.1:8790/qr; then
  /usr/bin/nohup /usr/bin/python3 道具/携帯の受け口.py >/dev/null 2>&1 &
  echo "携帯の受け口：起こしました（写真を入れる画面に QR が出ます）"
fi
if /usr/bin/curl -s -m 2 http://127.0.0.1:8781/genki >/dev/null; then echo "声の係：動いています"; else echo "声の係が起きませんでした（村は開きますが、声は使えません）"; fi
# MURA_PAGE＝開くページ（無ければ始まりの映像 はじまり.html → 村へ行く で村）／MURA_HASH＝アドレスの後ろに付ける合図
[ -n "$MURA_AKENAI" ] || /usr/bin/open -a Safari "http://127.0.0.1:8781/${MURA_PAGE:-%E3%81%AF%E3%81%98%E3%81%BE%E3%82%8A.html}${MURA_HASH}"
