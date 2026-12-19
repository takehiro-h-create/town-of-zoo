# ③ Fast Weights：ゆっくり育つ記憶(遅い重み＝適応型連想ハッシュ)とは別に、会話の最中にすぐ書き換わり、すぐ薄れる記憶(速い重み)を持つ
#   測り方：30日を順に話す。各日あだ名入りの一言を1回使う→すぐ別の言い方で聞く(直後)。全部話し終えてから、もう一度別の言い方で聞く(あとで)
src = open("あだ名_適応.py", encoding="utf-8").read(); exec(src[:src.index("LV = {0")])
MODE = True; LV = {0: 0.3, 1: 1.0, 2: 1.0}
TEp = [(q, want, *prep(q["toi"])) for q, want, fine, X in D]
def addv(R, ids2, cs):
    ks = R.keys(cs)
    def eff(k, d):
        w = R.W.get(k)
        if not w: return 0.0
        v = w.get(d, 0)
        if len(w) > 1:
            a = np.array(list(w.values())); v = max(v - (a.mean() + a.std()), 0) if v > 0 else v
        return v * LV[k[0]]
    return np.array([sum(eff(k, d) for k in ks) for d in ids2]) / max(1, len(ks)) * 10
def cands(mems, ids, Z, cs):
    ex = set()
    for R in mems:
        for k in R.keys(cs):
            if k in R.W: ex |= {d for d, v in R.W[k].items() if v > 0.05}
    ids2 = list(ids) + [d for d in ex if d not in ids]; z0 = Z.min(0)
    Z2 = np.vstack([Z] + [z0[None]] * (len(ids2) - len(ids))) if len(ids2) > len(ids) else Z
    return ids2, Z2
def score(S, F, ids, Z, cs, ls, lf):
    mems = [S] + ([F] if F else []); ids2, Z2 = cands(mems, ids, Z, cs)
    s = np.array([sc0(z) for z in Z2]) + ls * addv(S, ids2, cs)
    if F: s = s + lf * addv(F, ids2, cs)
    return ids2, s
def learn(S, F, x, ls, lf, lrs, lrf, gf):
    want, ids, Z, cs = x; ids2, s = score(S, F, ids, Z, cs, ls, lf)
    if want not in ids2: ids2 = ids2 + [want]; s = np.append(s, s.min())
    p = np.exp(s - s.max()); p /= p.sum(); g = p; g[ids2.index(want)] -= 1
    for R, lr in ((S, lrs), (F, lrf)):
        if R is None or lr == 0: continue
        for k in R.keys(cs):
            for gi, d in zip(g, ids2):
                if abs(gi) > 1e-3: R.W[k][d] -= lr * gi
    if F:
        for k in list(F.W):
            for d in list(F.W[k]): F.W[k][d] *= gf          # 速い重みは1回話すごとに全部薄れる
def hit(S, F, x, ls, lf):
    want, ids, Z, cs = x; ids2, s = score(S, F, ids, Z, cs, ls, lf); o = [ids2[j] for j in np.argsort(-s)]
    return want == o[0], want in o[:3]
def run(ls, lf, lrs, lrf, gf, fast):
    c = collections.Counter(); n = 0; t = collections.Counter()
    for rot in range(4):
        S = Rensou(); F = Rensou() if fast else None
        order = list(range(len(PA)))
        for di in order:
            d = PA[di]; learn(S, F, d[rot], ls, lf, lrs, lrf, gf)
            a1, a3 = hit(S, F, d[(rot + 1) % 4], ls, lf); c["直後1"] += a1; c["直後3"] += a3; n += 1
        for di in order:
            a1, a3 = hit(S, F, PA[di][(rot + 1) % 4], ls, lf); c["あと1"] += a1; c["あと3"] += a3
        for q, want, ids, Z, cs in TEp:
            a1, a3 = hit(S, F, (want, ids, Z, cs), ls, lf); t[(q["set"], 1)] += a1; t[(q["set"], 3)] += a3
    return "直後 上位1 %d%%・上位3 %d%% ｜ あとで %d%%・%d%% ｜ ふつうの試験(4回平均) %.0f/%.0f 人 %.0f/%.0f" % (
        100*c["直後1"]/n, 100*c["直後3"]/n, 100*c["あと1"]/n, 100*c["あと3"]/n, t[("試験",1)]/4, t[("試験",3)]/4, t[("人",1)]/4, t[("人",3)]/4)
print("1回も覚えない                ", run(0, 0, 0, 0, 1, False))
print("遅い重みだけ(強さ5)          ", run(5, 0, 1, 0, 1, False))
for lf, lrf, gf in ((5, 3, 0.7), (10, 3, 0.5), (5, 3, 0.9)):
    print("遅い(強さ5)＋速い(強さ%d・学ぶ%d・薄れ%.1f)" % (lf, lrf, gf), run(5, lf, 1, lrf, gf, True))
