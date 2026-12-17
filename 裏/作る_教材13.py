# 頼み25：実験13の教材＝教材9（実験10の教材・10,224行）はそのまま＋「さっき：ユイ『…』／村人『…』」行つきの行を3つの形で足す。
# (ア) 指摘を受けて直す (イ) 相づち・聞き返しに続けて答える (ウ) さっき行があっても関係ない新しい話（引きずらない＝元の答えのまま）。
import json, re, os, sys, random, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import 作る_世間話 as S, saiten2
L = [json.loads(l) for l in open(os.path.join(H, "鍛える行9_送る分.jsonl"), encoding="utf-8")]
rnd = random.Random(25); mura = lambda r: re.search(r"村人：(\S+)", r["original_prompt"]).group(1)
aite = lambda r: r["original_prompt"].split("相手：")[-1].strip()
def sakki(r, yui, mu): p = r["original_prompt"]; i = p.rindex("\n相手："); return p[:i] + "\nさっき：ユイ『%s』／%s『%s』" % (yui, mura(r), mu) + p[i:]
def kae(r, t): p = r["original_prompt"]; return p[:p.rindex("相手：")] + "相手：" + t
mem = [r for r in L if "\n- " in r["original_prompt"]]; rnd.shuffle(mem)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
KUCHI = "タイガー=やさしいお姉さん（「〜だよ」「〜だったね」）／ゼブラ=意地悪だけど気がある男の子（「〜じゃん」「〜だろ」・照れると「べ、別に」）／アオちゃん=クールな猫（「〜だね」「〜でしょ」・ユイを「君」と呼ぶ・僕）"
F = os.path.join(H, "教材13_Geminiの答え.jsonl")
def ask(kind, rows):
    if kind == "ア":
        s = ("村人がさっき、ユイ（作り物の中学生）の思い出の好み・事柄を口にした。ユイは『それは前の話だよ、今は◯◯』と指摘する。村人は受けて『そうそう、今は◯◯だったね』の形で今の方を言う（言い張らない）。"
             "各組について：shiteki（ユイの指摘・◯◯は新しい物を作ってよい・20字くらい）、kotae（村人の返事・受けて今の方を言う・口ぶり・35字まで）。かっこ無し・日本語だけ。口ぶり：%s\nJSONだけ：{\"x\":[{\"i\":番号,\"shiteki\":\"…\",\"kotae\":\"…\"}]}\n\n" % KUCHI)
    else:
        s = ("村人がさっきユイ（作り物の中学生）に返事をした。ユイは短く聞き返す・相づちを打つ（『どうして？』『それで？』『ほんと？』『へえ、それから？』などばらばらに）。村人は自分のさっきの返事を受けて、思い出の行にある事で続ける（思い出に無い事は足さない・数字は行のまま・口ぶり・40字まで）。"
             "各組：toi（ユイの聞き返し）、kotae（村人の続き）。かっこ無し・日本語だけ。口ぶり：%s\nJSONだけ：{\"x\":[{\"i\":番号,\"toi\":\"…\",\"kotae\":\"…\"}]}\n\n" % KUCHI)
    for i, r in rows: s += "【%d】村人：%s\n%s\nユイ（さっき）：%s\n村人（さっき）：%s\n\n" % (i, mura(r), r["original_prompt"][r["original_prompt"].find("思い出"):r["original_prompt"].rindex("\n相手：")], aite(r), r["original_completion"])
    return S.gem(s)
if sys.argv[2:] == ["作る"]:
    done = {(json.loads(l)["k"], json.loads(l)["i"]) for l in open(F, encoding="utf-8")} if os.path.exists(F) else set()
    for kind, part in (("ア", mem[:N]), ("イ", mem[N:2 * N])):
        rows = [(i, r) for i, r in enumerate(part) if (kind, i) not in done]
        for k in range(0, len(rows), 20):
            r = ask(kind, rows[k:k + 20])
            if not r: time.sleep(30); continue
            with open(F, "a", encoding="utf-8") as f:
                for x in r.get("x", []): f.write(json.dumps(dict(x, k=kind), ensure_ascii=False) + "\n")
    print("Gemini 終わり")
if sys.argv[2:] == ["組む"]:
    src = open(os.path.join(H, "作る_教材8.py"), encoding="utf-8").read(); exec(src[src.index("NAMES"):src.index("\n", src.index("NAMES"))], globals())
    A = {(json.loads(l)["k"], json.loads(l)["i"]): json.loads(l) for l in open(F, encoding="utf-8")}
    add = []; why = {}
    def no(w): why[w] = why.get(w, 0) + 1
    for kind, part in (("ア", mem[:N]), ("イ", mem[N:2 * N])):
        for i, r in enumerate(part):
            x = A.get((kind, i)); m = mura(r)
            if not x: no("答え無し"); continue
            t = str(x.get("shiteki" if kind == "ア" else "toi", "")).strip(); a = str(x.get("kotae", "")).strip()
            if not t or not a or len(a) > 60 or not saiten2._kirei(a + t) or re.search(r"[（）()A-Za-z]", a + t): no("字"); continue
            if any(n in a + t for n in NAMES): no("本名"); continue
            if m == "ゼブラ" and not re.search(r"じゃん|だろ|別に", a) or m == "アオちゃん" and not re.search(r"だね|でしょ", a): no("口ぶり"); continue
            if kind == "イ" and not set(re.findall(r"\d+", a)) <= set(re.findall(r"\d+", r["original_prompt"] + r["original_completion"])): no("数字を足した"); continue
            add.append(dict(k=kind, original_prompt=kae(dict(original_prompt=sakki(r, aite(r), r["original_completion"])), t), original_completion=a))
    ws = mem[2 * N:3 * N]                         # ウ：別の行のやりとりを『さっき』に置くだけ（答えは元のまま＝引きずらない）
    for j, r in enumerate(ws):
        o = mem[-1 - j]
        if mura(o) != mura(r): o = next((z for z in mem[::-1] if mura(z) == mura(r) and z is not r), o)
        add.append(dict(k="ウ", original_prompt=sakki(r, aite(o), o["original_completion"]), original_completion=r["original_completion"]))
    import 洗う_試験の漏れ as W
    bg = lambda t: {t[k:k + 2] for k in range(len(t) - 1)}
    q = open(os.path.join(H, "測る_見せ場.py"), encoding="utf-8").read(); MI = eval(q[q.index("Q = [") + 4:q.index("]", q.index("Q = [")) + 1])
    T = [x["toi"] for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))] + [x["toi"] for x in json.load(open(os.path.join(H, "覚えてる試験.json"), encoding="utf-8"))]
    P = json.load(open(os.path.join(H, "人の問い_1216.json"), encoding="utf-8")); P = [x["hitokoto"] for x in (P["件"] if isinstance(P, dict) else P) if x.get("hitokoto")]
    def nita(a):
        a = W.norm(a); ba = bg(a)
        return any((len(a) >= 5 and (W.norm(b) in a or a in W.norm(b))) or (ba and len(ba & bg(W.norm(b))) / len(ba | bg(W.norm(b))) >= 0.6) for b in MI + T + P)
    n0 = len(add); add = [r for r in add if not nita(aite(r))]
    import collections; print("足す行", dict(collections.Counter(r["k"] for r in add)), "捨てた", why, "似た一言で外した", n0 - len(add))
    json.dump(add, open(os.path.join(H, "さっきの行_教材13.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(H, "鍛える行13_送る分.jsonl"), "w", encoding="utf-8") as f:
        for r in L + [dict(original_prompt=r["original_prompt"], original_completion=r["original_completion"]) for r in add]: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("教材13 行", len(L) + len(add))
