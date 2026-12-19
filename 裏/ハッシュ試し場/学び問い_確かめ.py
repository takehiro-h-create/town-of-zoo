# 作った一言1620のうち、日記から見て本当にその日の話か大きいAIに確かめ、合う物だけ残す（作り物の雑音を除く）
import json, re, subprocess, urllib.request, concurrent.futures as cf
exec(open("多解像度.py", encoding="utf-8").read().split("W = [(")[0])
GK = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip()
ALL = [x for f in ("学び問い.json", "学び問い_話し言葉.json") for x in json.load(open(f, encoding="utf-8")) if EVD[x["ev"]] <= KYOU]
def ask(x):
    c = tajyou(x["toi"], (3, 1, 0, 1))[:10]
    if x["ev"] not in c: c = c[:9] + [x["ev"]]
    import random; random.Random(x["toi"]).shuffle(c)
    kaku = "\n".join("%d) %s" % (k + 1, "".join(TXT[i])) for k, i in enumerate(c))
    p = "下はユイの日記10日分です。ユイが村人に言った一言が、どの日の事を話しているか、番号を1つだけ答えてください。どれとも言えなければ0。\n一言：%s\n\n%s" % (x["toi"], kaku)
    body = json.dumps({"contents": [{"parts": [{"text": p}]}], "generationConfig": {"temperature": 0, "thinkingConfig": {"thinkingBudget": 0}}}).encode()
    for _ in range(3):
        try:
            a = json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key=" + GK, body, {"Content-Type": "application/json"}), timeout=60))["candidates"][0]["content"]["parts"][0]["text"]
            n = int(re.findall(r"\d+", a)[0]); return dict(x, ok=(n > 0 and c[n - 1] == x["ev"]))
        except Exception as e: pass
    return dict(x, ok=None)
with cf.ThreadPoolExecutor(8) as ex: R = list(ex.map(ask, ALL))
json.dump(R, open("学び問い_確かめ済み.json", "w"), ensure_ascii=False, indent=0)
print("確かめた", len(R), "合う", sum(1 for r in R if r["ok"]), "合わない", sum(1 for r in R if r["ok"] is False), "失敗", sum(1 for r in R if r["ok"] is None))
