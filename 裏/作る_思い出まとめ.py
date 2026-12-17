# 頼み6：同じ出来事が別々の行に割れている思い出を1行にまとめる（大きいAI Gemini の整理の仕事）。
# 渡すのは作り物のユイの出来事と短い事実だけ（固定試験の一言は渡さない・本名も入らない）。鍵は中で読むだけで表示しない。
# 作る物：思い出_まとめ.json（まとめ行 id・fids・text）。思い出.json 自体は触らない（番号 fid で試験を数えているため）。まとめる前の控え＝思い出_まとめ前の控え.json
# 使い方: python3 作る_思い出まとめ.py [--model gemini-flash-latest]
import json, os, sys, subprocess, urllib.request, time, argparse, concurrent.futures as cf
import omoide_kw as K
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--model", default="gemini-flash-latest"); a = ap.parse_args()
key = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip()
if not key: sys.exit("鍵が取れない")
U = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % a.model
HD = {"x-goog-api-key": key, "Content-Type": "application/json"}
M = K._memory(); T = K.load(); EV = {e["id"]: e for e in T["件"]}
def ask(p):
    b = {"contents": [{"parts": [{"text": p}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
    err = ""
    for i in range(8):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(b).encode(), headers=HD), timeout=300))
            return json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: err = type(e).__name__ + str(e)[:60]; time.sleep(8 + 12 * i if "429" in err else 3 + 4 * i)
    print("失敗", err, flush=True); return None
CACHE = os.path.join(H, "思い出_まとめ_途中.json"); CA = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
# ① どの出来事が同じ出来事か（別の日に別の話として出た同じ事）
if "同じ" not in CA:
    L = "\n".join("%s｜%s｜%s" % (e["id"], e["hi"], M[e["fids"][0]]["ev"]) for e in T["件"] if e["fids"] and e["fids"][0] in M)
    r = ask("中学2年の女の子ユイ（作り物の人物）が、動物の友だちに話した出来事の一覧です（id｜話した日｜出来事）。\n"
            "別の日に別の話として出ているが、実は『同じ一つの出来事』（同じ日の同じ場面・同じ物事の続きや言い直し）になっている組を探してください。"
            "似たテーマというだけ（同じ人と何度も遊んだ、同じ部活の練習が続いた 等）は同じ出来事ではありません。確実な組だけ。\n"
            "JSONだけ：{\"組\":[[\"id\",\"id\"],...]}\n" + L)
    if r: CA["同じ"] = r.get("組", []); json.dump(CA, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
same = CA.get("同じ", [])
parent = {i: i for i in EV}
def f(x):
    while parent[x] != x: x = parent[x]
    return x
for g in same:
    g = [i for i in g if i in EV]
    for i in g[1:]: parent[f(i)] = f(g[0])
groups = {}
for i in EV: groups.setdefault(f(i), []).append(i)
def one(item):
    root, ids = item
    if root in CA: return root, CA[root]
    fs = [M[fid] for i in ids for fid in EV[i]["fids"] if fid in M]
    r = ask("中学2年の女の子ユイ（作り物の人物）が動物の友だち（村人）に話した出来事です。これを、あとから思い出させるための『思い出の行』1行にまとめてください。\n"
            "出来事の文：" + json.dumps([M[EV[i]["fids"][0]]["ev"] for i in ids if EV[i]["fids"] and EV[i]["fids"][0] in M], ensure_ascii=False) + "\n"
            "短い事実（別々の行に割れている）：" + json.dumps([m["text"] for m in fs], ensure_ascii=False) + "\n"
            "決まり：①全部の事実の、固有名詞・物・場所・数字・人名を1つも落とさない。②1〜2文・100字以内・主語はユイか、その人（三人称。『私』は使わない）。"
            "③村人（動物）を指す『猫』『アオ』などはアオちゃんの名前にそろえる（村人はアオちゃん（猫）・タイガー・ゼブラの3人）。"
            "④年月日は元の文の書き方のまま（例 2024年12月25日）・勝手に相対表現（去年・2年前）にしない・元に無い日付は作らない。"
            "⑤感想や元に無い事を足さない。\nJSONだけ：{\"text\":\"...\"}")
    if not r or not isinstance(r.get("text"), str) or len(r["text"]) < 8: return root, None
    CA[root] = r["text"].strip(); json.dump(CA, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False); return root, CA[root]
with cf.ThreadPoolExecutor(3) as ex: R = dict(ex.map(one, groups.items()))
out = []
for root, ids in groups.items():
    fids = [fid for i in ids for fid in EV[i]["fids"] if fid in M]
    if R.get(root): out.append(dict(id=root, ids=ids, fids=fids, text=R[root]))
if len(out) < len(groups): sys.exit("まとめられなかった組あり %d/%d → 本物は書かない（もう一度走らせると続きから）" % (len(out), len(groups)))
json.dump({"版": 1, "説明": "同じ出来事の思い出を1行にしたもの。fids＝まとめた元の番号（思い出.json）。年月日は元の書き方のまま。実際の入力へは omoide_fmt が今日から数えた言い方に直して入れる", "件": out},
          open(os.path.join(H, "思い出_まとめ.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("元の行", sum(len(EV[i]["fids"]) for i in EV), "→ まとめ行", len(out), "／同じ出来事として束ねた組", sum(1 for v in groups.values() if len(v) > 1), "／出来事", len(EV))
