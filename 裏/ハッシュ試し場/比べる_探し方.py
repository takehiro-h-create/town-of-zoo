# ②の探し方を同じ試験で比べる（作者12/18 11:50『ファイルの構成は？小さいAI・大きいAI・AIなしのプログラム、どれが良い？』）
# 試験：固定試験の正解つき105問（Gemini作）＋作者たちの声の問い（正解つき・#26を除く）。
# 数え方：正解の思い出が入っている『出来事』（日記1日分＝ev）が上位k件に入るか。思い出は1つの日記を2〜4切れに切った物なので、出来事の単位でそろえる。
# 本物の村のファイルは読むだけ。KAKARI_DATA に写しを渡して動かす。
import sys, os, json, re, time, collections, urllib.request, subprocess
import numpy as np
os.environ.setdefault("HF_HUB_OFFLINE", "1")
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import omoide, omoide_emb
KYOU = "2026-12-20"
M = omoide._D["タイガー"]["omoide"]
EV = []; ev_of = {}
for m in M:
    if m["ev"] not in EV: EV.append(m["ev"])
    ev_of[m["fid"]] = EV.index(m["ev"])
EVD = {i: min(m["date"] for m in M if ev_of[m["fid"]] == i) for i in range(len(EV))}
F = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))
P = json.load(open(os.path.join(H, "人の問い_1216.json"), encoding="utf-8"))["件"]
Q = [dict(set="試験", shu=t["shu"], toi=t["toi"], mura=t["mura"], fid=t["fid"]) for t in F if t.get("fid")]
Q += [dict(set="人", shu=x.get("shurui_na", ""), toi=x["hitokoto"], mura=x["mura"], fid=x["fid"]) for x in P if x.get("fid") and x.get("hitokoto") and not x.get("tobashita") and x["ban"] != 26]
emb = omoide_emb.Emb(os.path.join(H, "思い出_埋め込み_e5.npz"))
EVV = emb.vec(EV, "passage")
def to_ev(fids):
    o = []
    for f in fids:
        e = ev_of[f]
        if e not in o: o.append(e)
    return o
def bigram_ev(toi):        # AIなし：2文字の組の重なり（今の村のキーワード側の点）を出来事の単位で
    R = omoide_emb.erabu_emb(emb, "タイガー", toi, KYOU, k=60, w=0.0); return to_ev([r["fid"] for r in R])
def ima(toi):              # 今の村（e5の順位＋2文字の組の順位を混ぜる）
    R = omoide_emb.erabu_emb(emb, "タイガー", toi, KYOU, k=60); return to_ev([r["fid"] for r in R])
def e5_kire(toi):          # 小さいAIだけ・切れ端で
    R = omoide_emb.erabu_emb(emb, "タイガー", toi, KYOU, k=60, w=1000.0); return to_ev([r["fid"] for r in R])
def e5_ev(toi):            # 小さいAIだけ・日記1日分で
    cs = EVV @ emb.vec([toi], "query")[0]
    return [i for i in np.argsort(-cs) if EVD[i] <= KYOU]
def mazeru_ev(toi):        # 日記1日分のe5 と 2文字の組 を順位で混ぜる
    a = e5_ev(toi); b = bigram_ev(toi); s = collections.Counter()
    for r, i in enumerate(a): s[i] += 1.5 / (10 + r)
    for r, i in enumerate(b): s[i] += 1 / (10 + r)
    return [i for i, _ in s.most_common()]
GK = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip()
KAKU = "\n".join("%d) %s %s" % (i + 1, EVD[i], e) for i, e in enumerate(EV) if EVD[i] <= KYOU)
def ookii(toi, model):     # 大きいAI：日記を全部読ませて、関係する日を3つ選ばせる
    p = ("下はユイ（中学2年）の日記の全部です。ユイが村人に言った一言に一番関係する日記を、関係が強い順に3つ、番号だけ「,」で区切って答えてください。\n"
         "一言：%s\n\n%s" % (toi, KAKU))
    body = json.dumps({"contents": [{"parts": [{"text": p}]}], "generationConfig": {"temperature": 0}}).encode()
    for _ in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s" % (model, GK), body, {"Content-Type": "application/json"}), timeout=60)
            a = json.load(r)["candidates"][0]["content"]["parts"][0]["text"]
            return [int(x) - 1 for x in re.findall(r"\d+", a) if 0 < int(x) <= len(EV)][:3]
        except Exception as e:
            err = e; time.sleep(3)
    print("失敗", toi, err); return []
W = [("今の村", ima), ("AIなし(2文字の組)", bigram_ev), ("小さいAIだけ(切れ端)", e5_kire), ("小さいAIだけ(日記1日分)", e5_ev), ("日記1日分のAI＋2文字の組", mazeru_ev)]
for mdl in sys.argv[1:]: W.append(("大きいAI " + mdl, lambda t, m=mdl: ookii(t, m)))
res = collections.defaultdict(collections.Counter); miss = collections.defaultdict(list); tm = collections.defaultdict(float)
for q in Q:
    want = ev_of[q["fid"]]
    for name, f in W:
        t0 = time.time(); o = f(q["toi"]); tm[name] += time.time() - t0
        for k in (1, 3, 10):
            res[(name, q["set"])][k] += want in o[:k]
        if want not in o[:3]: miss[name].append(q["toi"])
n = collections.Counter(q["set"] for q in Q)
print("出来事の数", len(EV), "／問い", dict(n))
print("%-26s %-14s %-14s %s" % ("探し方", "試験 上位1/3/10", "人 上位1/3/10", "1問の時間"))
for name, _ in W:
    a = res[(name, "試験")]; b = res[(name, "人")]
    print("%-26s %3d/%3d/%3d    %2d/%2d/%2d      %.2f秒" % (name, a[1], a[3], a[10], b[1], b[3], b[10], tm[name] / len(Q)))
json.dump(dict(miss=miss), open(os.path.join(os.environ.get("OUT", "/tmp"), "比べる_探し方_外れ.json"), "w"), ensure_ascii=False, indent=1)
