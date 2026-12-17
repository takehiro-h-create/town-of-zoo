#!/bin/zsh
# 録画用の写しの係(8786)を初めの状態に戻す。8786 の /modosu を呼ぶだけ（写しの置き場 録画の写し_1217 の中だけ・控えはその中に取られる）。本物の 8780/8782/思い出.json は触らない。
curl -s -m 100 -X POST localhost:8786/modosu -H 'Content-Type: application/json' -d '{}'; echo
