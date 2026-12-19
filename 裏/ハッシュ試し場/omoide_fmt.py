# 思い出の行の書き方（12/16 頼み6）。入力に入れる前に、プログラムで①同じ出来事の行を1行にまとめた物へ ②村人の呼び方を名前にそろえて
# ③年月日を今日から数えた言い方に、直す。AIには計算させない。まとめ行は 思い出_まとめ.json（作る_思い出まとめ.py）。無ければ元の行のまま。
import os, re, json, datetime
H = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("KAKARI_DATA", H)
GYOJI = {(12, 25): "クリスマス", (12, 24): "クリスマスイブ", (12, 31): "大晦日", (1, 1): "元日", (2, 14): "バレンタインデー", (3, 3): "ひな祭り", (7, 7): "七夕", (10, 31): "ハロウィン", (2, 3): "節分"}
_G = None
def _groups():
    global _G
    if _G is None:
        p = os.path.join(DATA, "思い出_まとめ.json"); _G = {}
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                for g in json.load(f)["件"]:
                    for fid in g["fids"]: _G[fid] = g
    return _G

def reload():
    global _G
    _G = None

def namae(text):
    """村人の呼び方を名前にそろえる（12/16 作者11:51『アオちゃんが自分をアオちゃんと呼んでOK』＝「あなた」には直さない）。短い『アオ』→アオちゃん。名前の一部（アオイ 等）は触らない。"""
    return re.sub(r"アオ(?![ァ-ヶ一-龥ちゃ])", "アオちゃん", text)

def _rel(d, k, md):
    n = (k - d).days
    if n == 0: return "今日"
    if n == 1: return "昨日"
    if 2 <= n <= 6: return "%d日前（%s）" % (n, md)
    if 7 <= n <= 13: return "先週（%s）" % md
    if 14 <= n <= 27: return "%d週間前（%s）" % (n // 7, md)
    if n == -1: return "明日"
    if -6 <= n <= -2: return "%d日後（%s）" % (-n, md)
    if -13 <= n <= -7: return "来週（%s）" % md
    if -27 <= n <= -14: return "%d週間後（%s）" % (-n // 7, md)
    if n < 0:
        m = (d.year - k.year) * 12 + d.month - k.month
        return "来月（%s）" % md if m == 1 else "%dか月後（%s）" % (m, md) if 2 <= m <= 11 else None
    m = (k.year - d.year) * 12 + k.month - d.month
    return "先月（%s）" % md if m == 1 else "%dか月前（%s）" % (m, md)

def iikae(text, kyou):
    k = datetime.date.fromisoformat(kyou); gy = "|".join(sorted(set(GYOJI.values()), key=len, reverse=True))
    def full(m):
        y, mo, da = int(m[1]), int(m[2]), int(m[3])
        try: d = datetime.date(y, mo, da)
        except ValueError: return m[0]
        md = "%d月%d日" % (mo, da); g = m[4]; ny = k.year - y
        if ny >= 2 or ny == 1:
            base = ("%d年前" % ny) if ny >= 2 else "去年"
            return "%sの%s（%s）" % (base, g or GYOJI.get((mo, da), ""), md) if (g or GYOJI.get((mo, da))) else "%sの%s" % (base, md)
        r = _rel(d, k, md)
        return (r + ("の" + g if g else "")) if r else m[0]
    text = re.sub(r"(\d{4})年(\d{1,2})月(\d{1,2})日(?:の?(%s))?" % gy, full, text)
    def yr(m):
        ny = k.year - int(m[1]); return "%d年前" % ny if ny >= 2 else "去年" if ny == 1 else "今年" if ny == 0 else m[0]
    text = re.sub(r"(\d{4})年(?!\d{0,2}月)", yr, text)
    def bare(m):
        g = GYOJI.get((int(m[1]), int(m[2])))
        return m[0] if not g or m[3] else "%s（%s）" % (g, m[0])
    return re.sub(r"(?<![\d年（])(\d{1,2})月(\d{1,2})日(?!\d)(の?(?:%s))?" % gy, bare, text)

def line_list(mem, mura, kyou):
    """選ばれた思い出（fid・date・text の並び）→ 同じまとめの行は最初の1行だけ残し、まとめ文を 名前そろえ・今日から数えた日付 にして返す。"""
    G = _groups(); out = []; seen = set()
    for m in mem:
        g = G.get(m["fid"])
        if g:
            if g["id"] in seen: continue
            seen.add(g["id"]); t = g["text"]
        else: t = m["text"]
        out.append(dict(m, text=iikae(namae(t), kyou)))
    return out

_Y = "月火水木金土日"
def zettai(text, hi):
    """『来週の土曜』『明日』のような相対の言い方を、話した日(hi)からの年月日（2026年12月26日の書き方）に直す。あとで iikae が今日から数え直す。"""
    d = datetime.date.fromisoformat(hi); mon = d - datetime.timedelta(days=d.weekday()); ymd = lambda x: "%d年%d月%d日" % (x.year, x.month, x.day)
    def wk(m):
        w, y = m[1], _Y.index(m[2])
        if w == "今度": x = d + datetime.timedelta(days=(y - d.weekday()) % 7 or 7)
        else: x = mon + datetime.timedelta(days={"今週": 0, "来週": 7, "再来週": 14}[w] + y)
        return ymd(x)
    text = re.sub(r"(今度|今週|来週|再来週)の([月火水木金土日])曜日?", wk, text)
    for w, n in (("明後日", 2), ("明日", 1), ("一昨日", -2), ("昨日", -1), ("今日", 0)): text = text.replace(w, ymd(d + datetime.timedelta(days=n)))
    return text

def kakko_otosu(a):
    """返事の後始末：思い出の行の添え書き（クリスマス（12月25日））のかっこが声に出た時、かっこの中を落とす（全角・半角）。鍛え直しは要らない。"""
    return re.sub(r"\s*[（(][^）)]*[）)]", "", a)
