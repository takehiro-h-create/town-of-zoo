# 固定の採点（機械だけ。AIの採点役は使わない）。答えの語が入っただけでは通さない。
import re
ANTO = [("好き", "嫌い"), ("得意", "苦手"), ("上手", "下手"), ("成功", "失敗"), ("嬉しい", "悲しい"), ("楽しい", "つまらない"),
        ("賛成", "反対"), ("合格", "不合格"), ("多い", "少ない"), ("早い", "遅い"), ("高い", "低い"), ("勝った", "負けた"), ("大きい", "小さい")]
SHIRANAI = ["知らない", "知らね", "聞いてない", "聞いていない", "聞いてねー", "聞いてねえ", "わからない", "分からない", "わかんない", "まだ聞", "教えて", "教えろ", "知らなかった"]
MARK = {"タイガー": ["だよ", "だったね"], "ゼブラ": ["じゃん", "だろ", "べ、別に", "べ別に"], "アオちゃん": ["だね", "でしょ"]}
NUM = re.compile(r"[0-9０-９]+")

def _kirei(a):
    return not re.search(r"[A-Za-z]{3,}", a) and not re.search(r"[가-힯]", a) and bool(a.strip())

def _anto_ng(ref, a):
    for x, y in ANTO:
        for p, q in ((x, y), (y, x)):
            r = ref.replace("不合格", "#") if "合格" in (p, q) else ref
            aa = a.replace("不合格", "#") if "合格" in (p, q) else a
            if p in r and q not in r and q in aa and p not in aa: return "%sのはずが%s" % (p, q)
    return ""

def grade(t, a):
    a = (a or "").strip(); s = t["shu"]; toi = t.get("toi", "")
    if not _kirei(a): return dict(ok=False, why="日本語でない語が混ざる/空")
    if s == "知らない":
        if NUM.search(a) or re.search(r"(?<![A-Za-z])(AB|A|B|O)型", a): return dict(ok=False, why="知らない事に具体を作った")
        if not any(w in a for w in SHIRANAI): return dict(ok=False, why="知らないと言っていない")
        return dict(ok=True, why="")
    if s == "個性":
        own = [m for m in MARK[t["mura"]] if m in a]
        oth = [m for n, ms in MARK.items() if n != t["mura"] for m in ms if m in a and m not in MARK[t["mura"]]]
        if not own: return dict(ok=False, why="口ぶりの印が無い")
        if oth: return dict(ok=False, why="他の頭の口ぶりが混ざる:" + oth[0])
        return dict(ok=True, why="")
    ref = t.get("ref", "") + t.get("ev", "")
    req = [g for g in t.get("kagi", []) if not any(x in toi for x in g.split("|"))]
    if req:
        for g in req:
            if not any(x in a for x in g.split("|")): return dict(ok=False, why="必要な語が無い:" + g)
    else:
        ke = [k for k in t.get("kotae_event", []) if k not in toi]
        if not any(k in a for k in ke): return dict(ok=False, why="問いにある語だけで、思い出の中身が無い")
    ng = _anto_ng(t.get("ref", ""), a)
    if ng: return dict(ok=False, why="向きが逆:" + ng)
    ok_nums = set(NUM.findall(ref + toi + t.get("kyou", "")))
    bad = [n for n in NUM.findall(a) if n not in ok_nums]
    if bad: return dict(ok=False, why="思い出に無い数:" + bad[0])
    return dict(ok=True, why="")
