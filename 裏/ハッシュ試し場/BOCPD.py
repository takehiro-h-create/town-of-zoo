# ④ BOCPD：「話題がいつから続いているか」(run length r=0〜10)を確率で持つ。新しい一言が来るたびに、
#   r ごとの文脈(直近 r 回に思い出した日の平均)で一言がどれだけ説明できるかでベイズ更新。r=0(話題が変わった)はハザードh
#   押し上げ＝Σ P(r)×(文脈 r に近い日)。話題が変わったと見れば自然に押し上げが消える＝固定のρが要らない
exec(open("CMR.py", encoding="utf-8").read().split('\nprint("押し上げなし ')[0])
QV = {}
def qv(j):
    if j not in QV: QV[j] = emb.vec([TEr[j][0]["toi"]], "query")[0]
    return QV[j]
def run_bo(lam, h, kap, label="村の1位", RMAX=10):
    t2 = collections.Counter(); t1 = collections.Counter(); n2 = n1 = 0
    for seed in range(5):
        hist = []; P = np.array([1.0]); seen = set()
        for j in stream(seed):
            q, want, fine, ids, Z, H = TEr[j]; s = base_s(Z); v = qv(j)
            if hist:
                C = [np.mean([EVV[d] for d in hist[-r:]], 0) for r in range(1, len(P))]   # r=1..: 文脈
                lik = np.array([np.exp(kap * 0.82)] + [np.exp(kap * float(v @ c / np.linalg.norm(c))) for c in C])  # r=0 は平均的な近さ0.80で説明
                prior = np.concatenate([[h * P.sum()], (1 - h) * P[1:]]) if len(P) > 1 else np.array([1.0])
                post = prior[:len(lik)] * lik[:len(prior)]; post /= post.sum()
                ctx = sum(p * c for p, c in zip(post[1:], C))
                if not np.isscalar(ctx):
                    cs = EVV[ids] @ (ctx / (np.linalg.norm(ctx) + 1e-9)); cs = (cs - cs.mean()) / (cs.std() + 1e-6)
                    s = s + lam * (1 - post[0]) * cs
                P = post
            o = [ids[x] for x in np.argsort(-s)]
            if want in seen: n2 += 1; t2[1] += want == o[0]; t2[3] += want in o[:3]
            else: n1 += 1; t1[1] += want == o[0]; t1[3] += want in o[:3]
            hist.append(want if label == "正解" else o[0])
            P = np.concatenate([[0.0], P])[:RMAX + 1] if len(P) else np.array([1.0])   # 1回進む：r→r+1、r=0 の枠は次で埋める
            if P.sum() == 0: P[1] = 1.0
            seen.add(want)
    return "続く話題 %d問 上位1 %d・3 %d ｜ 初めての話題 %d問 上位1 %d・3 %d" % (n2, t2[1], t2[3], n1, t1[1], t1[3])
print("押し上げなし                 ", run(0, .9, "なし"))
print("CMR 固定ρ0.8 強さ0.3        ", run_cmr(0.3, 0.8, "村の1位"))
for lam in (0.5, 1.0):
    for h, kap in ((0.3, 20), (0.5, 40)):
        print("BOCPD 強さ%.1f ハザード%.1f 鋭さ%d" % (lam, h, kap), run_bo(lam, h, kap)); sys.stdout.flush()
