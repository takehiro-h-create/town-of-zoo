# 本人だけの言い方（あだ名・内輪の言葉）は日記に無いので、今の探し方では当たらない。使うほど覚えるかを測る
# 30日について、その日の中心の人や物に本人だけのあだ名を付け、あだ名だけを使った一言を4つ作る（Gemini）
import json, re, subprocess, urllib.request, concurrent.futures as cf, random
exec(open("多解像度.py", encoding="utf-8").read().split("W = [(")[0])
GK = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip()
days = random.Random(7).sample(OK, 30)
def ask(i):
    p = ("下はユイ（中学2年）のある日の日記です。この日の中心の人か物に、ユイだけが使う変なあだ名を1つ付けてください（日記に無い言葉で。例：カナ先輩→『ヤスリ姫』）。"
         "そのあだ名を必ず使い、日記の言葉は使わずに、ユイがその日の事を村人に話す一言を4つ、25字以内で作ってください。1行目にあだ名、2〜5行目に一言。記号や番号なし。\n\n" + "".join(TXT[i]))
    body = json.dumps({"contents": [{"parts": [{"text": p}]}], "generationConfig": {"temperature": 0.9, "thinkingConfig": {"thinkingBudget": 0}}}).encode()
    for _ in range(3):
        try:
            a = json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key=" + GK, body, {"Content-Type": "application/json"}), timeout=60))["candidates"][0]["content"]["parts"][0]["text"]
            L = [re.sub(r"^[\d\.\)・\-\s「]+|」$", "", l).strip() for l in a.splitlines() if l.strip()]
            return dict(ev=i, ada=L[0], toi=L[1:5])
        except Exception: pass
with cf.ThreadPoolExecutor(8) as ex: R = [r for r in ex.map(ask, days) if r and len(r["toi"]) == 4]
json.dump(R, open("あだ名.json", "w"), ensure_ascii=False, indent=1); print(len(R), R[0])
