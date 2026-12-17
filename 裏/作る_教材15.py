# 実験15の教材の案（走らせない）：実験13の教材＋「気持ちを直に聞く問い」の行。思い出3行つきの今の行の『相手』を気持ちの問いに替え、
# Gemini が3頭の口ぶりで「気持ちを答える＋思い出を1つ添える」返事を書く。似た一言（試験・見せ場・人の問い・気持ちの15本）・本名は外す。
import json, re, os, sys, random, time, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import 作る_世間話 as S, saiten2, 洗う_試験の漏れ as W
L = [json.loads(l) for l in open(os.path.join(H, "鍛える行13_送る分.jsonl"), encoding="utf-8")]
mura = lambda r: re.search(r"村人：(\S+)", r["original_prompt"]).group(1)
mem = [r for r in L if "\n- " in r["original_prompt"] and "さっき：" not in r["original_prompt"]]; rnd = random.Random(15); rnd.shuffle(mem)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300; F = os.path.join(H, "教材15_Geminiの答え.jsonl")
KUCHI = "タイガー=やさしいお姉さん（「〜だよ」「〜だったね」）／ゼブラ=意地悪だけど気がある男の子（「〜じゃん」「〜だろ」・照れると「べ、別に」）／アオちゃん=クールな猫（「〜だね」「〜でしょ」・ユイを「君」と呼ぶ・僕）"
if sys.argv[2:] == ["作る"]:
    done = {json.loads(l)["i"] for l in open(F, encoding="utf-8")} if os.path.exists(F) else set()
    rows = [(i, r) for i, r in enumerate(mem[:N]) if i not in done and (not os.environ.get("MURA_DAKE") or mura(r) == os.environ["MURA_DAKE"])]
    for k in range(0, len(rows), 20):
        s = ("ユイ（作り物の中学生）が村人に気持ちを直に聞く一言を作り、村人の返事を書きます。各組で：toi＝気持ちを聞く一言（例の形：寂しかった？／会いたかった？／私のことどう思ってる？／どこが好き？／ずっと一緒にいてくれる？ など、毎回言い方を変える・15字まで）、"
             "kotae＝村人の返事（まず問いに気持ちで答える、次に下の思い出の行から1つだけ添える・思い出に無い事や数字は足さない・口ぶり・45字まで）。かっこ無し・日本語だけ。口ぶり：%s\nJSONだけ：{\"x\":[{\"i\":番号,\"toi\":\"…\",\"kotae\":\"…\"}]}\n\n" % KUCHI)
        for i, r in rows[k:k + 20]: s += "【%d】村人：%s\n%s\n\n" % (i, mura(r), "\n".join(re.findall(r"\n(- .+)", r["original_prompt"])))
        r = S.gem(s)
        if not r: time.sleep(30); continue
        with open(F, "a", encoding="utf-8") as f:
            for x in r.get("x", []): f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print("Gemini 終わり")
if sys.argv[2:] == ["組む"]:
    src = open(os.path.join(H, "作る_教材8.py"), encoding="utf-8").read(); exec(src[src.index("NAMES"):src.index("\n", src.index("NAMES"))], globals())
    A = {json.loads(l)["i"]: json.loads(l) for l in open(F, encoding="utf-8")}
    bg = lambda t: {t[k:k + 2] for k in range(len(t) - 1)}
    q = open(os.path.join(H, "測る_見せ場.py"), encoding="utf-8").read(); MI = eval(q[q.index("Q = [") + 4:q.index("]", q.index("Q = [")) + 1])
    T = [x["toi"] for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))] + [x["toi"] for x in json.load(open(os.path.join(H, "覚えてる試験.json"), encoding="utf-8"))] + [x["q"] for x in json.load(open(os.path.join(H, "測定_気持ちの問い_実験13.json"), encoding="utf-8"))]
    P = json.load(open(os.path.join(H, "人の問い_1216.json"), encoding="utf-8")); P = [x["hitokoto"] for x in (P["件"] if isinstance(P, dict) else P) if x.get("hitokoto")]
    def nita(a):
        a = W.norm(a); ba = bg(a)
        return any((len(a) >= 4 and (W.norm(b) in a or a in W.norm(b))) or (ba and len(ba & bg(W.norm(b))) / len(ba | bg(W.norm(b))) >= 0.6) for b in MI + T + P)
    add = []; why = collections.Counter()
    for i, r in enumerate(mem[:N]):
        x = A.get(i); m = mura(r)
        if not x: why["答え無し"] += 1; continue
        t, a = str(x.get("toi", "")).strip(), str(x.get("kotae", "")).strip()
        if not t or not a or len(a) > 60 or not saiten2._kirei(a + t) or re.search(r"[（）()A-Za-z]", a + t): why["字"] += 1; continue
        if any(n in a + t for n in NAMES): why["本名"] += 1; continue
        if re.search(r"(^|[。、])私", a) and m != "タイガー": why["一人称"] += 1; continue
        if m == "ゼブラ" and not re.search(r"じゃん|だろ|別に", a) or m == "アオちゃん" and not re.search(r"だね|でしょ", a): why["口ぶり"] += 1; continue
        if not set(re.findall(r"\d+", a)) <= set(re.findall(r"\d+", r["original_prompt"])): why["数字を足した"] += 1; continue
        if nita(t): why["似た一言"] += 1; continue
        if sum(1 for z in add if mura(z) == m) >= int(os.environ.get("CAP", "999")): why["3頭を揃えた"] += 1; continue
        p = r["original_prompt"]; add.append(dict(original_prompt=p[:p.rindex("相手：")] + "相手：" + t, original_completion=a))
    print("足す行", len(add), "外した", dict(why), "3頭", collections.Counter(mura(r) for r in add))
    json.dump(add, open(os.path.join(H, "気持ちの行_教材15.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(H, "鍛える行15_送る分.jsonl"), "w", encoding="utf-8") as f:
        for r in L + add: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("教材15 行", len(L) + len(add)); [print(" ", re.search(r"村人：(\S+)", r["original_prompt"]).group(1), r["original_prompt"].split("相手：")[-1], "→", r["original_completion"]) for r in add[:4]]
