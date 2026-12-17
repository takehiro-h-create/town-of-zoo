# 帳面を整理する時（会話の後）に、大きいAI（Gemini）が出来事1件ごとにキーワードと言いかえの語を取り出し、絵の説明を1行つけて キーワード表.json にする。
# ・渡すのは作り物のユイの帳面と短い事実だけ（固定試験の一言は一切渡さない）。鍵は中で読むだけで表示しない。
# 使い方: python3 作る_キーワード表.py [--model gemini-pro-latest] [--only e001,e002]
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import json, os, sys, subprocess, urllib.request, time, argparse, concurrent.futures as cf
H = os.path.dirname(os.path.abspath(__file__)); SRC = basho.zunou("実験4")
ap = argparse.ArgumentParser(); ap.add_argument("--model", default="gemini-pro-latest"); ap.add_argument("--only", default=""); ap.add_argument("--out", default="キーワード表.json"); a = ap.parse_args()
key = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip()
if not key: sys.exit("鍵が取れない")
U = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % a.model
HD = {"x-goog-api-key": key, "Content-Type": "application/json"}
EP = json.load(open(os.path.join(SRC, "帳面.json"), encoding="utf-8")); F = json.load(open(os.path.join(SRC, "事実.json"), encoding="utf-8"))
FE = {}
for f in F: FE.setdefault(f["id"], []).append(f)
if a.only: EP = [e for e in EP if e["id"] in a.only.split(",")]
GENERIC = {"学校", "今日", "友達", "友だち", "部活", "先生", "嬉しい", "楽しい", "ユイ", "私", "昨日", "明日", "家", "朝", "夜", "放課後", "授業", "練習", "気持ち", "今年", "去年"}
def ask(p):
    b = {"contents": [{"parts": [{"text": p}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}}
    err = ""
    for i in range(8):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(b).encode(), headers=HD), timeout=300))
            return json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: err = type(e).__name__ + str(e)[:60]; time.sleep(8 + 12 * i if '429' in err else 3 + 4 * i)
    print("失敗", err, flush=True); return None
CACHE = os.path.join(H, "キーワード表_途中.json")
CA = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
def one(e):
    if e["id"] in CA: return CA[e["id"]]      # 前に取れた分は取り直さない（429で落ちた分だけやり直す）
    fs = FE.get(e["id"], [])
    r = ask(f"""中学2年の女の子ユイ（作り物の人物）は、村人（動物の友だち）に下の出来事を話しました。この出来事を「あとから思い出させる手がかり」の表を作ってください。
出来事：{e['dekigoto']}
そのときの気持ち：{e.get('kimochi','')}
短い事実：{json.dumps([f['jijitsu'] for f in fs], ensure_ascii=False)}

出力するもの：
- keywords：この出来事の芯になる語を3〜6個。固有名詞・物・場所・行事など。2〜8字。出来事の文に出てくる形のまま。
- iikae：ユイが後日、別の日に言いそうな「言いかえ・連想の語句」を8〜14個。ユイが今日の出来事を話す一言の中に、そのまま入りそうな短い語句（2〜10字・活用しない形・文にしない）。この出来事そのものを言わずに、感覚・場面・季節・関連する物・口ぐせ・言いかえで、あとから思い出させる言葉。「学校」「今日」「友達」「先生」「部活」「嬉しい」のような、どの出来事にも出る一般的な語は入れない。
- e：絵にするなら何の絵か、1行（40字以内。具体的な物・場面・動物・風景）。会話だけで絵にならない・抽象的なら空文字 ""。
JSONだけ：{{"keywords":["..."],"iikae":["..."],"e":"..."}}""")
    if not r: return None
    cl = lambda L: [w.strip() for w in dict.fromkeys(L or []) if isinstance(w, str) and len(w.strip()) >= 2 and w.strip() not in GENERIC]
    res = {"id": e["id"], "hi": e["hi"], "keywords": cl(r.get("keywords")), "iikae": cl(r.get("iikae")), "fids": [f["fid"] for f in fs], "e": str(r.get("e", "")).strip()}
    if res["keywords"] and res["fids"]: CA[e["id"]] = res; json.dump(CA, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    return res
with cf.ThreadPoolExecutor(3) as ex: R = list(ex.map(one, EP))
ok = [r for r in R if r and r["keywords"] and r["fids"]]
if len(ok) < len(EP) * 0.95 and not a.only: a.out = a.out + ".途中"; print("取れた件数が足りない→本物の表は書き換えない", len(ok), "/", len(EP))
json.dump({"版": 1, "説明": "出来事1件1行。keywords＝芯の語／iikae＝ユイが後で言いそうな言いかえ・連想の語／fids＝その出来事の思い出の番号／e＝絵の説明（空は絵にしない）。作り方＝作る_キーワード表.py（%s）" % a.model, "件": ok},
          open(os.path.join(H, a.out), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("出来事", len(EP), "表に入った", len(ok), "／絵あり", sum(1 for r in ok if r["e"]), "／言いかえ平均", round(sum(len(r["iikae"]) for r in ok) / max(1, len(ok)), 1))
