# 連想ハッシュ記憶：1・2・3文字の段ごとに4096マス。1マスが「どの日を指すか」の重みを持つ（Instant-NGPの表の中身＝ここでは日への重み）
# 点＝土台＋Σ(一言のマスが持つその日の重み)。候補＝土台の候補 ∪ 記憶が指す日（弾かない）。外れを微分してマスの中身を書き換え、EDMで少しずつ薄れる
import json, sys
exec(open("あだ名_測る.py", encoding="utf-8").read().split("def run(")[0])
class Rensou:
    def __init__(s, gam=0.999): s.W = collections.defaultdict(lambda: collections.defaultdict(float)); s.gam = gam
    def keys(s, cs): return [(l, c) for l, cc in enumerate(cs) for c in set(cc)]
    def cand(s, ids, Z, cs):
        extra = set(); 
        for k in s.keys(cs): extra |= {d for d, v in s.W[k].items() if v > 0.05}
        ids2 = list(ids) + [d for d in extra if d not in ids]
        z0 = Z.min(0); Z2 = np.vstack([Z] + [z0[None]] * (len(ids2) - len(ids))) if len(ids2) > len(ids) else Z
        return ids2, Z2
    def score(s, ids, Z, cs, lam):
        ids2, Z2 = s.cand(ids, Z, cs); ks = s.keys(cs)
        def eff(k, d):
            w = s.W[k]; v = w.get(d, 0)
            if MODE and len(w) > 1:
                a = np.array(list(w.values())); v = max(v - (a.mean() + a.std()), 0) if v > 0 else v
            return v * (LV[k[0]] if MODE else 1)
        add = np.array([sum(eff(k, d) for k in ks) for d in ids2]) / max(1, len(ks)) * 10
        return ids2, np.array([sc0(z) for z in Z2]) + lam * add
    def learn(s, ids, Z, cs, want, lam, lr):
        ids2, sc = s.score(ids, Z, cs, lam)
        if want not in ids2: ids2 = ids2 + [want]; sc = np.append(sc, sc.min())
        p = np.exp(sc - sc.max()); p /= p.sum(); g = p; g[ids2.index(want)] -= 1
        for k in s.keys(cs):
            for gi, d in zip(g, ids2):
                if abs(gi) > 1e-3: s.W[k][d] = s.W[k][d] - lr * gi
            for d in list(s.W[k]): s.W[k][d] *= s.gam              # EDM：少しずつ薄れる
def run(lam, lr, reps):
    res = collections.Counter(); n = collections.Counter()
    for rot in range(4):
        R = Rensou()
        for k in range(4):
            for d in PA:
                want, ids, Z, cs = d[rot]; ids2, s = R.score(ids, Z, cs, lam); o = [ids2[j] for j in np.argsort(-s)]
                res[(k, 1)] += want == o[0]; res[(k, 3)] += want in o[:3]; n[k] += 1
            if k == 3: break
            for d in PA:
                want, ids, Z, cs = d[[x for x in range(4) if x != rot][k]]
                for _ in range(reps): R.learn(ids, Z, cs, want, lam, lr)
    return "  ".join("%d回: 上位1 %d%%・上位3 %d%%" % (k, 100 * res[(k, 1)] / n[k], 100 * res[(k, 3)] / n[k]) for k in range(4))
LV = {0: 0.3, 1: 1.0, 2: 1.0}
exec(open("あだ名_害.py", encoding="utf-8").read().split("for lam in (1, 3):")[0].split("TEp = ")[1].join(["TEp = ", ""]) if False else "")
TEp = [(q, want, *prep(q["toi"])) for q, want, fine, X in D]
def t129(R, lam):
    c = collections.Counter()
    for q, want, ids, Z, cs in TEp:
        ids2, s_ = R.score(ids, Z, cs, lam); o = [ids2[j] for j in np.argsort(-s_)]
        c[(q["set"], 1)] += want == o[0]; c[(q["set"], 3)] += want in o[:3]
    return "試験 %d/%d 人 %d/%d" % (c[("試験", 1)], c[("試験", 3)], c[("人", 1)], c[("人", 3)])
for MODE in (False, True):
    for lam in (3, 5):
        print("適応しきい＋1文字弱め" if MODE else "そのまま", "強さ%g" % lam, run(lam, 1, 1)); sys.stdout.flush()
        R = Rensou()
        for d in PA:
            for x in d[:3]: R.learn(*x[1:], x[0], lam, 1)
        print("   覚えた後のふつうの試験", t129(R, lam)); sys.stdout.flush()
