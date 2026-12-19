# 学ぶ用の問いを試験と別に作る：日記1日ごとに、ユイが村人に言いそうな一言を5つ（Gemini 3.5 Flash-Lite）
import os, sys, json, re, subprocess, urllib.request, concurrent.futures as cf
exec(open("多解像度.py", encoding="utf-8").read().split("TXT = collections")[0])
import collections
TXT = collections.defaultdict(list)
for m in M: TXT[ev_of[m["fid"]]].append(m["text"])
GK = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip()
def ask(i):
    p = ("下はユイ（中学2年）のある日の日記です。後日ユイが動物の村人に話しかける一言を5つ作ってください。"
         "中学生が話す時の話し言葉で、日記の言葉を使わず別の言い方に言い換える（例：日記『満員の客席』→『人がいっぱいの前で吹けたらな』）。固有名詞を言わず「あの子」「あれ」で済ます・語順が崩れる・言いさし・聞き間違えた音・関係ない前置き付き、などを混ぜる。1つ25字以内。1行に1つ、番号や記号なし。\n\n" + "".join(TXT[i]))
    body = json.dumps({"contents": [{"parts": [{"text": p}]}], "generationConfig": {"temperature": 0.9}}).encode()
    for _ in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=" + GK, body, {"Content-Type": "application/json"}), timeout=60)
            a = json.load(r)["candidates"][0]["content"]["parts"][0]["text"]
            return i, [re.sub(r"^[\d\.\)・\-\s「]+|」$", "", l).strip() for l in a.splitlines() if l.strip()][:5]
        except Exception as e: err = e
    return i, []
with cf.ThreadPoolExecutor(8) as ex: R = list(ex.map(ask, range(len(EV))))
out = [dict(ev=i, toi=t) for i, ts in R for t in ts if t]
json.dump(out, open("学び問い_話し言葉.json", "w"), ensure_ascii=False, indent=0); print(len(out), "問", out[:3])
