# キーワードに反応して思い出を足す部品（語の一致だけ・速い・Mac の中だけ・AIを読まない）。
# 表＝キーワード表.json（作る_キーワード表.py）。相手の一言に、表の語（キーワード・言いかえ）が入っていたら、その出来事の思い出を返す。
import json, os, re, math
H = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("KAKARI_DATA", H)
_MEM = None

def reload_memory():
    global _MEM
    _MEM = None

def _memory():
    global _MEM
    if _MEM is None:
        D = json.load(open(os.path.join(DATA, "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]
        _MEM = {m["fid"]: m for m in D}
    return _MEM

def load(path=None):
    T = json.load(open(path or os.path.join(DATA, "キーワード表.json"), encoding="utf-8")); index(T); return T

def index(T):
    """語 → その語を持つ出来事の一覧。1文字の語は使わない。多くの出来事に出る語は弱くする（1/出来事数）。"""
    ix = {}
    for i, e in enumerate(T["件"]):
        for kind, L in (("kw", e["keywords"]), ("ik", e["iikae"])):
            for w in L:
                w = w.strip()
                if len(w) >= 2: ix.setdefault(w, {}).setdefault(i, kind)
    T["_ix"] = ix

# 行事の語と日付のつながり（12/16 頼み5）。一言に片方があれば、もう片方も語として探す。小さな暦だけ（作り物の話に出る行事）
CALENDAR = [("クリスマス", ["12月25日", "12月24日"]), ("クリスマスイブ", ["12月24日"]), ("大晦日", ["12月31日"]), ("お正月", ["1月1日"]), ("正月", ["1月1日"]),
            ("バレンタイン", ["2月14日"]), ("ひな祭り", ["3月3日"]), ("七夕", ["7月7日"]), ("ハロウィン", ["10月31日"]), ("節分", ["2月3日"]),
            ("勤労感謝の日", ["11月23日"]), ("文化の日", ["11月3日"]), ("終業式", []), ("始業式", [])]

def _expand(toi):
    add = []
    for gyoji, dates in CALENDAR:
        if gyoji in toi: add += dates
        for d in dates:
            if d in toi and gyoji not in toi: add.append(gyoji)
    return toi + (" " + " ".join(dict.fromkeys(add)) if add else "")

def _cls(c):
    o = ord(c)
    if 0x3040 <= o <= 0x309f: return "h"
    if 0x30a0 <= o <= 0x30ff: return "k"
    if 0x4e00 <= o <= 0x9fff: return "j"
    return "x" if c.isalnum() else "-"

def _has(toi, w):
    """一言に語 w が入っているか。3字以内の短い語は、同じ種類の文字（カタカナ同士・漢字同士）が前後にくっついている時は
    長い語の途中（クリスマスの『リス』・小学校の『学校』）なので当てない。"""
    i = toi.find(w)
    while i >= 0:
        if len(w) > 3: return True
        a = toi[i - 1] if i > 0 else ""; b = toi[i + len(w)] if i + len(w) < len(toi) else ""
        bad = lambda ch, e: bool(ch) and _cls(ch) == _cls(e) and _cls(e) in "kj"   # ひらがなは助詞でくっつくので見ない
        if not (bad(a, w[0]) or bad(b, w[-1])): return True
        i = toi.find(w, i + 1)
    return False

def erabu_kw(T, toi, kyou, k=3, hi_de_shiboru=True, detail=False):
    """一言に入っている表の語から、出来事を点数づけし、その出来事の思い出を上から k 件まで返す。"""
    M = _memory(); sc = {}; hits = {}; toi = _expand(toi)
    for w, ev in T["_ix"].items():
        if _has(toi, w):
            for i, kind in ev.items():
                e = T["件"][i]
                if hi_de_shiboru and e["hi"] > kyou: continue          # 今日より先の事は、まだ聞いていない
                sc[i] = sc.get(i, 0) + len(w) / len(ev) * (1.2 if kind == "kw" else 1.0)
                hits.setdefault(i, []).append(w)
    R = []
    for i in sorted(sc, key=lambda i: (-sc[i], T["件"][i]["hi"])):
        e = T["件"][i]
        for fid in e["fids"]:
            if fid in M and not any(r["fid"] == fid for r in R):
                m = M[fid]; r = dict(fid=fid, date=m["date"], text=m["text"], ev=e["id"], nterm=len(set(hits[i])))
                if detail: r["kw"] = list(hits[i]); r["score"] = round(sc[i], 2)
                R.append(r)
        if len(R) >= k: break
    return R[:k]

def keywords_of(T, toi, kyou, hi_de_shiboru=True):
    """一言に反応した出来事の「キーワード」（芯の語）を、点の高い順に返す（鍛える行・入力のキーワード行用）。"""
    sc = {}; toi = _expand(toi)
    for w, ev in T["_ix"].items():
        if _has(toi, w):
            for i, kind in ev.items():
                if hi_de_shiboru and T["件"][i]["hi"] > kyou: continue
                sc[i] = sc.get(i, 0) + len(w) / len(ev)
    out = []
    for i in sorted(sc, key=lambda i: -sc[i])[:2]:
        out += [w for w in T["件"][i]["keywords"][:3] if w not in out]
    return out

def nyuryoku_kw(T, mura, toi, kyou, mem=None, hi_de_shiboru=True, k=3):
    """入力：キーワードの行（反応した時だけ）＋思い出の行＋相手。mem を渡せばそれを思い出の行に使う。"""
    head = "村人：%s\n場面：ユイとの会話\n今日：%s\n" % (mura, kyou)
    kw = keywords_of(T, toi, kyou, hi_de_shiboru)
    r = mem if mem is not None else erabu_kw(T, toi, kyou, k=k, hi_de_shiboru=hi_de_shiboru)
    mid = ("キーワード：" + "、".join(kw) + "\n") if kw else ""
    mid += ("思い出（ユイが前に話した事）：\n" + "".join("- %s %s\n" % (m["date"], m["text"]) for m in r)) if r else ""
    return head + mid + "相手：" + toi

def erabu_kw_imi(T, kw_toi_imi, toi, kyou, k=3, hi_de_shiboru=True):
    """②キーワード＋今の部品：キーワードで見つけた思い出を先に、足りない分を「意味で選ぶ部品」の結果で埋める。
    kw_toi_imi＝意味で選ぶ部品の結果（erabu_imi の戻り値）。"""
    R = erabu_kw(T, toi, kyou, k=k, hi_de_shiboru=hi_de_shiboru)
    for m in kw_toi_imi:
        if len(R) >= k: break
        if not any(r["fid"] == m["fid"] for r in R): R.append(m)
    return R[:k]

WAKU = 2   # 2語以上当たった出来事に、思い出の行を最大いくつ明け渡すか（12/16 固定試験で 0/1/2 を測って決めた）

def erabu_2dash(T, imi_result, toi, kyou, k=3, hi_de_shiboru=True, waku=None):
    """②'：意味で選ぶ部品の結果（erabu_imi の戻り値・足さない判断つき）が先、足りない分をキーワードで補う。
    ただし一言に2語以上当たった出来事（アオちゃん＋クリスマス など強い当たり）は、意味の部品が満杯でも、その出来事の思い出に waku 行を明け渡す。"""
    waku = WAKU if waku is None else waku
    kw = erabu_kw(T, toi, kyou, k=k, hi_de_shiboru=hi_de_shiboru)
    R = [dict(fid=m["fid"], date=m["date"], text=m["text"]) for m in imi_result][:k]
    strong = []
    if waku and kw and kw[0]["nterm"] >= 2:
        strong = [m for m in kw if m["ev"] == kw[0]["ev"]][:waku]
    if strong:
        R = [r for r in R if not any(r["fid"] == s["fid"] for s in strong)][:k - len(strong)]
        R += [dict(fid=m["fid"], date=m["date"], text=m["text"]) for m in strong]
    for m in kw:
        if len(R) >= k: break
        if not any(r["fid"] == m["fid"] for r in R): R.append(dict(fid=m["fid"], date=m["date"], text=m["text"]))
    return R[:k]

def erabu_shin(T, imi6, toi, kyou, mura, k=3, hi_de_shiboru=True):
    """頼み6の書き方用：②'で k 件選んだ物（強い当たりの枠つき）を先に、同じ出来事の行が1行にまとまって減った分は、さらに多め(2k件)に選んだ中の残りで補い、k 行に絞る。
    imi6＝意味で選ぶ部品の結果（2k 件ぶん・足さない判断つき）。"""
    import omoide_fmt
    first = erabu_2dash(T, imi6[:k], toi, kyou, k=k, hi_de_shiboru=hi_de_shiboru)
    more = erabu_2dash(T, imi6, toi, kyou, k=2 * k, hi_de_shiboru=hi_de_shiboru)
    return omoide_fmt.line_list(first + [m for m in more if not any(m["fid"] == f["fid"] for f in first)], mura, kyou)[:k]

def kw_gyou(pr, T, toi, kyou, hi_de_shiboru=True):
    """入力 pr（村人・場面・今日の3行のあとに思い出…）に、鍛える行7と同じ『キーワード：◯◯、◯◯』の行を今日の行の次へ入れる（表の語に反応した時だけ）。"""
    kw = keywords_of(T, toi, kyou, hi_de_shiboru=hi_de_shiboru)
    if not kw: return pr
    a = pr.split("\n", 3)
    return "\n".join(a[:3]) + "\nキーワード：" + "、".join(kw) + "\n" + a[3]
