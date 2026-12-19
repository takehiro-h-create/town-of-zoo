# 学習2(ロジスティック 83/96/102)の答えを出発点にして、表のマスだけを小さく微分で補正する
exec(open("多解像度_微分.py", encoding="utf-8").read().split('print("学ぶ問い"')[0])
rows = [(x, 1 if i == w_ else 0) for w_, ids, Z, H in TR for i, x in zip(ids, Z)]
sc0, w0 = fit(rows, lam=0.3, it=800)
base = {}
def s0(Z): return np.array([sc0(z) for z in Z])
def run(ep, lr, lam_h):
    h = collections.defaultdict(float)
    for e in range(ep):
        for want, ids, Z, H in TR:
            s = s0(Z) + np.array([sum(h[b] for b in hb) for hb in H])
            p = np.exp(s - s.max()); p /= p.sum(); g = p.copy(); g[ids.index(want)] -= 1
            for gi, hb in zip(g, H):
                for b in hb: h[b] -= lr * (gi + lam_h * h[b])
    c = collections.Counter()
    for q, want, fine, ids, Z, H in TE:
        s = s0(Z) + np.array([sum(h.get(b, 0) for b in hb) for hb in H]); o = [ids[j] for j in np.argsort(-s)]
        for k in (1, 3, 10): c[(q["set"], k)] += want in o[:k]
    return " ".join("%s %s" % (s, "/".join(str(c[(s, k)]) for k in (1, 3, 10))) for s in ("試験", "人"))
print("出発点(学習2) ", run(0, 0, 0))
for ep, lr, lam in [(2, .01, .1), (4, .01, .1), (2, .03, .1), (4, .005, .05), (8, .005, .3)]:
    print("補正 %d周 lr%g 縛り%g " % (ep, lr, lam), run(ep, lr, lam))
