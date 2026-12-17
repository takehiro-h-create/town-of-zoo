# 頼み23：覚えてる試験を1つのAIで測る（1往復目）。A・B は係と同じ探し方、C は試験専用の組を思い出3行として直に渡す（本番の思い出には入れない）。
# ○＝思い出にある事（kotae）を口にした（C は前の方 kotae）。×＝作り話（思い出に無い数字を言った）。日付の数字違いも×。
import os, sys, json, shutil, tempfile, re, random
H = os.path.dirname(os.path.abspath(__file__)); SB = tempfile.mkdtemp(prefix="oboe_")
for f in os.listdir(H):
    if f.startswith(("思い出.json", "思い出_まとめ.json", "キーワード表.json", "思い出_埋め込み")): shutil.copy(os.path.join(H, f), SB)
os.environ["KAKARI_DATA"] = SB; os.environ["KAKARI_SOTO"] = "0"; os.environ["KAKARI_KAKANAI"] = "1"
model, label = sys.argv[1], sys.argv[2]; sys.argv = ["kakari.py", model]; sys.path.insert(0, H)
if label == "素":
    os.environ["KAKARI_KWGYOU"] = os.environ.get("KAKARI_KWGYOU", "1")
import kakari, omoide_fmt
kakari._ready()
X = json.load(open(os.path.join(H, "覚えてる試験.json"), encoding="utf-8")); KYOU = "2026-12-21"; out = []; rnd = random.Random(1)
D = json.load(open(os.path.join(SB, "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]
for x in X:
    if os.environ.get("C_MUSUBI") == "1" and x["jiku"] != "C": continue
    if x["jiku"] == "C":
        f = rnd.choice(D); mem = [dict(fid="c_ima", date="2026-12-10", text=x["ima"] + ("前は%sが好きだった。" % x["kotae"] if os.environ.get("C_MUSUBI") == "1" else "")), dict(fid=f["fid"], date=f["date"], text=f["text"]), dict(fid="c_mae", date="2026-09-20", text=x["mae"])]
    else: mem = kakari._sagasu(x["mura"], x["toi"], KYOU)
    a = kakari._iu(x["mura"], x["toi"], KYOU, mem)
    mt = " ".join(m["text"] for m in mem) + x["toi"]
    tsukuri = bool(set(re.findall(r"\d+", a)) - set(re.findall(r"\d+", mt)))
    maru = x["kotae"] in a and not tsukuri
    out.append(dict(x, henji=a, omoide=[m["text"] for m in mem], hitta=any(x["kotae"] in m["text"] for m in mem), maru=maru, tsukuri=tsukuri))
res = {}
for j in "ABC":
    r = [o for o in out if o["jiku"] == j]; res[j] = dict(n=len(r), maru=sum(o["maru"] for o in r), tsukuri=sum(o["tsukuri"] for o in r), hitta=sum(o["hitta"] for o in r))
print("まとめ覚えてる", label, json.dumps(res, ensure_ascii=False))
json.dump(out, open(os.path.join(H, "測定_覚えてる_%s.json" % label), "w", encoding="utf-8"), ensure_ascii=False, indent=1); shutil.rmtree(SB)
