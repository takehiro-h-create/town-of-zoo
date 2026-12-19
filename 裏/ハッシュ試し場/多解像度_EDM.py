# 作者15:50『過学習を恐れるな』15:51『Exponentially Decaying Maximum は過学習の対策にならないか』
# 村で使われた一言を覚え込む試し（試験129問を5つに分け、4つを『使われた一言』として順に覚え、残り1つ＝同じ人の次の一言で測る）
#  G：微分でマスを直す（上限なし）
#  E：EDM記憶。2文字の組→日 の結びつき M[b][日] を、使われるたび max(M×γ, 1) で更新し、毎回全部 γ 倍に減る。値は0〜1で暴れず、1回きりは薄れ、繰り返しは残る
import json, random
exec(open("多解像度_微分.py", encoding="utf-8").read().split('print("学ぶ問い"')[0])
rows = [(x, 1 if i == w_ else 0) for w_, ids, Z, H in TR for i, x in zip(ids, Z)]
sc0, _ = fit(rows, lam=0.3, it=800)                      # 土台＝学習2（作った810問でロジスティック・試験83/96/102）
TEr = [t for t in TE]
QB = {j: bi(TEr[j][0]["toi"]) for j in range(len(TEr))}
def base_s(Z): return np.array([sc0(z) for z in Z])
def run(kind, lam, gam=0.98, ep=5, lr=0.05):
    tot = collections.Counter()
    for seed in range(3):
        idx = list(range(len(TEr))); random.Random(seed).shuffle(idx)
        for k in range(5):
            te = [j for j in idx if j in set(idx[k::5])]; used = [j for j in idx if j not in set(te)]
            if kind == "G":
                h = collections.defaultdict(float)
                for e in range(ep):
                    for j in used:
                        q, want, fine, ids, Z, H = TEr[j]
                        if want not in ids: continue
                        s = base_s(Z) + np.array([sum(h[b] for b in hb) for hb in H]); p = np.exp(s - s.max()); p /= p.sum(); g = p; g[ids.index(want)] -= 1
                        for gi, hb in zip(g, H):
                            for b in hb: h[b] -= lr * gi
                bonus = lambda ids, H, q: lam * np.array([sum(h.get(b, 0) for b in hb) for hb in H])
            else:
                Mm = collections.defaultdict(float)
                for j in used:                                   # 使われた順に1つずつ
                    for key in list(Mm): Mm[key] *= gam          # 全部が少しずつ薄れる
                    q, want = TEr[j][0], TEr[j][1]
                    for b in QB[j]: Mm[(b, want)] = max(Mm[(b, want)], 1.0)   # 減った値と新しい1の大きい方
                bonus = lambda ids, H, q: lam * np.array([sum(Mm.get((b, i), 0) for b in bi(q["toi"])) for i in ids])
            for j in te:
                q, want, fine, ids, Z, H = TEr[j]; s = base_s(Z) + bonus(ids, H, q); o = [ids[x] for x in np.argsort(-s)]
                for kk in (1, 3, 10): tot[(q["set"], kk)] += want in o[:kk]
    return " ".join("%s %s" % (s, "/".join("%.1f" % (tot[(s, kk)] / 3) for kk in (1, 3, 10))) for s in ("試験", "人"))
print("今の村 試験81/95/101 人19/20/21")
print("土台(学習2)のまま        ", run("E", 0))
for lam in (1, 3): print("G 微分で覚え込む 強さ%g    " % lam, run("G", lam))
for gam in (0.9, 0.98, 1.0):
    for lam in (0.3, 1):
        print("E EDM記憶 γ%g 強さ%g    " % (gam, lam), run("E", lam, gam))
