# 実験2：まず手がかり(2字の重なり＋AIの中身の近さ)で候補を絞り、小さいAIに「この一言に関係する思い出か」を尤度で順位づけさせる
import sys, json, os, math, numpy as np, mlx.core as mx
from mlx_lm import load
import omoide
H = os.path.dirname(os.path.abspath(__file__))
m, t = load(sys.argv[1]); inner = getattr(m, "language_model", m); NC = int(sys.argv[2]) if len(sys.argv) > 2 else 30
mem = json.load(open(os.path.join(H, "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]
T = [x for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")) if x["shu"] in ("選ぶ", "思い出す")]
def vec(s): return np.array(inner.model(mx.array([t.encode(s)]))[0].mean(axis=0).astype(mx.float32))
D = np.stack([vec(x["text"]) for x in mem]); mu = D.mean(0); Dn = (D - mu); Dn /= np.linalg.norm(Dn, axis=1, keepdims=True)
def lp(prefix, cand):
    a = t.encode(prefix); b = t.encode(cand); ids = mx.array([a + b])
    lg = m(ids)[0].astype(mx.float32); lg = lg - mx.logsumexp(lg, axis=-1, keepdims=True)
    tgt = mx.array(b); pos = mx.arange(len(a) - 1, len(a) + len(b) - 1)
    return float(mx.take_along_axis(lg[pos], tgt[:, None], axis=1).sum())
PRE = "ユイが村人に前に話した事のメモ。\nユイの今の一言：「%s」\nこの一言と関係がある、ユイが前に話した事："
base = {i: lp(PRE % "", x["text"]) for i, x in enumerate(mem)}
def cands(q):
    qv = vec(q) - mu; qv /= np.linalg.norm(qv); cs = Dn @ qv
    bg = {x["fid"]: 0.0 for x in mem}
    qb = omoide._bg(q); M, A, B, dfa, dfb, N = omoide._prep("タイガー")
    bs = np.array([sum(math.log(N / dfa[g]) for g in qb & a if dfa[g] <= omoide.MAX_DF) + 0.35 * sum(math.log(N / dfb[g]) for g in (qb & b) - a if dfb[g] <= omoide.MAX_DF * 3) for a, b in zip(A, B)])
    r1 = np.argsort(np.argsort(-cs)); r2 = np.argsort(np.argsort(-bs))
    fus = 1 / (10 + r1) + 1 / (10 + r2) + (bs > 0) * 0.02
    cands.last = (cs, bs); return list(np.argsort(-fus)[:NC])
res = {}; DUMP = []
for x in T:
    C = cands(x["toi"]); ok = lambda j: (mem[j]["fid"] == x["fid"]) if x["fid"] else any(k in mem[j]["text"] for k in x["kotae_event"])
    sc = {j: lp(PRE % x["toi"], mem[j]["text"]) - base[j] for j in C}
    top = sorted(C, key=lambda j: -sc[j])
    cs, bs = cands.last
    DUMP.append(dict(no=x["no"], shu=x["shu"], toi=x["toi"], C=[int(j) for j in C], ok=[bool(ok(j)) for j in C], cs=[float(cs[j]) for j in C], bs=[float(bs[j]) for j in C], pmi=[float(sc[j]) for j in C], tk=sum(ok(j) for j in range(len(mem)))))
    r = res.setdefault(x["shu"], dict(n=0, c=0, p1=0, p3=0, p5=0))
    r["n"] += 1; r["c"] += any(ok(j) for j in C); r["p1"] += ok(top[0]); r["p3"] += any(ok(j) for j in top[:3]); r["p5"] += any(ok(j) for j in top[:5])
print("候補", NC, res, flush=True)

json.dump(DUMP, open(os.path.join(H, "実験_候補の点.json"), "w"), ensure_ascii=False)
