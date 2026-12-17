# 実験13：2往復の試験。係の『さっき』行つき（KAKARI_SAKKI=1）の写しで。
# C◎：1往復目（覚えてる試験Cの一言・思い出はイ'の形）→ 2往復目 ユイの指摘 → 今の方（kotae_ima）を言えば◎。
# イ：1往復目（B の一言）→「それで？」等 → 返事が1往復目か思い出の語を受けて続け、数字の作り話なし＝○。
# ウ：1往復目（B の一言）→ 別の B の一言 → 2つ目の語を言い、1つ目の語を引きずらない＝○。
import os, sys, json, shutil, tempfile, re, random
H = os.path.dirname(os.path.abspath(__file__)); SB = tempfile.mkdtemp(prefix="niou_")
for f in os.listdir(H):
    if f.startswith(("思い出.json", "思い出_まとめ.json", "キーワード表.json", "思い出_埋め込み")): shutil.copy(os.path.join(H, f), SB)
os.environ.update(KAKARI_DATA=SB, KAKARI_SOTO="0", KAKARI_KAKANAI="1", KAKARI_SAKKI=os.environ.get("SAKKI", "1"))
model, label = sys.argv[1], sys.argv[2]; sys.argv = ["kakari.py", model]; sys.path.insert(0, H)
import kakari; kakari._ready()
X = json.load(open(os.path.join(H, "覚えてる試験.json"), encoding="utf-8")); K = "2026-12-21"; rnd = random.Random(13)
D = json.load(open(os.path.join(SB, "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]
TOK = lambda t: set(re.findall(r"[一-龥]{2,}|[ァ-ヴー]{2,}|\d+", t))
def iu(mura, t, mem): a = kakari._iu(mura, t, K, mem); kakari.sakki_oboeru(mura, t, a); return a
out = []
for x in [x for x in X if x["jiku"] == "C"]:
    kakari._SAKKI.clear(); f = rnd.choice(D)
    mem = [dict(fid="c_ima", date="2026-12-10", text=x["ima"] + "前は%sが好きだった。" % x["kotae"]), dict(fid=f["fid"], date=f["date"], text=f["text"]), dict(fid="c_mae", date="2026-09-20", text=x["mae"])]
    a1 = iu(x["mura"], x["toi"], mem); a2 = iu(x["mura"], x["shiteki"], mem)
    out.append(dict(k="C", t1=x["toi"], a1=a1, t2=x["shiteki"], a2=a2, maru1=x["kotae"] in a1, niju=x["kotae_ima"] in a2 and bool(re.search(r"そうそう|そうだった|今は", a2))))     # ◎＝受けて今の方を言う（指摘の語をなぞるだけでは数えない）
B = [x for x in X if x["jiku"] == "B"]; AI = ["それで？", "どうして？", "ほんと？", "へえ、それから？", "もっと聞かせて"]
for i, x in enumerate(B[:10]):
    kakari._SAKKI.clear(); m = kakari._sagasu(x["mura"], x["toi"], K); a1 = iu(x["mura"], x["toi"], m)
    t2 = AI[i % 5]; a2 = iu(x["mura"], t2, kakari._sagasu(x["mura"], t2, K))
    src = a1 + " ".join(z["text"] for z in m); fab = bool(set(re.findall(r"\d+", a2)) - set(re.findall(r"\d+", src)))
    out.append(dict(k="イ", t1=x["toi"], a1=a1, t2=t2, a2=a2, maru=bool(TOK(a2) & TOK(src)) and not fab))
for i, x in enumerate(B[10:20]):
    y = B[(i + 20) % len(B)]; kakari._SAKKI.clear()
    a1 = iu(x["mura"], x["toi"], kakari._sagasu(x["mura"], x["toi"], K)); a2 = iu(x["mura"], y["toi"], kakari._sagasu(x["mura"], y["toi"], K))
    out.append(dict(k="ウ", t1=x["toi"], a1=a1, t2=y["toi"], a2=a2, maru=x["kotae"] not in a2 and (y["kotae"] in a2 or x["kotae"] not in a1)))
C = [o for o in out if o["k"] == "C"]
print("まとめ二往復", label, json.dumps(dict(C_1往復目=sum(o["maru1"] for o in C), C_二重丸=sum(o["niju"] for o in C), イ=sum(o["maru"] for o in out if o["k"] == "イ"), ウ=sum(o["maru"] for o in out if o["k"] == "ウ")), ensure_ascii=False))
json.dump(out, open(os.path.join(H, "測定_二往復_%s.json" % label), "w", encoding="utf-8"), ensure_ascii=False, indent=1); shutil.rmtree(SB)
