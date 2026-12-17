# 頼み16（14:05の変更）：ユイの思い出に触れる世間話。帳面（思い出）にある1行だけを Gemini に渡し、村人同士がうれしそうにユイの事を話す台本を作る。
# 作り話の止め木：台本の数字は思い出の数字だけ／ほかの思い出にだけ出るカタカナ名（人・物）が出たら捨てる／答えの語(kotae)が入っていなければ捨てる。
import json, os, re, random, threading, itertools
import 作る_世間話 as S
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.environ.get("KAKARI_DATA", H), "世間話_台本_思い出.json"); LK = threading.Lock()
def _kata(t): return set(re.findall(r"[ァ-ヴー]{2,}", t))
def _all_kata():
    D = json.load(open(os.path.join(os.environ.get("KAKARI_DATA", H), "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]
    return set().union(*[_kata(m["text"]) for m in D])
def prompt(m, a, b):
    return ("動物の村の村人同士の、短い世間話の台本。全部作り物。\n" + S.STYLE + "\n"
            "ユイ（村によく来る人間の女の子・村人みんなが大好き）が前に村人に話した事：「" + m["text"] + "」（" + m["date"] + "）\n"
            "この事を、%s と %s がうれしそうに・楽しそうに話す。%s→%s→%s→%s の順に4つ・1つ30字くらいまで。\n" % (a, b, a, b, a, b) +
            "決まり：上の文に書いてある事だけを使う（日付・人・場所・物を足さない・変えない。細かく言わなくてよい）。ユイの悪口・からかい・ユイが困る話にしない。ゼブラの意地悪は相手の村人への軽いちょっかいまで。"
            "上の文をそのまま読み上げない。1つ目で軽く触れたら、あとは気持ち・相手への問いかけ・ちょっとした想像（「ユイ、喜んでたね」「次は誘ってくれるかな」）で返す。同じ言い方（『〜を聞けてうれしかった』など）をくり返さない。"
            "悲しい・つらい事・ユイが困っている事なら作らず {\"daihon\":[]}。かっこ（）は使わない。日本語だけ。\n"
            "違う言い方で2本。JSONだけ：{\"daihon\":[[{\"mura\":\"%s\",\"kotoba\":\"…\"},…4つ],…]}" % a)
def kensa(s, m, a, b, kata_all):
    if not isinstance(s, list) or len(s) != 4: return "形"
    seq = [x.get("mura") for x in s]; tx = [str(x.get("kotoba", "")).strip() for x in s]
    if seq != [a, b, a, b]: return "順番"
    if any(not t or len(t) > 40 for t in tx): return "長さ"
    j = "".join(tx); ng = re.compile(r"飼い主|内緒|うわさ|噂|お酒|ビール|死|殺|[（）()]|[A-Za-z]{3,}")
    if ng.search(j): return "言葉"
    if not set(re.findall(r"\d+", j)) <= set(re.findall(r"\d+", m["text"])): return "数字を足した"
    if (_kata(j) & kata_all) - _kata(m["text"]): return "ほかの思い出の名"
    if m.get("kotae") and m["kotae"] not in j and not any(w in j for w in re.findall(r"[ァ-ヴー]{2,}|[一-龥]{2,}", m["text"])): return "思い出に触れていない"
    if "ユイ" not in j: return "ユイが出ない"
    for mu in set(seq):
        if re.search({"ゼブラ": "僕|私", "タイガー": "俺|僕", "アオちゃん": "俺|私"}[mu], "".join(t for q, t in zip(seq, tx) if q == mu)): return "一人称"
    return None
def tsukuru(mems, pairs=None, tsuika=False):
    """思い出ごとに台本を作って OUT に足す。戻り値 (足した数, 捨てた理由)。"""
    ka = _all_kata(); add = []; why = {}
    for m in mems:
        for a, b in (pairs or random.sample([("タイガー", "ゼブラ"), ("ゼブラ", "アオちゃん"), ("アオちゃん", "タイガー")], 2)):
            r = S.gem(prompt(m, a, b)) or {}
            for s in r.get("daihon", []):
                w = kensa(s, m, a, b, ka)
                if w: why[w] = why.get(w, 0) + 1; continue
                add.append(dict(futari=[a, b], fid=m["fid"], text=m["text"], date=m["date"], tsuika=tsuika, kaiwa=[dict(mura=x["mura"], kotoba=x["kotoba"].strip()) for x in s]))
    with LK:
        D = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else []
        json.dump(D + add, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return len(add), why
def ushiro():
    """係の思い出が足された時に呼ぶ。まだ台本の無い、今日足された思い出だけを、返事を止めないよう別の糸で Gemini に頼む。"""
    D = json.load(open(os.path.join(os.environ.get("KAKARI_DATA", H), "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]
    aru = {(d["fid"], d.get("text")) for d in (json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else [])}
    new = [m for m in D if m.get("tsuika") and (m["fid"], m["text"]) not in aru]
    if new: threading.Thread(target=tsukuru, args=(new,), kwargs=dict(tsuika=True, pairs=[("タイガー", "ゼブラ"), ("ゼブラ", "アオちゃん"), ("アオちゃん", "タイガー")]), daemon=True).start()
    return len(new)
if __name__ == "__main__":
    D = json.load(open(os.path.join(H, "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]
    C = [m for m in D if m["date"] >= "2026-10-01" and m["text"].startswith("ユイは") and re.search(r"予定|行く|好き|買|作|褒め|約束|楽しみ|食べ|もら|できた|勝|合格", m["text"]) and not re.search(r"泣|怒|けが|病|失敗|負け|喧嘩|嫌", m["text"])]
    random.seed(16); C = random.sample(C, min(36, len(C)))
    if os.path.exists(OUT): os.remove(OUT)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(lambda m: tsukuru([m]), C))
    why = {}; [why.__setitem__(k, why.get(k, 0) + v) for _, w in R for k, v in w.items()]
    print("思い出", len(C), "台本", sum(n for n, _ in R), "捨てた", why)
