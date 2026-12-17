# 頼み24 イ'（書く時に結ぶ）：整理で足す新しい行に、関係する古い行（同じ行事・相手・日付・同じ好みの事柄）があれば、その事を1文だけ添える。
# 古い行は消さない・書き換えない（添えるのは新しい行の側だけ）。候補は手元で3つ選び、大きいAI（Gemini）が「どれを添えるか・添えないか」を決めて1文を書く。
import json, re, os
TOK = lambda t: set(re.findall(r"[一-龥]{2,}|[ァ-ヴー]{2,}|\d+月\d+日", t)) - {"ユイ", "今日", "予定", "一番", "好き"}
SUKI = re.compile(r"好き|お気に入り|宝物|一番")
def kouho(new, old, k=3):
    """古い行（{id,text}）から、新しい行と語を共有する物を多い順に k 個。好みの行なら、同じ『◯◯の好きな△△』の事柄を先に。"""
    t = TOK(new); sc = []
    for o in old:
        s = len(TOK(o["text"]) & t)
        if SUKI.search(new) and SUKI.search(o["text"]):
            m = re.search(r"好きな(\S{1,6}?)[はが、]", new); s += 2 * bool(m and m.group(1) in o["text"])
        if s: sc.append((s, o))
    return [o for s, o in sorted(sc, key=lambda x: -x[0])[:k]]
def prompt(items):
    s = ("ユイ（作り物の中学生）の思い出帳に、新しい行を足します。各新しい行について、下の『古い行』の中に、同じ出来事・同じ行事・同じ相手との関係、または同じ事柄の好みが前と変わった物があれば、その古い行の事を1文だけ新しい行の後ろに添えてください。"
         "好みが変わった時は『今は◯◯が好き。前は△△が好きだった。』のように前と今が分かる形に。関係が薄い時・どれも違う時は添えない（soe は null）。"
         "添える文の日付・数字・名前は古い行のまま。古い行に無い事は書かない。新しい行の文はそのまま残す。JSONだけ：{\"kekka\":[{\"i\":番号,\"soe\":古い行の番号かnull,\"bun\":\"新しい行＋添えた1文（添えない時は新しい行そのまま）\"}]}\n\n")
    for i, (new, ks) in enumerate(items):
        s += "【%d】新しい行：%s\n" % (i, new) + "".join("  古い行%d：%s\n" % (j, o["text"]) for j, o in enumerate(ks)) + "\n"
    return s
def soeru(news, old, ask):
    items = [(n, kouho(n, old)) for n in news]; r = ask(prompt(items)) or {}; out = []
    for i, (n, ks) in enumerate(items):
        x = next((x for x in r.get("kekka", []) if x.get("i") == i), {}); j = x.get("soe")
        o = ks[j] if isinstance(j, int) and 0 <= j < len(ks) else None; b = str(x.get("bun") or n).strip()
        if o is None or not b.startswith(n.rstrip("。")[:10]): b = n if o is None else b
        bad = o is not None and not set(re.findall(r"\d+", b)) <= set(re.findall(r"\d+", n + o["text"]))     # 今の止め木：数字は元の行どうしのまま
        out.append(dict(new=n, kouho=[k["id"] for k in ks], soe=o["id"] if o else None, bun=n if bad else b, suji_dame=bad))
    return out
