# 適応型連想ハッシュ（Adaptive Memory Hash）＝話すほど育つ記憶。12/18 試し場（ハッシュ試し場/あだ名_適応.py）の形を村へ。
# 一言を1・2・3文字の切れ端に分け、段ごとに4096マスへ落とす。1マスは「どの日の話か」への重みを持つ。
# 学ぶ：整理で思い出が足された時、その日にユイが話した一言 → その日。外れ（softmax と正解の差）を微分してマスを書き換える。
#       1回学ぶごとに、全部のマスが0.999倍に薄れる（EDM：古い事は少しずつ薄れる＝覚え込みすぎの歯止め）。
# 使う：マスの平均＋1σを超える分だけ効かせる（Adaptive Thresholding：特定の日だけを指すマスだけが効く）。1文字の段は0.3倍。
# 切り替え：KAKARI_HASH=0 で使わない（前の形に戻る）。中身は DATA/連想ハッシュ.json（消せば初めから）。
import os, json, math, threading, zlib
import numpy as np

DATA = os.environ.get("KAKARI_DATA") or os.path.dirname(os.path.abspath(__file__))
P = os.path.join(DATA, "連想ハッシュ.json")
ON = os.environ.get("KAKARI_HASH", "1") != "0"
MASU = 4096; GAM = 0.999; LR = 1.0; LV = {1: 0.3, 2: 1.0, 3: 1.0}
_L = threading.Lock()
_S = None      # {"W": {key: {date: w}}, "machi": [[kyou, hitokoto], ...]}


def _kiyome(t):
    import re
    return re.sub(r"[\s、。,.!！?？・…「」『』（）()〜~ー]", "", t or "")


def kagi(t):
    """一言 → マスの鍵の並び（段・マス番号）。同じ鍵は1つにまとめる。"""
    s = _kiyome(t); out = set()
    for n in (1, 2, 3):
        for i in range(len(s) - n + 1):
            out.add("%d:%d" % (n, zlib.crc32(s[i:i + n].encode("utf-8")) % MASU))
    return sorted(out)


def _load():
    global _S
    if _S is None:
        try: _S = json.load(open(P, encoding="utf-8"))
        except (OSError, ValueError): _S = {"W": {}, "machi": []}
    return _S


def _save():
    t = P + ".tmp"; json.dump(_S, open(t, "w", encoding="utf-8"), ensure_ascii=False); os.replace(t, P)


HOKA = "_"      # 「ほかの日」の枠：日が1つしか無くても外れの微分が0にならないように（12/18 試しで学びが0だった）
def _eff(w, d):
    v = w.get(d, 0.0)
    if v <= 0 or d == HOKA: return 0.0
    a = np.array([x for k, x in w.items() if x > 0 and k != HOKA])
    if len(a) > 1: v = max(v - (a.mean() + a.std()), 0.0)      # 指す日が1つだけのマス＝いちばん特定の日を指す＝そのまま効かせる
    return v


_IDF = None
def _idf():
    """マスごとの珍しさ（思い出の全行で、そのマスが出る行の少なさ）。「の」「日」のような、どの話にも出る切れ端は0に近い（12/18 村で測ると、日が1つしか育っていない時に全部の問いを押し上げていた）。"""
    global _IDF
    if _IDF is None:
        import omoide
        M = omoide._D["タイガー"]["omoide"]; df = {}
        for m in M:
            for k in kagi(m["text"]): df[k] = df.get(k, 0) + 1
        N = len(M); _IDF = (N, {k: math.log((N + 1) / (1 + v)) / math.log(N + 1) for k, v in df.items()})
    return _IDF

def ten(hitokoto):
    """一言 → {日: 点}（点>0 の日だけ）。"""
    if not ON: return {}
    with _L:
        W = _load()["W"]; ks = kagi(hitokoto)
        if not ks: return {}
        tot = {}; N, idf = _idf()
        for k in ks:
            w = W.get(k)
            if not w: continue
            lv = LV[int(k.split(":")[0])] * idf.get(k, 1.0)      # 思い出に一度も出ない切れ端（新しい呼び名）は1
            for d in w:
                e = _eff(w, d) * lv
                if e > 0: tot[d] = tot.get(d, 0.0) + e
        return {d: v / len(ks) * 10 for d, v in tot.items()}


def manabu(hitokoto, hi, kai=1):
    """一言 → 正しい日 hi を、外れの微分で書き換える。kai 回くり返す。"""
    with _L:
        W = _load()["W"]; ks = kagi(hitokoto)
        if not ks: return
        for _ in range(kai):
            hiS = {hi, HOKA}
            for k in ks: hiS |= set(W.get(k, {}))
            hiL = sorted(hiS)
            sc = np.array([sum(_eff(W.get(k, {}), d) * LV[int(k.split(":")[0])] for k in ks) / len(ks) * 10 for d in hiL])
            p = np.exp(sc - sc.max()); p /= p.sum(); g = p.copy(); g[hiL.index(hi)] -= 1
            for k in ks:
                w = W.setdefault(k, {})
                for gi, d in zip(g, hiL):
                    if abs(gi) > 1e-3: w[d] = w.get(d, 0.0) - LR * gi
            for w in W.values():                 # EDM：少しずつ薄れる
                for d in list(w):
                    w[d] *= GAM
                    if abs(w[d]) < 1e-4: del w[d]
        _save()


def matsu(kyou, hitokoto):
    """話した一言を、整理されるまで覚えておく（整理で足された日に結ぶ）。"""
    with _L:
        S = _load(); S["machi"].append([kyou, hitokoto]); S["machi"] = S["machi"][-200:]; _save()


def seiri_ato(tsuika):
    """整理で思い出が足された時：その日に話した一言を、その日へ学ぶ。学んだ数を返す。"""
    if not ON or not tsuika: return 0
    hiS = {a["date"] for a in tsuika}
    with _L:
        S = _load(); kore = [x for x in S["machi"] if x[0] in hiS]; S["machi"] = [x for x in S["machi"] if x[0] not in hiS]
    for hi, t in kore: manabu(t, hi)
    return len(kore)


def modosu():
    """練習を初めの状態に戻す時は、育った記憶も空にする（控えを残す）。"""
    global _S
    with _L:
        if os.path.exists(P):
            import time; os.replace(P, P + ".控え_" + time.strftime("%Y%m%d_%H%M%S"))
        _S = {"W": {}, "machi": []}
