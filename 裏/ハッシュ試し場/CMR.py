# ② Context Maintenance and Retrieval：思い出した日の中身(日記の意味ベクトル)で「今の文脈」c をゆっくり動かす
#   c ← ρc + (1-ρ)×思い出した日 。次の問いでは、文脈に近い日(同じ日だけでなく似た日も)を押し上げる
exec(open("最近の話題2.py", encoding="utf-8").read().split('print("押し上げなし"')[0])
def run_cmr(lam, rho, label, also_R=False):
    t2 = collections.Counter(); t1 = collections.Counter(); n2 = n1 = 0
    for seed in range(5):
        c = None; seen = set(); R = collections.defaultdict(float)
        for j in stream(seed):
            q, want, fine, ids, Z, H = TEr[j]; s = base_s(Z)
            if c is not None:
                cs = EVV[ids] @ (c / np.linalg.norm(c)); cs = (cs - cs.mean()) / (cs.std() + 1e-6)
                s = s + lam * cs
            if also_R and R:
                v = np.array(list(R.values())); th = v.mean() + v.std()
                s = s + 3 * np.array([max(R.get(i, 0) - th, 0) for i in ids])
            o = [ids[x] for x in np.argsort(-s)]
            if want in seen:
                n2 += 1; t2[1] += want == o[0]; t2[3] += want in o[:3]
            else:
                n1 += 1; t1[1] += want == o[0]; t1[3] += want in o[:3]
            top = want if label == "正解" else o[0]
            c = EVV[top].copy() if c is None else rho * c + (1 - rho) * EVV[top]
            for d in R: R[d] *= .9
            R[top] = max(R[top], 1.0); seen.add(want)
    return "続く話題 %d問 上位1 %d・3 %d ｜ 初めての話題 %d問 上位1 %d・3 %d" % (n2, t2[1], t2[3], n1, t1[1], t1[3])
print("押し上げなし                      ", run(0, .9, "なし"))
print("最近の話題(EDM＋適応しきい・村の1位)", run(3, .9, "適応", label="村の1位"))
for lam in (0.3, 1.0):
    for rho in (0.5, 0.8):
        print("CMR 村の1位 強さ%.1f ρ%.1f       " % (lam, rho), run_cmr(lam, rho, "村の1位"))
print("CMR＋最近の話題 村の1位 強さ0.3 ρ0.5", run_cmr(0.3, 0.5, "村の1位", also_R=True))
