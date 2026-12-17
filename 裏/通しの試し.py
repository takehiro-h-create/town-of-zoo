# 頼み8：通しの試し。作り物のユイの新しい話3つ → /hanasu（帳面に入る）→ /seiri → 足された思い出 → 村人を替えて /demukae と /hanasu。
# 試験の一言は使わない。複製の置き場（試し場/）で動く係(8795)に当てる＝本物の思い出は汚さない。使い方: python3 通しの試し.py [ポート]
import json, sys, urllib.request
P = sys.argv[1] if len(sys.argv) > 1 else "8795"; B = "http://127.0.0.1:" + P
def post(path, d): return json.load(urllib.request.urlopen(urllib.request.Request(B + path, data=json.dumps(d, ensure_ascii=False).encode(), headers={"Content-Type": "application/json"}), timeout=600))
K0 = "2026-12-16"; K1 = "2026-12-17"
NEW = [("アオちゃん", "来週の土曜、ミホと水族館に行くんだ"), ("タイガー", "昨日、図書館で宮沢賢治の本を借りたよ。銀河鉄道の夜っていうんだ"), ("ゼブラ", "今度の日曜に、お母さんとチョコチップのクッキーを焼く約束をしたんだ")]
out = {"新しい話": [], "整理": None, "出迎え": [], "あとで": []}
for m, t in NEW:
    r = post("/hanasu", dict(mura=m, hitokoto=t, kyou=K0)); out["新しい話"].append(dict(mura=m, hitokoto=t, henji=r["henji"], 入った思い出=[x["text"] for x in r["omoide"]])); print(m, t, "→", r["henji"], flush=True)
out["整理"] = post("/seiri", dict(kyou=K0)); print("整理", json.dumps(out["整理"], ensure_ascii=False), flush=True)
for m in ("タイガー", "ゼブラ", "アオちゃん"):
    r = post("/demukae", dict(mura=m, kyou=K1)); out["出迎え"].append(dict(mura=m, **r)); print("出迎え", m, r, flush=True)
ASK = [("ゼブラ", "週末ってどこか行くんだっけ？"), ("アオちゃん", "借りた本って何て名前だったっけ"), ("タイガー", "日曜の約束、何を作るんだったかな")]
for m, t in ASK:
    r = post("/hanasu", dict(mura=m, hitokoto=t, kyou=K1)); out["あとで"].append(dict(mura=m, hitokoto=t, henji=r["henji"], 入った思い出=[x["text"] for x in r["omoide"]])); print("あとで", m, t, "→", r["henji"], [x["text"] for x in r["omoide"]], flush=True)
json.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else "通しの試し_結果.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
