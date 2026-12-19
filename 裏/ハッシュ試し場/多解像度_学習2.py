# 学ぶ材料を試験と別の810問にして、試験129問は一度も見せずに測る
import json
exec(open("多解像度_学習.py", encoding="utf-8").read().split("tot = collections.Counter()")[0])
L = [x for x in json.load(open("学び問い.json", encoding="utf-8")) if EVD[x["ev"]] <= KYOU]
T = [(x["ev"], feats(x["toi"])[1]) for x in L]
print("学ぶ問い", len(T), "／候補に正解が残った", sum(w in X for w, X in T))
rows = [(x, 1 if i == w else 0) for w, X in T for i, x in X.items()]
for lam in (0.3, 3.0):
    sc, w = fit(rows, lam=lam, it=800); tot = collections.Counter(); base = collections.Counter()
    for q, want, fine, X in D:
        o = sorted(X, key=lambda i: -sc(X[i]))
        for k in (1, 3, 10): tot[(q["set"], k)] += want in o[:k]; base[(q["set"], k)] += want in fine[:k]
    for s in ("試験", "人"):
        print("λ%g %s 今の村 %s → 弾かない＋学ぶ(810問で) %s" % (lam, s, "/".join(str(base[(s, k)]) for k in (1, 3, 10)), "/".join(str(tot[(s, k)]) for k in (1, 3, 10))))
    print("  重み:", ", ".join("%s %+.2f" % (n, v) for n, v in zip(na, w)))
