# 作者15:41『1段目で弾かれても2段3段と進んでいったら？学習要素を加えたら？』
# ①弾かない：各段の上位10日を全部「候補」に残す（どれか1段に拾われれば最後まで残る）
# ②学ぶ：候補の日ごとに各段の点(順位・近さ)を並べ、どの段をどれだけ信じるかを問いと正解から学ぶ(ロジスティック回帰)
#   試験に答えを見せないため、5つに分けて4つで学び残り1つで測る(5分割)。分け方を変えて5回やり平均
import os, sys, collections, numpy as np, random
exec(open("多解像度.py", encoding="utf-8").read().split("W = [(")[0])
OKS = set(OK)
def feats(toi):
    qv = emb.vec([toi], "query")[0]
    fine = ima(toi); fr = rank(fine)
    dc = EVV @ qv; day = [i for i in np.argsort(-dc) if i in OKS]; dr = rank(day)
    mon = sorted(MV, key=lambda k: -(MV[k] @ qv)); mr = rank(mon)
    hs = collections.Counter()
    for b in bi(toi):
        if b in HT and len(HT[b]) < 40:
            for i in HT[b]: hs[i] += 1 / len(HT[b])
    hr = rank([i for i, _ in hs.most_common()])
    kou = set(fine[:10]) | set(day[:10]) | set(list(hr)[:10])          # ①弾かない：どれかの段の上位10に入れば候補
    X = {}
    for i in kou:
        X[i] = [1/(1+fr.get(i,99)), 1/(1+dr.get(i,99)), 1/(1+hr.get(i,99)), 1/(1+mr[EVD[i][:7]]),
                float(dc[i]), hs.get(i, 0.0), float(i in fine[:3]), float(i in day[:3]), float(i in list(hr)[:3])]
    return fine, X
D = [(q, ev_of[q["fid"]], *feats(q["toi"])) for q in Q]
print("候補に正解の日が残った", sum(w in X for _, w, _, X in D), "/", len(D), "（今の村の上位10に残った", sum(w in f[:10] for _, w, f, _ in D), "）")
def fit(rows, lam=0.3, it=400):
    Xa = np.array([x for x, _ in rows]); ya = np.array([y for _, y in rows]); mu, sd = Xa.mean(0), Xa.std(0) + 1e-6
    Z = (Xa - mu) / sd; w = np.zeros(Z.shape[1]); b = 0.0; pw = (len(ya) - ya.sum()) / max(ya.sum(), 1)
    for _ in range(it):
        p = 1 / (1 + np.exp(-(Z @ w + b))); g = (p - ya) * np.where(ya == 1, pw, 1)
        w -= 0.1 * (Z.T @ g / len(ya) + lam * w / len(ya)); b -= 0.1 * g.mean()
    return lambda x: ((np.array(x) - mu) / sd) @ w + b, w
tot = collections.Counter(); base = collections.Counter(); W = []
for seed in range(5):
    idx = list(range(len(D))); random.Random(seed).shuffle(idx)
    for k in range(5):
        te = set(idx[k::5]); rows = []
        for j, (q, want, fine, X) in enumerate(D):
            if j in te: continue
            for i, x in X.items(): rows.append((x, 1 if i == want else 0))
        sc, w = fit(rows); W.append(w)
        for j in te:
            q, want, fine, X = D[j]; o = sorted(X, key=lambda i: -sc(X[i]))
            for kk in (1, 3, 10): tot[(q["set"], kk)] += want in o[:kk]; base[(q["set"], kk)] += want in fine[:kk]
for s in ("試験", "人"):
    print("%s 今の村 %s → 弾かない＋学ぶ %s" % (s, "/".join("%.0f" % (base[(s, k)] / 5) for k in (1, 3, 10)), "/".join("%.1f" % (tot[(s, k)] / 5) for k in (1, 3, 10))))
na = ["細かい段の順位", "日の段の順位", "ハッシュの順位", "月の順位", "日の近さ", "ハッシュの点", "細かい段の上位3", "日の段の上位3", "ハッシュの上位3"]
print("学んだ重み(平均):", ", ".join("%s %+.2f" % (n, v) for n, v in zip(na, np.mean(W, 0))))
