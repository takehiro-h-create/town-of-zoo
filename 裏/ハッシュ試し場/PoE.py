# ① Product of Experts：段ごと(細かい段・日の段・ハッシュの段)に「どの日か」の確率を出させ、平均でなく掛け算(=対数の足し算)で合わせる
#   ε=どの専門家も0%と言い切らない下限(誤ったゼロで正解を消さない)。温度とεは学ぶ810問で決め、試験129は見せない
import json, itertools
exec(open("多解像度_学習.py", encoding="utf-8").read().split("tot = collections.Counter()")[0])
L = [x for x in json.load(open("学び問い.json", encoding="utf-8")) if EVD[x["ev"]] <= KYOU]
T = [(x["ev"], feats(x["toi"])[1]) for x in L]
def dist(v):
    v = np.array(v, float); v = v - v.max(); p = np.exp(v); return p / p.sum()
def experts(X, tf, td, th):
    ids = list(X); F = np.array([X[i] for i in ids])
    rf = 1 / F[:, 0] - 1; pf = dist(-rf / tf)              # 細かい段：順位から
    pd = dist(F[:, 4] / td)                                 # 日の段：近さから
    ph = F[:, 5] + 1e-9; ph = ph / ph.sum() if ph.sum() > 1e-6 else np.ones(len(ids)) / len(ids)
    ph = ph ** (1 / th); ph /= ph.sum()                     # ハッシュの段：珍しい組の重み
    return ids, pf, pd, ph
def rank_of(X, how, tf, td, th, eps):
    ids, pf, pd, ph = experts(X, tf, td, th); n = len(ids)
    if how == "平均": s = (pf + pd + ph) / 3
    else: s = sum(np.log(p * (1 - eps) + eps / n) for p in (pf, pd, ph))
    return [ids[j] for j in np.argsort(-s)]
def score(data, how, *a):
    c = collections.Counter()
    for item in data:
        want, X = item[-2], item[-1]
        if want not in X: continue
        o = rank_of(X, how, *a); c[1] += want == o[0]; c[3] += want in o[:3]
    return c
grid = list(itertools.product((1, 3, 10), (0.01, 0.03, 0.1), (0.5, 1, 2), (0.0, 0.1, 0.3)))
Tl = [(w, X) for w, X in T]
for how in ("平均", "積"):
    best = max(grid, key=lambda g: (lambda c: c[1] + c[3] * 0.5)(score(Tl, how, *g)))
    c = collections.Counter(); 
    for q, want, fine, X in D:
        if want in X:
            o = rank_of(X, how, *best); c[(q["set"], 1)] += want == o[0]; c[(q["set"], 3)] += want in o[:3]
    print("%s の合わせ方（温度など%s）→ 試験 %d/%d 人 %d/%d" % (how, best, c[("試験", 1)], c[("試験", 3)], c[("人", 1)], c[("人", 3)]))
base = collections.Counter()
for q, want, fine, X in D: base[(q["set"], 1)] += want in fine[:1]; base[(q["set"], 3)] += want in fine[:3]
print("今の村 → 試験 %d/%d 人 %d/%d ／ 学習2(ロジスティック)は 試験83/96 人19/21" % (base[("試験", 1)], base[("試験", 3)], base[("人", 1)], base[("人", 3)]))
