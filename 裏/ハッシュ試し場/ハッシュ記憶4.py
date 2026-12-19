# 作者16:07『ハッシュをなんとか使って。精度は使うほど上がるのがこの技術。技術賞を取りに行く』
# 多段ハッシュ記憶（Instant-NGPの考え方を言葉に）：
#   段＝1文字・2文字・3文字。各段 4096マスの表、1マスに8個の数。言葉の切れ端をハッシュでマスに落とす（ぶつかってもよい）
#   一言の符号＝各段で引いたマスの平均をつなげた24個の数。日ごとにも24個の数を持つ。点＝土台(学習2)＋符号・日の数
#   使われた一言が来るたび、外れの量を微分して「表のマスの中身」と「日の数」まで逆伝播で書き換える（その場で1回＋最近の分を少し復習）
# 測り方：ある『使う人』の一言の流れを、使った数 0→100→…→1200 と増やしながら、まだ使っていないその人の別の言い回しで当たりを測る
#   正解は大きいAIが付ける想定で、11%をわざと間違える（Gemini 3.8 の当たり89%）
import json, random, hashlib
exec(open("多解像度_微分.py", encoding="utf-8").read().split('print("学ぶ問い"')[0])
rows = [(x, 1 if i == w_ else 0) for w_, ids, Z, H in TR for i, x in zip(ids, Z)]
sc0, _ = fit(rows, lam=0.3, it=800)
T, F, NS = 4096, 8, (1, 2, 3)
def hk(s, n): return int(hashlib.md5(("%d|%s" % (n, s)).encode()).hexdigest()[:8], 16) % T
def cells(toi):
    t = "".join(c for c in toi if c not in "、。　 「」！？!?…")
    return [[hk(t[j:j+n], n) for j in range(len(t) - n + 1)] or [hk("", n)] for n in NS]
class Kioku:
    def __init__(s, seed=0):
        s.U = collections.Counter(); r = np.random.RandomState(seed); s.G = [r.normal(0, .3, (T, F)) for _ in NS]; s.D = collections.defaultdict(lambda: np.zeros(F * len(NS)))
    def enc(s, cs): return np.concatenate([s.G[l][c].mean(0) for l, c in enumerate(cs)])
    def score(s, ids, Z, cs): q = s.enc(cs); return BASE * np.array([sc0(z) for z in Z]) + SC * np.array([min(1, s.U[i] / GATE) * (q @ s.D[i]) for i in ids])
    def learn(s, ids, Z, cs, want, lr=None):
        lr = LR if lr is None else lr
        if want not in ids: return
        s.U[want] += 1
        q = s.enc(cs); sc = s.score(ids, Z, cs); p = np.exp(sc - sc.max()); p /= p.sum(); g = p.copy(); g[ids.index(want)] -= 1
        dq = sum(gi * s.D[i] for gi, i in zip(g, ids))
        for gi, i in zip(g, ids): s.D[i] -= lr * gi * q                        # 日の数を直す
        for l, c in enumerate(cs):                                              # 表のマスの中身まで逆伝播
            for cc in c: s.G[l][cc] -= lr * dq[l*F:(l+1)*F] / len(c)
def prep(toi):
    fine, X = feats(toi); ids = list(X); Z = np.array([X[i] for i in ids]); return ids, Z, cells(toi)
ALL = [x for x in json.load(open("学び問い_確かめ済み.json", encoding="utf-8")) if x["ok"] and EVD[x["ev"]] <= KYOU]
P = [(x["ev"], *prep(x["toi"])) for x in ALL]
TEp = [(q, want, *prep(q["toi"])) for q, want, fine, X in D]
def hit(K, items, k=3):
    c = 0
    for want, ids, Z, cs in items:
        s = K.score(ids, Z, cs); c += want in [ids[j] for j in np.argsort(-s)][:k]
    return c
def curve(seed, noise=0.11, replay=8):
    r = random.Random(seed); idx = list(range(len(P))); r.shuffle(idx)
    hold = [P[j] for j in idx[:150]]; stream = [P[j] for j in idx[150:]]     # その人のまだ使っていない言い回し300
    K = Kioku(seed); out = []; buf = []
    for n in range(len(stream) + 1):
        if n in (0, 100, 200, 300, 450) or n == len(stream):
            out.append((n, hit(K, hold, 1), hit(K, hold, 3), hit(K, [(w, i, z, c) for q, w, i, z, c in TEp], 3)))
        if n == len(stream): break
        want, ids, Z, cs = stream[n]
        lab = want if r.random() > noise else r.choice(ids)                    # 大きいAIの付けた正解（11%は間違い）
        buf.append((ids, Z, cs, lab)); K.learn(ids, Z, cs, lab)
        for b in r.sample(buf, min(replay, len(buf))): K.learn(*b[:3], b[3])   # 最近の分を少し復習
    return out
import sys
for BASE, SC, LR, GATE, na in [(0.0, 1.0, 1.0, 1, "ハッシュ記憶だけ"), (1.0, 1.0, 0.3, 8, "土台＋ハッシュ(信頼は回数で)"), (1.0, 1.0, 0.1, 4, "土台＋ハッシュ(弱め)")]:
    print("■", na, "（確かめ済み759から 使わない150で測る）"); sys.stdout.flush()
    for n, h1, h3, t3 in curve(0, noise=0.11): print("  使った%4d → %3d/%3d ｜ 試験129 上位3 %d" % (n, h1, h3, t3)); sys.stdout.flush()
