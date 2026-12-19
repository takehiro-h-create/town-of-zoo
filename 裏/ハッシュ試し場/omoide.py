# 思い出のファイルから、相手の一言と今日の日付に関係する思い出を数行選び、入力に足す小さい部品（Macの中だけ・外へ何も送らない）。
import json, os, math, re
H = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("KAKARI_DATA", H)    # 思い出・キーワード表などの置き場（通しの試しは複製の置き場で行う）
_D = json.load(open(os.path.join(DATA, "思い出.json"), encoding="utf-8"))["murabito"]
KOKORO = 5.5   # 関係あると見る強さの下限（珍しい2字の語が1つ当たる程度）。弱い当たりは何も足さない
_cache = {}

def _bg(s):
    s = re.sub(r"[\s、。！？!?…「」『』・（）()〜~ー]", "", s)
    # ひらがなだけの2字は語でなく助詞のつながりなので使わない（漢字やカタカナを含む2字は使う。全部ひらがな抜きにすると取りこぼしが増えた＝12/16に両方測って決めた）
    return {s[i:i + 2] for i in range(len(s) - 1) if not re.fullmatch(r"[\u3041-\u309f]{2}", s[i:i + 2])}

MAX_DF = 4     # 思い出の中で5件以上に出る2字は「よくある語」なので手がかりにしない

def _prep(mura):
    if mura in _cache: return _cache[mura]
    M = _D[mura]["omoide"]; N = len(M)
    A = [_bg(m["text"] + m["kotae"]) for m in M]; B = [_bg(m["ev"]) for m in M]
    dfa, dfb = {}, {}
    for a in A:
        for g in a: dfa[g] = dfa.get(g, 0) + 1
    for b in B:
        for g in b: dfb[g] = dfb.get(g, 0) + 1
    _cache[mura] = (M, A, B, dfa, dfb, N); return _cache[mura]

def erabu(mura, toi, kyou, k=3, hi_de_shiboru=True):
    M, A, B, dfa, dfb, N = _prep(mura); q = _bg(toi); R = []
    for m, a, b in zip(M, A, B):
        if hi_de_shiboru and m["date"] > kyou: continue          # 今日より先の事は、まだ聞いていない
        s = sum(math.log(N / dfa[g]) for g in q & a if dfa[g] <= MAX_DF) + 0.35 * sum(math.log(N / dfb[g]) for g in (q & b) - a if dfb[g] <= MAX_DF * 3)
        if s >= KOKORO: R.append((s, m["date"], m))
    R.sort(key=lambda x: (-round(x[0], 3), x[1]), reverse=False)
    return [dict(fid=m["fid"], date=m["date"], text=m["text"], score=round(s, 2)) for s, _, m in R[:k]]

def reload():
    """思い出.json を読み直す（整理の係が思い出を足した後）。"""
    _D.clear(); _D.update(json.load(open(os.path.join(DATA, "思い出.json"), encoding="utf-8"))["murabito"]); _cache.clear()

def nyuryoku(mura, toi, kyou, つかう=True, hi_de_shiboru=True, mem=None, shin=False, ba="ユイとの会話"):
    """mem を渡せばそれを使う（erabu_imi の結果など）。渡さなければ手がかりだけの erabu で選ぶ。"""
    head = "村人：%s\n場面：%s\n今日：%s\n" % (mura, ba, kyou)
    r = mem if mem is not None else (erabu(mura, toi, kyou, hi_de_shiboru=hi_de_shiboru) if つかう else [])
    if shin and r:     # 頼み6の書き方：同じ出来事を1行・村人は名前のまま（猫・アオ→アオちゃん）・年月日は今日から数えた言い方
        import omoide_fmt; r = omoide_fmt.line_list(r, mura, kyou)
    mid = ("思い出（ユイが前に話した事）：\n" + "".join("- %s %s\n" % (m["date"], m["text"]) for m in r)) if r else ""
    return head + mid + "相手：" + toi


# ───────── 意味で選ぶ（12/16 頼み2）─────────
# 小さいAI（Mac内・外へ何も送らない）の中身で近さを測り、手がかりの重なりと合わせ、最後にAI自身の「この一言に関係する思い出らしさ」で並べ替える。
import numpy as np
PRE = "ユイが村人に前に話した事のメモ。\nユイの今の一言：「%s」\nこの一言と関係がある、ユイが前に話した事："
NCAND = 40                 # 手がかり＋近さで絞る候補の数
PMI_MIN = 6.0             # 上位3件のAI尤度がこれに届かない時は何も足さない（知らない事に関係ない思い出を足さない）。12/16 固定試験で 選ぶ33→31・知らない+個性25問の足す数を25→9に
W = (1.0, 2.0, 1.0)        # 近さ・手がかり・AIの尤度 の重み（12/16に固定試験の選ぶ・思い出す120問を見て決めた＝その試験に合わせた値。新しい問いで測り直す事）

class Imi:
    """model,tok = mlx_lm の load の結果（鍛えたAIでも元のAIでもよい）。思い出ごとの値は cache_path に保存する。"""
    def __init__(self, model, tok, cache_path=None):
        import mlx.core as mx
        self.mx, self.m, self.t = mx, model, tok; self.inner = getattr(model, "language_model", model)
        self.mem = _D["タイガー"]["omoide"]; self.cache_path = cache_path
        key = "%d" % len(self.mem)
        if cache_path and os.path.exists(cache_path):
            z = np.load(cache_path)
            if str(z["key"]) == key: self.D, self.base = z["D"], z["base"]; self._fin(); return
        self.D = np.stack([self.vec(x["text"]) for x in self.mem])
        self.base = np.array([self.lp(PRE % "", x["text"]) for x in self.mem])
        if cache_path: np.savez(cache_path, D=self.D, base=self.base, key=key)
        self._fin()
    def refresh(self):
        """思い出が増えた分（末尾）だけ、近さ・尤度の値を足す（全部は作り直さない）。"""
        mem = _D["タイガー"]["omoide"]; n0 = len(self.D)
        if len(mem) < n0:      # 初めの状態に戻した時＝足された分を落とす
            self.mem = mem; self.D = self.D[:len(mem)]; self.base = self.base[:len(mem)]; self._fin()
            if self.cache_path: np.savez(self.cache_path, D=self.D, base=self.base, key="%d" % len(mem))
            return len(mem) - n0
        if len(mem) == n0: return 0
        self.mem = mem
        self.D = np.vstack([self.D, np.stack([self.vec(x["text"]) for x in mem[n0:]])])
        self.base = np.concatenate([self.base, np.array([self.lp(PRE % "", x["text"]) for x in mem[n0:]])]); self._fin()
        if self.cache_path: np.savez(self.cache_path, D=self.D, base=self.base, key="%d" % len(mem))
        return len(mem) - n0
    def _fin(self):
        self.mu = self.D.mean(0); Dn = self.D - self.mu; self.Dn = Dn / np.linalg.norm(Dn, axis=1, keepdims=True)
    def vec(self, s):
        return np.array(self.inner.model(self.mx.array([self.t.encode(s)]))[0].mean(axis=0).astype(self.mx.float32))
    def lp(self, prefix, cand):
        mx = self.mx; a = self.t.encode(prefix); b = self.t.encode(cand)
        lg = self.m(mx.array([a + b]))[0].astype(mx.float32); lg = lg - mx.logsumexp(lg, axis=-1, keepdims=True)
        pos = mx.arange(len(a) - 1, len(a) + len(b) - 1)
        return float(mx.take_along_axis(lg[pos], mx.array(b)[:, None], axis=1).sum())

def _z(a): a = np.asarray(a, dtype=float); return (a - a.mean()) / (a.std() + 1e-9)

def erabu_imi(imi, mura, toi, kyou, k=3, hi_de_shiboru=True, detail=False, lp_on=True, abstain=True):
    if not _bg(toi) and not re.search(r"\w", toi): return []     # 一言が空・記号だけ（出迎えなど）は何も足さない
    M, A, B, dfa, dfb, N = _prep(mura); q = _bg(toi)
    ok = [i for i, m in enumerate(M) if not (hi_de_shiboru and m["date"] > kyou)]
    if not ok: return []
    bs = np.array([sum(math.log(N / dfa[g]) for g in q & A[i] if dfa[g] <= MAX_DF) + 0.35 * sum(math.log(N / dfb[g]) for g in (q & B[i]) - A[i] if dfb[g] <= MAX_DF * 3) for i in ok])
    qv = imi.vec(toi) - imi.mu; qv /= np.linalg.norm(qv); cs = imi.Dn[ok] @ qv
    r1 = np.argsort(np.argsort(-cs)); r2 = np.argsort(np.argsort(-bs))
    fus = 1 / (10 + r1) + 1 / (10 + r2) + (bs > 0) * 0.02
    C = list(np.argsort(-fus)[:NCAND])
    pmi = np.array([imi.lp(PRE % toi, M[ok[j]]["text"]) - imi.base[ok[j]] for j in C]) if lp_on else np.zeros(len(C))
    sc = W[0] * _z(cs[C]) + W[1] * _z(bs[C]) + (W[2] * _z(pmi) if lp_on else 0)
    o = np.argsort(-sc)
    if lp_on and abstain and max(pmi[o[:3]]) < PMI_MIN: return []
    R = [dict(fid=M[ok[C[j]]]["fid"], date=M[ok[C[j]]]["date"], text=M[ok[C[j]]]["text"], score=round(float(sc[j]), 2),
              bs=round(float(bs[C[j]]), 2), cos=round(float(cs[C[j]]), 3), pmi=round(float(pmi[j]), 2)) for j in o[:max(k, 5) if detail else k]]
    return R
