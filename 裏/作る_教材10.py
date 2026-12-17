# 頼み20：教材10＝教材9（鍛える行9_送る分）＋「風景が変わる言葉」の行。作品の作りとして表に出して教える（作者17:5x）。
# 10の行事（晴れ以外の風景10枚）× 各12行＝120行。ユイがその行事を言う→村人がまず受けて、行事にまつわる思い出を『いつ・初めて』を落とさず1つ。
# 思い出の行は Gemini が作り物で毎回ちがう中身に。12行のうち3行は関係する思い出なし→作り話をせず今の気持ち。同じ返事の文は2回出さない。
import json, re, os, sys, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import 作る_世間話 as S, saiten2, omoide
H = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(H, "教材10_Geminiの答え.jsonl")
GY = {"クリスマス": "12-25", "誕生日": "10-15", "お正月": "01-01", "合格": "03-10", "卒業": "03-15", "夏祭り": "08-15", "ハロウィン": "10-31", "雪": "01-20", "入学": "04-07", "花見": "04-03"}
KUCHI = {"タイガー": "やさしいお姉さん（語尾「〜だよ」「〜だったね」）", "ゼブラ": "意地悪だけど気がある男の子（語尾「〜じゃん」「〜だろ」・照れると「べ、別に」）", "アオちゃん": "クールな猫（語尾「〜だね」「〜でしょ」・ユイを「君」と呼ぶ・一人称は僕）"}
MURA = list(KUCHI)
def prompt(g, k):
    return ("動物の村（タイガー・ゼブラ・アオちゃん）で、人間の女の子ユイ（中学2年・作り物の人物）が村人に話しかけます。村の風景が『%s』に変わった場面です。全部作り物。本当の人の名前は使わない。\n" % g +
            "12組作って。各組：mura（%s のどれか・4組ずつ）、omoide（ユイが前に村人に話した思い出の1行・『%s』にまつわる・『いつ（何年前・去年・何歳の時など）』を入れ、半分くらいは『初めて』の事。12組とも中身をばらばらに）、" % ("・".join(MURA), g) +
            "toi（ユイが『%s』の事を言う一言・言い方をばらけさせる・同意や気持ちを言う形を多めに・20字くらい）、kotae（村人の返事：まずユイの言葉を受ける短い一言→omoide の事を『いつ』『初めて』を落とさずに1つ・omoide に無い事は足さない・口ぶりを守る・40字くらいまで）。\n" % g +
            "うち 3組は nashi:true にして omoide は空、kotae は作り話をせず今の気持ちだけ（『%s』を喜ぶ・受ける）。\n口ぶり：%s\n" % (g, "／".join("%s=%s" % x for x in KUCHI.items())) +
            "かっこ（）は使わない。日本語だけ。JSONだけ：{\"kumi\":[{\"mura\":\"…\",\"omoide\":\"…\",\"nashi\":false,\"toi\":\"…\",\"kotae\":\"…\"}]}\n")
if sys.argv[1] == "作る":
    done = {json.loads(l)["g"] for l in open(AN, encoding="utf-8")} if os.path.exists(AN) else set(); n = 0
    for g in GY:
        if g in done: continue
        r = S.gem(prompt(g, 12)); n += 1
        if not r: print(g, "答え無し"); time.sleep(30); continue
        with open(AN, "a", encoding="utf-8") as f: f.write(json.dumps({"g": g, "kumi": r.get("kumi", [])}, ensure_ascii=False) + "\n")
    print("Gemini", n, "回")
if sys.argv[1] == "組む":
    D = json.load(open(os.path.join(H, "思い出.json"), encoding="utf-8"))["murabito"]
    FM = [m for v in D.values() for m in v["omoide"]]; rnd = random.Random(20)
    src = open(os.path.join(H, "作る_教材8.py"), encoding="utf-8").read(); exec(src[src.index("NAMES"):src.index("\n", src.index("NAMES"))], globals())
    seen = set(); rows = []; why = {}
    def no(w): why[w] = why.get(w, 0) + 1
    for l in open(AN, encoding="utf-8"):
        x = json.loads(l); g = x["g"]; nk = 0
        for k in x["kumi"]:
            m, t, a, om, ns = k.get("mura"), str(k.get("toi", "")).strip(), str(k.get("kotae", "")).strip(), str(k.get("omoide", "")).strip(), bool(k.get("nashi"))
            if m not in KUCHI or not t or not a or (not ns and not om): no("形"); continue
            if a in seen: no("同じ返事"); continue
            if len(a) > 60 or not saiten2._kirei(a + t + om) or re.search(r"[（）()A-Za-z]", a + t + om): no("字"); continue
            if any(n in a + t + om for n in NAMES): no("本名"); continue
            if m == "ゼブラ" and not re.search(r"じゃん|だろ|別に", a) or m == "アオちゃん" and not re.search(r"だね|でしょ", a): no("口ぶり"); continue
            if not ns:
                ws = re.findall(r"初めて|\d+年前|去年|一昨年|\d+歳|小学\d年|小\d|中1", om)
                if ws and not any(w in a for w in ws): no("いつ・初めてを落とした"); continue
            import datetime as dt
            kyou = ("2026-" if GY[g] >= "09" else "2027-") + GY[g]; k0 = dt.date.fromisoformat(kyou); s0 = dt.date(2026, 9, 1)
            d0 = (s0 + dt.timedelta(days=rnd.randint(0, (k0 - s0).days - 1))).isoformat()
            mem = rnd.sample([f for f in FM if f["date"] <= kyou and not re.search(g, f["text"])], 2)
            mem = [dict(date=f["date"], text=f["text"]) for f in mem] + ([] if ns else [dict(date=d0, text=om)])
            rnd.shuffle(mem)
            p = omoide.nyuryoku(m, t, kyou, mem=sorted(mem, key=lambda z: z["date"], reverse=True))
            rows.append(dict(original_prompt=p, original_completion=a, g=g)); seen.add(a); nk += 1
    import collections; print("行事ごとの行", dict(collections.Counter(r["g"] for r in rows)), "捨てた", why)
    # 11枚×同じ数：一番少ない行事の数にそろえる
    c = min(collections.Counter(r["g"] for r in rows).values()); out = []
    for g in GY: out += [r for r in rows if r["g"] == g][:c]
    import 洗う_試験の漏れ as W
    bg = lambda t: {t[k:k + 2] for k in range(len(t) - 1)}
    MI = json.load(open(os.path.join(H, "測定_見せ場_実験6.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "測定_見せ場_実験6.json")) else []
    q = open(os.path.join(H, "測る_見せ場.py"), encoding="utf-8").read(); MI = eval(q[q.index("Q = [") + 4:q.index("]", q.index("Q = [")) + 1])
    T = [x["toi"] for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))]
    P = json.load(open(os.path.join(H, "人の問い_1216.json"), encoding="utf-8")); P = [x["hitokoto"] for x in (P["件"] if isinstance(P, dict) else P) if x.get("hitokoto")]
    def nita(a, B):
        a = W.norm(a); ba = bg(a)
        return any((len(a) >= 5 and (W.norm(b) in a or a in W.norm(b))) or (ba and len(ba & bg(W.norm(b))) / len(ba | bg(W.norm(b))) >= 0.6) for b in B)
    n0 = len(out); out = [r for r in out if not nita(r["original_prompt"].split("相手：")[-1].strip(), MI + T + P)]
    print("そろえた数", c, "×10 →", n0, "似た一言で外した", n0 - len(out), "→", len(out))
    B = [json.loads(l) for l in open(os.path.join(H, "鍛える行9_送る分.jsonl"), encoding="utf-8")]
    json.dump(out, open(os.path.join(H, "風景の行_教材10.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(H, "鍛える行10_送る分.jsonl"), "w", encoding="utf-8") as f:
        for r in B + [dict(original_prompt=r["original_prompt"], original_completion=r["original_completion"]) for r in out]: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("教材10 行", len(B) + len(out), "本名", sum(any(n in r["original_prompt"] + r["original_completion"] for n in NAMES) for r in out), "同じ返事", len(out) - len({r["original_completion"] for r in out}))
