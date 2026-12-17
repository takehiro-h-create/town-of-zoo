# 頼み16 A：村人同士の短い世間話。台本（世間話_台本.json・Geminiで前もって作り検品した物）から選ぶだけ。AIを待たない＝すぐ返る。
import json, os, random, collections
H = os.path.dirname(os.path.abspath(__file__)); MURA = ["タイガー", "ゼブラ", "アオちゃん"]
_D = None; _ato = collections.deque(maxlen=30)
def _daihon():
    global _D            # 台本を作り直したら、係を起こし直さずに読み直す
    p = os.path.join(H, "世間話_台本.json"); t = os.path.getmtime(p)
    if _D is None or _D[0] != t: _D = (t, json.load(open(p, encoding="utf-8")))
    return _D[1]
def _omoide_daihon(futari, kyou):
    """思い出に触れる台本（sekenbanashi_omoide が作る）。今ある思い出の物だけ・今日より先の日付は使わない。今日足された物（tsuika）を先に。"""
    p = os.path.join(os.environ.get("KAKARI_DATA", H), "世間話_台本_思い出.json")
    if not os.path.exists(p): return []
    D = json.load(open(p, encoding="utf-8"))
    ima = {(m["fid"], m["text"]) for m in json.load(open(os.path.join(os.environ.get("KAKARI_DATA", H), "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]}
    C = [("o%d" % i, d) for i, d in enumerate(D) if set(d["futari"]) == set(futari) and (d["fid"], d.get("text")) in ima and (not kyou or d["date"] <= kyou)]
    C = [x for x in C if ("o" + x[1]["fid"]) not in _ato and x[0] not in _ato]
    return [x for x in C if x[1].get("tsuika")] or C
def erabu(futari, fukei=None, rnd=random, kyou=None, omoide_wariai=0.5):
    """futari＝[先に話す村人, 相手]。fukei の台本が無ければ いつもの村(hare)。同じ台本は続けて出さない（最近30本）。"""
    if not (isinstance(futari, list) and len(futari) == 2 and futari[0] in MURA and futari[1] in MURA and futari[0] != futari[1]): raise ValueError("futari は村人2人（%s から別々に）" % "/".join(MURA))
    O = _omoide_daihon(futari, kyou)       # 作者14:05：ユイの思い出に触れて良い。軽い話と半々くらい。今日足された思い出があれば必ずそれ
    if O and (O[0][1].get("tsuika") or rnd.random() < omoide_wariai):
        i, d = rnd.choice(O); _ato.append(i); _ato.append("o" + d["fid"])
        return {"futari": d["futari"], "fukei": fukei, "kaiwa": d["kaiwa"], "omoide_fid": d["fid"], "tsukurikata": "台本（ユイの思い出1行だけを渡してGeminiで作り検品した物）"}
    D = [(i, d) for i, d in enumerate(_daihon()) if d["futari"] == futari]
    C = [x for x in D if x[1]["fukei"] == fukei] or [x for x in D if x[1]["fukei"] == "hare"] or D
    C = [x for x in C if x[0] not in _ato] or C
    i, d = rnd.choice(C); _ato.append(i)
    return {"futari": futari, "fukei": d["fukei"], "kaiwa": d["kaiwa"], "tsukurikata": "台本（前もってGeminiで作り検品した物から選ぶ）"}
