# 作者15:50『過学習を恐れてはいけない』→縛りを弱め、材料を全部入れ、表のマスを強く書き換える
# A: 作った問い1620問(普通＋話し言葉)で学ぶ→試験129問（見せない）
# B: 使った分を覚える＝試験129問を5つに分け、4つを『村で話された一言』として覚え込ませ、残り1つで測る(同じ人の次の一言)。作った問いも混ぜる
import json, random
exec(open("多解像度_微分.py", encoding="utf-8").read().split('print("学ぶ問い"')[0])
L2 = [x for x in json.load(open("学び問い_話し言葉.json", encoding="utf-8")) if EVD[x["ev"]] <= KYOU]
for x in L2:
    X = feats(x["toi"])[1]
    if x["ev"] in X: TR.append((x["ev"], *pack(x["toi"], X)))
def learn(data, ep, lr, lam_w, lam_h, W=None):
    w = np.zeros(allZ.shape[1]); h = collections.defaultdict(float)
    for e in range(ep):
        for k, (want, ids, Z, H) in enumerate(data):
            wt = 1.0 if W is None else W[k]
            Zn = (Z - mu) / sd; s = Zn @ w + np.array([sum(h[b] for b in hb) for hb in H])
            p = np.exp(s - s.max()); p /= p.sum(); g = wt * p; g[ids.index(want)] -= wt
            w -= lr * (Zn.T @ g + lam_w * w)
            for gi, hb in zip(g, H):
                for b in hb: h[b] -= lr * (gi + lam_h * h[b])
    return w, h
def meas(w, h, items):
    c = collections.Counter()
    for q, want, fine, ids, Z, H in items:
        s = ((Z - mu) / sd) @ w + np.array([sum(h.get(b, 0) for b in hb) for hb in H]); o = [ids[j] for j in np.argsort(-s)]
        for k in (1, 3, 10): c[(q["set"], k)] += want in o[:k]
    return c
fmt = lambda c, r=1: " ".join("%s %s" % (s, "/".join("%.1f" % (c[(s, k)] / r) for k in (1, 3, 10))) for s in ("試験", "人"))
print("学ぶ作った問い", len(TR), "／今の村 試験 81/95/101 人 19/20/21")
for ep, lr in [(3, .05), (10, .05), (20, .1)]:
    w, h = learn(TR, ep, lr, 0, 0); print("A 作った1620問・縛りなし %2d周 lr%g:" % (ep, lr), fmt(meas(w, h, TE)))
TEr = [(q, want, fine, ids, Z, H) for q, want, fine, ids, Z, H in TE]
for ep in (5, 15):
    tot = collections.Counter()
    for seed in range(3):
        idx = list(range(len(TEr))); random.Random(seed).shuffle(idx)
        for k in range(5):
            te = set(idx[k::5]); used = [(want, ids, Z, H) for j, (q, want, fine, ids, Z, H) in enumerate(TEr) if j not in te]
            data = used * 4 + TR; Wt = [1.0] * (len(used) * 4) + [0.25] * len(TR)        # 使った一言を重く(GPT案 本物1.0/作り物0.25)
            w, h = learn(data, ep, .05, 0, 0, Wt); tot += meas(w, h, [TEr[j] for j in te])
    print("B 使った一言を覚え込む %2d周（同じ人の次の一言で測る・3回平均）:" % ep, fmt(tot, 3))
