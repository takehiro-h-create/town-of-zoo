# 実験：小さいAI（Mac内）の中身で「一言」と「思い出」の近さを測る。使い方: python 試す_埋め込み.py モデル
import sys, json, os, numpy as np, mlx.core as mx
from mlx_lm import load
H = os.path.dirname(os.path.abspath(__file__))
m, t = load(sys.argv[1]); inner = getattr(m, "language_model", m)
mem = json.load(open(os.path.join(H, "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]
T = [x for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")) if x["shu"] in ("選ぶ", "思い出す")]
def emb(s, mode):
    if mode == "mean":
        h = inner.model(mx.array([t.encode(s)]))[0]; v = h.mean(axis=0)
    else:
        h = inner.model(mx.array([t.encode(s)]))[0]; v = h[-1]
    return np.array(v.astype(mx.float32))
def norm(M): M = M - M.mean(0, keepdims=True); return M / np.linalg.norm(M, axis=1, keepdims=True)
def run(name, qf, df, mode):
    D = np.stack([emb(df(x), mode) for x in mem]); Q = np.stack([emb(qf(x["toi"]), mode) for x in T])
    mu = D.mean(0); D = D - mu; Q = Q - mu
    D /= np.linalg.norm(D, axis=1, keepdims=True); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
    S = Q @ D.T; res = {}
    for shu in ("思い出す", "選ぶ"):
        h1 = h3 = n = 0
        for i, x in enumerate(T):
            if x["shu"] != shu: continue
            top = np.argsort(-S[i])[:3]; n += 1
            ok = lambda j: (mem[j]["fid"] == x["fid"]) if x["fid"] else any(k in mem[j]["text"] for k in x["kotae_event"])
            h1 += ok(top[0]); h3 += any(ok(j) for j in top)
        res[shu] = (h1, h3, n)
    print(name, res, flush=True)
for mode in ("mean", "last"):
    run("%s 素直" % mode, lambda s: s, lambda x: x["text"], mode)
    run("%s 指示つき" % mode, lambda s: "ユイの一言：「%s」\nこの一言から思い出される、ユイが前に話した事は、" % s, lambda x: "ユイが前に話した事：「%s」" % x["text"], mode)
    run("%s 指示つき+出来事" % mode, lambda s: "ユイの一言：「%s」\nこの一言から思い出される、ユイが前に話した事は、" % s, lambda x: "ユイが前に話した事：「%s」\n（元の話：%s）" % (x["text"], x["ev"]), mode)
