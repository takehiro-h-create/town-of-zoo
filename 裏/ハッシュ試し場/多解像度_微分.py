# 作者15:43『微分して補正できる？』→ハッシュ表の1マスごと(2文字の組ごと)に重みを持たせ、外れた量を微分してマスの値を直す(Instant-NGPと同じ：表の中身を勾配で学ぶ)
# 点 = 段の重み・段の点 ＋ Σ 問いと日に共通する2文字の組のマスの値。候補の中で正解の日の確率を上げるよう勾配降下(softmax交差エントロピー)
# 学ぶのは別に作った810問だけ。試験129問は見せない
import json
exec(open("多解像度_学習.py", encoding="utf-8").read().split("tot = collections.Counter()")[0])
DB = {i: bi("".join(TXT[i])) for i in OK}
L = [x for x in json.load(open("学び問い.json", encoding="utf-8")) if EVD[x["ev"]] <= KYOU]
def pack(toi, X):
    ids = list(X); Z = np.array([X[i] for i in ids]); qb = bi(toi)
    H = [[b for b in qb & DB[i] if b in HT] for i in ids]
    return ids, Z, H
TR = []
for x in L:
    X = feats(x["toi"])[1]
    if x["ev"] in X: TR.append((x["ev"], *pack(x["toi"], X)))
TE = [(q, want, fine, *pack(q["toi"], X)) for q, want, fine, X in D]
allZ = np.vstack([Z for _, _, Z, _ in TR]); mu, sd = allZ.mean(0), allZ.std(0) + 1e-6
def train(ep, use_h=True, lam_h=0.01, lr=0.05):
    w = np.zeros(allZ.shape[1]); h = collections.defaultdict(float)
    for e in range(ep):
        for want, ids, Z, H in TR:
            Zn = (Z - mu) / sd; s = Zn @ w + (np.array([sum(h[b] for b in hb) for hb in H]) if use_h else 0)
            p = np.exp(s - s.max()); p /= p.sum(); g = p.copy(); g[ids.index(want)] -= 1     # 点を微分した量（外れの向き）
            w -= lr * (Zn.T @ g + 1e-3 * w)
            if use_h:
                for gi, hb in zip(g, H):
                    for b in hb: h[b] -= lr * (gi + lam_h * h[b])                        # 表のマスを直す
    return w, h
def test(w, h, use_h=True):
    c = collections.Counter()
    for q, want, fine, ids, Z, H in TE:
        s = ((Z - mu) / sd) @ w + (np.array([sum(h.get(b, 0) for b in hb) for hb in H]) if use_h else 0)
        o = [ids[j] for j in np.argsort(-s)]
        for k in (1, 3, 10): c[(q["set"], k)] += want in o[:k]
    return " ".join("%s %s" % (s, "/".join(str(c[(s, k)]) for k in (1, 3, 10))) for s in ("試験", "人"))
print("学ぶ問い", len(TR))
print("今の村                  試験 81/95/101 人 19/20/21")
w, h = train(5, use_h=False); print("段の重みだけ微分で学ぶ  ", test(w, h, False))
for ep in (3, 6, 12):
    w, h = train(ep); print("＋表のマスも微分で直す %2d周 " % ep, test(w, h), " 直したマス", sum(1 for v in h.values() if abs(v) > 1e-3))
big = sorted(h.items(), key=lambda x: -abs(x[1]))[:12]; print("大きく直したマス:", " ".join("%s%+.2f" % kv for kv in big))
