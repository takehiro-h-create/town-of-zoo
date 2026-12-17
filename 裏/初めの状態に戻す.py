#!/usr/bin/env python3
# 発表の練習のたびに、整理で足された思い出・会話の帳面・出迎えの印を、控えを取ってから初めの状態に戻す（1コマンド）。
# 係(8780)が動いていれば係に頼む（係の中の記憶もいっしょに戻る）。動いていなければ、ファイルだけ直接戻す。
# 使い方: python3 初めの状態に戻す.py   （村を開く.command からも同じ1行で呼べる）。控え＝戻す前の控え_日時/ に作る。
import json, os, sys, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
try:
    r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8780/modosu", data=b"{}", headers={"Content-Type": "application/json"}), timeout=120)); how = "係(8780)に頼んだ"
except Exception:
    import kioku; r = kioku.modosu(); how = "係が止まっていたので、ファイルを直接戻した（係を起こす時は初めの状態で読む）"
print("初めの状態に戻した：思い出 %d行・キーワード表 %d件・帳面 %d行を取り除いた（%s）。控え：%s" % (r["思い出"], r["キーワード表"], r["帳面"], how, r["控え"] or "（戻す物が無かった）"))
