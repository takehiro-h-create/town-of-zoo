# 作者15:37『Multiresolution Hash Encoding の考え方で情報を管理したら』を試す
# 粗い段(月)・中の段(日記1日分)・細かい段(切れ端＝今の村)・ハッシュ(2文字の組を日ごとの表に) を別々に引き、出来事(日)の単位で順位を足し合わせる
import os, sys, collections, numpy as np
sys.argv = [sys.argv[0]]
exec(open("比べる_探し方.py", encoding="utf-8").read().split("GK = subprocess")[0])
TXT = collections.defaultdict(list)
for m in M: TXT[ev_of[m["fid"]]].append(m["text"])
OK = [i for i in range(len(EV)) if EVD[i] <= KYOU]
# 粗い段：月ごとの平均ベクトル
MON = collections.defaultdict(list)
for i in OK: MON[EVD[i][:7]].append(i)
MV = {k: EVV[v].mean(0) for k, v in MON.items()}
for k in MV: MV[k] /= np.linalg.norm(MV[k])
# ハッシュの段：日記1日分の2文字の組 → 日の表（ぶつかりは他の段がほどく）
def bi(s): return {s[j:j+2] for j in range(len(s)-1) if not any(c in "、。　 「」！？" for c in s[j:j+2])}
HT = collections.defaultdict(set)
for i in OK:
    for b in bi("".join(TXT[i])): HT[b].add(i)
def rank(lst): return {e: r for r, e in enumerate(lst)}
def tajyou(toi, w=(1.0, 1.0, 0.5, 0.5)):
    qv = emb.vec([toi], "query")[0]
    fine = ima(toi)                                   # 細かい段
    day = [i for i in np.argsort(-(EVV @ qv)) if i in set(OK)]   # 中の段
    mon = sorted(MV, key=lambda k: -(MV[k] @ qv)); mr = rank(mon)    # 粗い段
    qb = bi(toi); hs = collections.Counter()
    for b in qb:
        if b in HT and len(HT[b]) < 40: 
            for i in HT[b]: hs[i] += 1 / len(HT[b])     # 珍しい組ほど重い
    hr = rank([i for i, _ in hs.most_common()])
    fr, dr = rank(fine), rank(day); s = {}
    for i in OK:
        s[i] = (w[0] / (10 + fr.get(i, 99)) + w[1] / (10 + dr.get(i, 99))
                + w[2] / (2 + mr[EVD[i][:7]]) * 0.1 + w[3] / (10 + hr.get(i, 99)))
    return sorted(s, key=lambda i: -s[i])
W = [("今の村(札入り)", ima), ("多解像度 全部", tajyou),
     ("多解像度 月なし", lambda t: tajyou(t, (1, 1, 0, .5))), ("多解像度 ハッシュなし", lambda t: tajyou(t, (1, 1, .5, 0))),
     ("多解像度 細かい＋日だけ", lambda t: tajyou(t, (1, 1, 0, 0))), ("多解像度 細かい重め", lambda t: tajyou(t, (2, 1, .5, .5)))]
res = collections.defaultdict(collections.Counter)
for q in Q:
    want = ev_of[q["fid"]]
    for name, f in W:
        o = f(q["toi"])
        for k in (1, 3, 10): res[(name, q["set"])][k] += want in o[:k]
n = collections.Counter(q["set"] for q in Q); print("問い", dict(n))
for name, _ in W:
    a = res[(name, "試験")]; b = res[(name, "人")]
    print("%-22s 試験 %3d/%3d/%3d  人 %2d/%2d/%2d" % (name, a[1], a[3], a[10], b[1], b[3], b[10]))
