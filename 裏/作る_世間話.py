# 頼み16 A イ：村人同士の世間話の台本を Gemini で前もって作る（ユイの思い出・帳面は渡さない＝触れようがない）。係は選ぶだけ。
# 使い方: python3 作る_世間話.py 作る  → 世間話_台本_Geminiの答え.jsonl ／ python3 作る_世間話.py 組む → 世間話_台本.json（検品後）
import json, os, re, sys, subprocess, urllib.request, time, itertools, collections
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(H, "世間話_台本_Geminiの答え.jsonl"); OUT = os.path.join(H, "世間話_台本.json")
MURA = ["タイガー", "ゼブラ", "アオちゃん"]
FUKEI = {"hare": "晴れたいつもの村（季節は冬のはじめ）", "xmas": "雪が降るクリスマスの村", "yuki": "雪が積もった村", "natsumatsuri": "夏祭りの夜の村（屋台・花火）",
         "hanami": "桜が満開のお花見の村", "halloween": "ハロウィンの村（かぼちゃ）", "shougatsu": "お正月の村"}
STYLE = ("タイガー＝やさしいお姉さんのトラ（語尾「〜だよ」「〜だったね」）。ゼブラ＝意地悪だけど実は相手に気がある男の子のシマウマ（語尾「〜じゃん」「〜だろ」、照れると「べ、別に〜」）。"
         "アオちゃん＝クールな猫（語尾「〜だね」「〜でしょ」・一人称は「僕」）。")
def gem(p):
    key = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip()
    b = {"contents": [{"parts": [{"text": p}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 1.0}}
    for i in range(4):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent", data=json.dumps(b).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"}), timeout=120))
            return json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: time.sleep(5 + 8 * i if "429" in str(e) else 2 + 3 * i)
def prompt(a, b, f):
    return ("動物の村の村人同士の、短い世間話の台本を作ります。全部作り物。\n" + STYLE + "\n場面：" + FUKEI[f] + "。\n"
            "話すのは %s（先に話す）と %s の2人だけ。%s→%s→%s→%s の順に4つ。1つ30字くらいまで（長くても35字）。\n" % (a, b, a, b, a, b) +
            "中身：天気・季節・景色・食べ物・眠い・相手へのちょっかい など軽い話。人間の女の子（飼い主）や、その子の話・うわさ話・内緒話・誰かの思い出は出さない。人の名前は村人の名前だけ。悪口・怖い話・お酒・大人の話は無し。かっこ（）は使わない。日本語だけ。\n"
            "それぞれの口ぶりがはっきり出るように。違う話題で4本。\n"
            "JSONだけ：{\"daihon\":[[{\"mura\":\"%s\",\"kotoba\":\"…\"},{\"mura\":\"%s\",\"kotoba\":\"…\"},{…},{…}], …4本]}" % (a, b))
MARK = {"タイガー": ["だよ", "だったね", "だね", "よ"], "ゼブラ": ["じゃん", "だろ", "べ、別に"], "アオちゃん": ["だね", "でしょ"]}
NG = re.compile(r"ユイ|飼い主|女の子|思い出|内緒|うわさ|噂|お酒|ビール|死|殺|[（）()]|[A-Za-z]{3,}")
if __name__ == "__main__" and sys.argv[1] == "作る":
    jobs = [(a, b, f) for a, b in itertools.permutations(MURA, 2) for f in FUKEI]
    def run(j):
        r = gem(prompt(*j))
        if r:
            with open(AN, "a", encoding="utf-8") as fo: fo.write(json.dumps(dict(a=j[0], b=j[1], fukei=j[2], r=r), ensure_ascii=False) + "\n")
    with ThreadPoolExecutor(4) as ex: list(ex.map(run, jobs))
    print("呼び出し", len(jobs))
if __name__ == "__main__" and sys.argv[1] == "組む":
    import saiten2
    ok = []; why = collections.Counter()
    for l in open(AN, encoding="utf-8"):
        d = json.loads(l)
        for s in d["r"].get("daihon", []):
            if not isinstance(s, list) or len(s) != 4: why["形"] += 1; continue
            seq = [x.get("mura") for x in s]; tx = [str(x.get("kotoba", "")).strip() for x in s]
            if seq != [d["a"], d["b"], d["a"], d["b"]]: why["順番"] += 1; continue
            if any(not t or len(t) > 38 for t in tx): why["長さ"] += 1; continue
            if any(NG.search(t) or not saiten2._kirei(t) for t in tx): why["ユイ・思い出・かっこ・外国語など"] += 1; continue
            if any(re.search({"ゼブラ": "僕|私", "タイガー": "俺|僕", "アオちゃん": "俺|私"}[m], t) for m, t in zip(seq, tx)): why["一人称が違う"] += 1; continue
            if any(m == "ゼブラ" and any(w in t for w in ("でしょ",)) or m == "アオちゃん" and any(w in t for w in ("じゃん", "べ、別に")) for m, t in zip(seq, tx)): why["他の口ぶり"] += 1; continue
            if not all(any(w in t for m2, t in zip(seq, tx) if m2 == m for w in MARK[m]) for m in set(seq)): why["口ぶりの印が無い(2つとも無い村人)"] += 1; continue
            ok.append(dict(futari=[d["a"], d["b"]], fukei=d["fukei"], kaiwa=[dict(mura=m, kotoba=t) for m, t in zip(seq, tx)]))
    json.dump(ok, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台本", len(ok), "／捨てた", dict(why), "／組と風景ごと", dict(collections.Counter("%s→%s" % tuple(o["futari"]) for o in ok)))
