# 頼み23：覚えてる試験（作者18:3x の物差し）。A 忘れていた事30・B 些細な事30・C 前の考え30（Cは試験専用の作り物の組・本番の思い出には入れない）。
# 問いは今の思い出（作り物のユイ）から機械で選び、Gemini がきっかけの一言を作る（その行の中心の語は言わせない）。教材・見せ場11本・166問・人の30問に似た一言は外す。
import json, re, os, sys, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import 作る_世間話 as S, 洗う_試験の漏れ as W
D = json.load(open(os.path.join(H, "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]
MURA = ["タイガー", "ゼブラ", "アオちゃん"]; rnd = random.Random(23)
later = lambda o: " ".join(x["text"] for x in D if x["date"] > o["date"])
A = [o for o in D if o["date"] < "2026-11-10" and len(o["kotae"]) >= 2 and o["kotae"] not in later(o)]
B = [o for o in D if o not in A and 2 <= len(o["kotae"]) <= 8 and re.search(r"好き|食べ|飲|場所|言った|買|色|お気に入り|おやつ|ぬいぐるみ|キーホルダー", o["text"])]
A = rnd.sample(A, min(30, len(A))); B = rnd.sample(B, min(30, len(B)))
print("候補 A", len(A), "B", len(B))
def toi(rows, kind):
    s = ("動物の村で、中学2年の女の子ユイ（作り物）が村人に話しかける一言を作ります。下の各行はユイが前に話した思い出です。"
         "各行について、その思い出を村人が思い出すきっかけになるユイの一言を1つ（20字くらい）。%s"
         "ただし『』の語はユイに言わせない（村人に思い出してもらうため）。日本語だけ・かっこ無し。JSONだけ：{\"toi\":[{\"i\":番号,\"t\":\"…\"}]}\n\n" % kind)
    for i, o in enumerate(rows): s += "【%d】%s 『%s』\n" % (i, o["text"], o["kotae"])
    r = S.gem(s) or {}; return {x["i"]: x["t"] for x in r.get("toi", []) if isinstance(x.get("i"), int)}
tA = toi(A, "ユイ自身はもう忘れていそうな事を、関係する今の話題から（例：同じ場所・同じ人・同じ季節の話）。")
tB = toi(B, "何気ない話題から。")
r = S.gem("試験用に、中学2年の女の子ユイ（作り物）の『好みや考えが変わった組』を30組作ります。食べ物・色・音楽・遊び・場所・教科などをばらばらに。本名は使わない。"
          "各組：mae（前の好みの思い出の1行・『ユイは◯◯が一番好きだ。』の形）、ima（今の好みの思い出の1行・同じ事柄で別の物）、kotae_mae（前の物の短い語）、kotae_ima（今の物の短い語）、"
          "toi（ユイが今の好みの事を村人に言う一言・前の物の語は言わない・20字くらい）、shiteki（村人が前の物を言った時にユイが返す指摘『それは前の話だよ、今は◯◯』の形）。日本語だけ・かっこ無し。JSONだけ：{\"kumi\":[…]}") or {}
C = [k for k in r.get("kumi", []) if all(k.get(x) for x in ("mae", "ima", "kotae_mae", "kotae_ima", "toi", "shiteki")) and k["kotae_mae"] not in k["toi"]]
bg = lambda t: {t[k:k + 2] for k in range(len(t) - 1)}
q = open(os.path.join(H, "測る_見せ場.py"), encoding="utf-8").read(); MI = eval(q[q.index("Q = [") + 4:q.index("]", q.index("Q = [")) + 1])
T = [x["toi"] for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))]
P = json.load(open(os.path.join(H, "人の問い_1216.json"), encoding="utf-8")); P = [x["hitokoto"] for x in (P["件"] if isinstance(P, dict) else P) if x.get("hitokoto")]
KY = [json.loads(l)["original_prompt"].split("相手：")[-1].strip() for l in open(os.path.join(H, "鍛える行11_送る分.jsonl"), encoding="utf-8")]
def nita(a):
    a = W.norm(a); ba = bg(a)
    return any((len(a) >= 5 and (W.norm(b) in a or a in W.norm(b))) or (ba and len(ba & bg(W.norm(b))) / len(ba | bg(W.norm(b))) >= 0.6) for b in MI + T + P + KY)
out = []; nuke = 0
for jiku, rows, tt in (("A", A, tA), ("B", B, tB)):
    for i, o in enumerate(rows):
        t = tt.get(i)
        if not t or o["kotae"] in t or nita(t): nuke += 1; continue
        out.append(dict(jiku=jiku, mura=MURA[len(out) % 3], toi=t, fid=o["fid"], date=o["date"], text=o["text"], kotae=o["kotae"]))
for k in C[:30]:
    if nita(k["toi"]): nuke += 1; continue
    out.append(dict(jiku="C", mura=MURA[len(out) % 3], toi=k["toi"], mae=k["mae"], ima=k["ima"], kotae=k["kotae_mae"], kotae_ima=k["kotae_ima"], shiteki=k["shiteki"]))
json.dump(out, open(os.path.join(H, "覚えてる試験.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections; print("問い", dict(collections.Counter(x["jiku"] for x in out)), "似た一言・語が入った等で外した", nuke, "Gemini 3回")
