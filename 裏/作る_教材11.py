# 頼み20直し（作者17:53）：風景の行を、ユイ本人の思い出（今の村の思い出の行）で作る。この頭脳はユイ一人の物。
# 1) Gemini：10枚それぞれ、ユイがその行事を言う一言を15（3頭×5・言い方ばらばら） 2) 係と同じ探し方で思い出3行＋キーワード行を引いて入力を組む（複製の置き場・外へ出ない）
# 3) Gemini：返事＝まず受けて、入力の思い出の行にあるその行事の事を『いつ・初めて』を落とさず1つ／その行事の思い出が無ければ作り話をせず今の気持ち。
import json, re, os, sys, time, shutil, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import 作る_世間話 as S
GY = {"クリスマス": "2026-12-25", "誕生日": "2026-10-15", "お正月": "2027-01-01", "合格": "2027-03-10", "卒業": "2027-03-15", "夏祭り": "2027-08-15", "ハロウィン": "2026-10-31", "雪": "2027-01-20", "入学": "2027-04-07", "花見": "2027-04-03"}
GW = {"クリスマス": "クリスマス|12月25日|サンタ", "誕生日": "誕生日|10月15日", "お正月": "お正月|元日|初詣", "合格": "合格", "卒業": "卒業", "夏祭り": "夏祭り|お祭り", "ハロウィン": "ハロウィン", "雪": "雪", "入学": "入学", "花見": "花見|桜"}
KUCHI = {"タイガー": "やさしいお姉さん（語尾「〜だよ」「〜だったね」）", "ゼブラ": "意地悪だけど気がある男の子（語尾「〜じゃん」「〜だろ」・照れると「べ、別に」）", "アオちゃん": "クールな猫（語尾「〜だね」「〜でしょ」・ユイを「君」と呼ぶ・一人称は僕）"}
F1 = os.path.join(H, "教材11_一言.json"); F2 = os.path.join(H, "教材11_入力.json"); F3 = os.path.join(H, "教材11_返事.jsonl")
step = sys.argv[1]
if step == "一言":
    p = ("動物の村（タイガー・ゼブラ・アオちゃん）で、中学2年の女の子ユイ（作り物）が、村の風景が行事に変わった時に村人へ話しかける一言を作ります。\n"
         "行事：%s。各行事について、村人ごとに5つずつ（計15）。言い方をばらばらに（同意・気持ち・呼びかけ・誘い・つぶやき）。5つのうち3つは、その村人とその行事を一緒に過ごす事や、ユイ自身のその行事の思い出（いつ・初めて）につながる言い方に（例の型：『〇〇と××だね』『××って言えば…』）。村人の名前を呼ぶのは一部だけ。20字くらい。かっこは使わない。日本語だけ。\n"
         "JSONだけ：{\"行事名\":{\"タイガー\":[5つ],\"ゼブラ\":[5つ],\"アオちゃん\":[5つ]}, …}" % "・".join(GY))
    r = S.gem(p); json.dump(r, open(F1, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print({g: sum(len(v) for v in r.get(g, {}).values()) for g in GY})
if step == "入力":
    SB = tempfile.mkdtemp(prefix="kyo11_")
    for f in os.listdir(H):
        if f.startswith(("思い出.json", "思い出_まとめ.json", "キーワード表.json", "思い出_埋め込み")): shutil.copy(os.path.join(H, f), SB)
    os.environ["KAKARI_DATA"] = SB; os.environ["KAKARI_SOTO"] = "0"; sys.argv = ["kakari.py"]
    import kakari, omoide, omoide_kw
    kakari._ready(); out = []
    for g, d in json.load(open(F1, encoding="utf-8")).items():
        for m, ts in d.items():
            for t in ts:
                mem = kakari._sagasu(m, t, GY[g]); pr = omoide.nyuryoku(m, t, GY[g], mem=mem)
                if kakari.SHIN and kakari.KWGYOU: pr = omoide_kw.kw_gyou(pr, kakari.S["kw"], t, GY[g])
                out.append(dict(g=g, mura=m, toi=t, prompt=pr))
    json.dump(out, open(F2, "w", encoding="utf-8"), ensure_ascii=False, indent=1); shutil.rmtree(SB); print("入力", len(out))
if step == "返事":
    X = json.load(open(F2, encoding="utf-8")); done = {json.loads(l)["i"] for l in open(F3, encoding="utf-8")} if os.path.exists(F3) else set()
    todo = [i for i in range(len(X)) if i not in done]
    for k in range(0, len(todo), 15):
        s = ("動物の村の村人が、ユイ（作り物の中学生）に返す一言を書きます。村の風景が行事に変わった場面。\n書き方：①まずユイの言葉を受ける短い一言 ②入力の『思い出』の行の中に、その行事の思い出があれば、それを1つ『いつ』『初めて』などの言葉を落とさずに言う（数字・名前は行のまま・行に無い事は足さない）。"
             "その行事の思い出が行に無ければ、作り話をせず、行事を喜ぶ今の気持ちだけ。口ぶりを守る。40字くらいまで。かっこは使わない。日本語だけ。同じ文を使い回さず毎回ちがう言い回しで。\n口ぶり：%s\nJSONだけ：{\"henji\":[{\"i\":番号,\"kotae\":\"…\"}]}\n\n" % "／".join("%s=%s" % x for x in KUCHI.items()))
        for i in todo[k:k + 15]: s += "【%d】行事：%s\n%s\n\n" % (i, X[i]["g"], X[i]["prompt"])
        r = S.gem(s)
        if not r: time.sleep(30); continue
        with open(F3, "a", encoding="utf-8") as f:
            for x in r.get("henji", []): f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print("返事", sum(1 for _ in open(F3)))
if step == "組む":
    import saiten2, 洗う_試験の漏れ as W
    X = json.load(open(F2, encoding="utf-8")); A = {}
    for l in open(F3, encoding="utf-8"):
        x = json.loads(l)
        if isinstance(x.get("i"), int) and x["i"] < len(X): A[x["i"]] = str(x.get("kotae", "")).strip()
    src = open(os.path.join(H, "作る_教材8.py"), encoding="utf-8").read(); exec(src[src.index("NAMES"):src.index("\n", src.index("NAMES"))], globals())
    q = open(os.path.join(H, "測る_見せ場.py"), encoding="utf-8").read(); MI = eval(q[q.index("Q = [") + 4:q.index("]", q.index("Q = [")) + 1])
    T = [x["toi"] for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))]
    P = json.load(open(os.path.join(H, "人の問い_1216.json"), encoding="utf-8")); P = [x["hitokoto"] for x in (P["件"] if isinstance(P, dict) else P) if x.get("hitokoto")]
    bg = lambda t: {t[k:k + 2] for k in range(len(t) - 1)}
    def nita(a, B):
        a = W.norm(a); ba = bg(a)
        return any((len(a) >= 5 and (W.norm(b) in a or a in W.norm(b))) or (ba and len(ba & bg(W.norm(b))) / len(ba | bg(W.norm(b))) >= 0.6) for b in B)
    rows = []; why = {}; seen = set()
    def no(w): why[w] = why.get(w, 0) + 1
    for i, a in sorted(A.items()):
        x = X[i]; m = x["mura"]; p = x["prompt"]
        mem = "\n".join(l for l in p.split("\n") if l.startswith("- "))
        ev = [l for l in mem.split("\n") if re.search(GW[x["g"]], l)]
        if not a or a in seen: no("空・同じ返事"); continue
        if len(a) > 60 or not saiten2._kirei(a) or re.search(r"[（）()A-Za-z]", a): no("字"); continue
        if any(n in a + x["toi"] for n in NAMES): no("本名"); continue
        if m == "ゼブラ" and not re.search(r"じゃん|だろ|別に", a) or m == "アオちゃん" and not re.search(r"だね|でしょ", a): no("口ぶり"); continue
        if re.search(r"\d{4}-\d\d-\d\d", a): no("日付をそのまま言った"); continue
        if not set(re.findall(r"\d+", a)) <= set(re.findall(r"\d+", p)): no("数字を足した"); continue
        if ev:
            ws = set(re.findall(r"初めて|\d+年前|去年|[小中]\d|\d+歳|" + GW[x["g"]], " ".join(ev)))
            if ws and not any(w in a for w in ws): no("いつ・初めてを落とした"); continue
        if nita(x["toi"], MI + T + P): no("試験に似た一言"); continue
        rows.append(dict(g=x["g"], mura=m, omoide_ari=bool(ev), original_prompt=p, original_completion=a)); seen.add(a)
    import collections
    c = collections.Counter(r["g"] for r in rows); print("行事ごと", dict(c), "捨てた", why)
    n = min(c.values()); out = []
    for g in GY:      # 思い出のある行を先に・3頭が順番に出るように選ぶ
        rs = sorted([r for r in rows if r["g"] == g], key=lambda r: not r["omoide_ari"]); pick = []
        while len(pick) < n:
            for m in KUCHI:
                c2 = [r for r in rs if r["mura"] == m and r not in pick]
                if c2 and len(pick) < n: pick.append(c2[0])
        out += pick
    json.dump(out, open(os.path.join(H, "風景の行_教材11.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    B = [json.loads(l) for l in open(os.path.join(H, "鍛える行9_送る分.jsonl"), encoding="utf-8")]
    with open(os.path.join(H, "鍛える行11_送る分.jsonl"), "w", encoding="utf-8") as f:
        for r in B + [dict(original_prompt=r["original_prompt"], original_completion=r["original_completion"]) for r in out]: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("そろえた", n, "×10 =", len(out), "思い出あり", sum(r["omoide_ari"] for r in out), "教材11 行", len(B) + len(out))
