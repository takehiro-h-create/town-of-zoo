# 作者13:20『小さいAIである程度絞って大きいAIに渡したら？』：今の村の探し方で日記を上位N日に絞り→大きいAIがその中から3つ選ぶ（残りは絞った順で後ろに付ける）。
import sys, os, json, re, time, collections, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.argv = [sys.argv[0]]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "比べる_探し方.py")).read().split("W = [")[0])
import os
FUDA=json.load(open("思い出_札.json",encoding="utf-8"))["札"]
EVF={}
for m in M: EVF.setdefault(ev_of[m["fid"]],[]).append(FUDA.get(m["fid"],m["text"]))
MODE=os.environ.get("WATASU","nikki"); THINK=os.environ.get("THINK","")
def shibori(toi, model, N):
    c = ima(toi)[:N]
    kaku = "\n".join("%d) %s" % (j + 1, EV[i] if MODE=="nikki" else " / ".join(EVF[i])) for j, i in enumerate(c))
    p = ("下はユイ（中学2年）の日記の一部です。ユイが村人に言った一言に一番関係する日記を、関係が強い順に3つ、番号だけ「,」で区切って答えてください。\n一言：%s\n\n%s" % (toi, kaku))
    gc = {"temperature": 0}
    if THINK=="0": gc["thinkingConfig"] = {"thinkingBudget": 0}
    if THINK=="low": gc["thinkingConfig"] = {"thinkingLevel": "low"}
    body = json.dumps({"contents": [{"parts": [{"text": p}]}], "generationConfig": gc}).encode()
    t0 = time.time()
    for _ in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s" % (model, GK), body, {"Content-Type": "application/json"}), timeout=30)
            a = json.load(r)["candidates"][0]["content"]["parts"][0]["text"]
            pick = [c[int(x) - 1] for x in re.findall(r"\d+", a) if 0 < int(x) <= len(c)]
            o = []
            for i in pick + c:
                if i not in o: o.append(i)
            return o, time.time() - t0
        except Exception as e:
            err = e; time.sleep(2)
    print("失敗", model, toi, err); return c, time.time() - t0
print("出来事", len(EV), "問い", collections.Counter(q["set"] for q in Q))
print("%-34s %-14s %-12s %s" % ("探し方", "試験 上位1/3/10", "人 上位1/3/10", "1問の時間(中央/最大)"))
def show(name, outs):
    res = collections.defaultdict(collections.Counter); ts = []
    for q, (o, t) in zip(Q, outs):
        ts.append(t); w = ev_of[q["fid"]]
        for k in (1, 3, 10): res[q["set"]][k] += w in o[:k]
    ts.sort(); a, b = res["試験"], res["人"]
    print("%-34s %3d/%3d/%3d    %2d/%2d/%2d     %.2f/%.2f秒" % (name, a[1], a[3], a[10], b[1], b[3], b[10], ts[len(ts)//2], ts[-1]), flush=True)
for model in ["gemini-3.8-flash"]:
    for N in (10,):
        with ThreadPoolExecutor(1) as ex: outs = list(ex.map(lambda q: shibori(q["toi"], model, N), Q))
        show("%s 考え%s 絞る%d日→%s" % (MODE, THINK or "既定", N, model), outs)
