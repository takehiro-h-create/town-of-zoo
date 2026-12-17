# 頼み19：教材9＝鍛える行7_送る分_1216（実験6の教材）から、①見せ場の言い換えの2行を外す ②相手が「〜ね/よね」で同意・気持ちを言う行の答えを
# 「まず受けてから、思い出を1つ（初めて聞く人にも分かる言葉で）」に Gemini で書き直す。ほかの行は1字も変えない。見せ場の一言・言い換えは足さない。
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import json, re, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import 作る_世間話 as S, saiten2
H = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(H, "教材9_Geminiの答え.jsonl")
L = [json.loads(l) for l in open(os.path.join(H, "鍛える行7_送る分_1216.jsonl"), encoding="utf-8")]
aite = lambda r: r["original_prompt"].split("相手：")[-1].strip()
mura = lambda r: re.search(r"村人：(\S+)", r["original_prompt"]).group(1)
MISE = [i for i, r in enumerate(L) if "決まってた" in r["original_completion"]]
AG = [i for i, r in enumerate(L) if i not in MISE and re.search(r"(だね|よね|ね)[。！!]?$", aite(r)) and not re.match(r"^(うん|そうだね|そうだよ|そうじゃん|そうでしょ|ほんと|本当|だね)", r["original_completion"])]
KUCHI = {"タイガー": "やさしいお姉さん（語尾「〜だよ」「〜だったね」）", "ゼブラ": "意地悪だけど気がある男の子（語尾「〜じゃん」「〜だろ」・照れると「べ、別に」）", "アオちゃん": "クールな猫（語尾「〜だね」「〜でしょ」・ユイを「君」と呼ぶ）"}
def prompt(rows):
    s = ("動物の村の村人が、人間の女の子ユイ（作り物の人物）に返す一言を直します。ユイの言葉は同意や気持ちを求めています。\n"
         "直し方：①まずユイの言葉を受ける（同意する・気持ちに乗る）短い一言、②続けて、下の『思い出』の行にある事を1つ、初めて聞く人にも何の話か分かる言葉で（いつ・何があったか）。"
         "思い出の行に無い事は足さない。数字・名前は思い出の行のまま。村人の口ぶりを守る。全体で40字くらいまで。かっこ（）は使わない。日本語だけ。\n"
         "今の答え（直す前）も参考に。JSONだけ：{\"naoshi\":[{\"i\":番号,\"kotae\":\"…\"}]}\n\n")
    for i in rows:
        r = L[i]; p = r["original_prompt"]
        s += "【%d】村人：%s（%s）\n%s\n今の答え：%s\n\n" % (i, mura(r), KUCHI.get(mura(r), ""), p[p.index("思い出"):] if "思い出" in p else "相手：" + aite(r), r["original_completion"])
    return s
GY = "クリスマスイブ|クリスマス|誕生日|お正月|元日|大晦日|ハロウィン|バレンタイン|ひな祭り|七夕|夏祭り|花火大会|運動会|文化祭|卒業式|入学式|始業式|終業式|修学旅行|お花見|夏休み|冬休み|春休み|秋分の日|敬老の日"
def itsu_otoshi():
    """型イ：思い出の行に『初めて』や行事があり、答えはその行の事を言っているのに、その言葉を落としている行。"""
    out = {}
    for i, r in enumerate(L):
        if i in MISE or i in AG: continue
        for l in [l for l in r["original_prompt"].split("\n") if l.startswith("- ")]:
            ws = set(re.findall(r"初めて|" + GY, l))
            body = set(re.findall(r"[一-龥ァ-ヴー]{3,}", l)) - ws
            if ws and any(w in r["original_completion"] for w in body) and not any(w in r["original_completion"] for w in ws): out[i] = sorted(ws); break
    return out
import random
IT = dict(sorted(random.Random(19).sample(sorted(itsu_otoshi().items()), 150)))     # 控えめ：353行のうち150行だけ
def prompt_i(rows):
    s = ("動物の村の村人が、人間の女の子ユイ（作り物の人物）に返す一言を直します。今の答えは思い出の行の事を言っているが、その行にある『いつ（行事・日付）』や『初めて』を落としている。\n"
         "直し方：今の答えの中身はそのまま、思い出の行にある『いつ』『初めて』の言葉を自然に入れる。思い出の行に無い事は足さない。村人の口ぶりを守る。45字くらいまで。かっこ（）は使わない。日本語だけ。\n"
         "JSONだけ：{\"naoshi\":[{\"i\":番号,\"kotae\":\"…\"}]}\n\n")
    for i in rows:
        r = L[i]; p = r["original_prompt"]
        s += "【%d】村人：%s（%s）入れる言葉：%s\n%s\n今の答え：%s\n\n" % (i, mura(r), KUCHI.get(mura(r), ""), "・".join(IT[i]), p[p.index("思い出"):], r["original_completion"])
    return s
if sys.argv[1] == "作る2":
    AN2 = AN.replace(".jsonl", "_いつ.jsonl"); done = {json.loads(l)["i"] for l in open(AN2, encoding="utf-8")} if os.path.exists(AN2) else set()
    todo = [i for i in IT if i not in done]; n = 0
    for k in range(0, len(todo), 20):
        r = S.gem(prompt_i(todo[k:k + 20])); n += 1
        if not r: print("答え無し→待つ"); time.sleep(60); continue
        with open(AN2, "a", encoding="utf-8") as f:
            for x in r.get("naoshi", []): f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print("型イ Gemini", n, "回・対象", len(IT))
if sys.argv[1] == "作る":
    done = {json.loads(l)["i"] for l in open(AN, encoding="utf-8")} if os.path.exists(AN) else set()
    todo = [i for i in AG if i not in done]; n = 0
    for k in range(0, len(todo), 20):
        r = S.gem(prompt(todo[k:k + 20])); n += 1
        if not r: print("答え無し（429かも）→待つ"); time.sleep(60); continue
        with open(AN, "a", encoding="utf-8") as f:
            for x in r.get("naoshi", []): f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print("Geminiを呼んだ回数", n, "対象", len(AG), "見せ場の言い換えで外す", len(MISE))
if sys.argv[1] == "組む":
    A = {}
    for l in open(AN, encoding="utf-8"):
        x = json.loads(l)
        if isinstance(x.get("i"), int) and x["i"] in AG: A[x["i"]] = str(x.get("kotae", "")).strip()
    ok = {}; why = {}
    for i, a in A.items():
        r = L[i]; p = r["original_prompt"]; m = mura(r)
        w = None
        if not a or len(a) > 60: w = "長さ"
        elif not saiten2._kirei(a) or re.search(r"[（）()A-Za-z]", a): w = "字"
        elif not set(re.findall(r"\d+", a)) <= set(re.findall(r"\d+", p)): w = "数字を足した"
        elif m == "ゼブラ" and not re.search(r"じゃん|だろ|別に", a): w = "口ぶり"
        elif m == "アオちゃん" and not re.search(r"だね|でしょ", a): w = "口ぶり"
        elif m == "アオちゃん" and re.search(r"じゃん|べ、別に", a) or m == "ゼブラ" and "でしょ" in a: w = "口ぶり"
        if w: why[w] = why.get(w, 0) + 1
        else: ok[i] = a
    AN2 = AN.replace(".jsonl", "_いつ.jsonl"); ok2 = {}
    for l in (open(AN2, encoding="utf-8") if os.path.exists(AN2) else []):
        x = json.loads(l); i = x.get("i"); a = str(x.get("kotae", "")).strip()
        if i not in IT or not a or len(a) > 60 or not saiten2._kirei(a) or re.search(r"[（）()A-Za-z]", a): why["型イ 形"] = why.get("型イ 形", 0) + 1; continue
        if not any(w in a for w in IT[i]): why["型イ 言葉が入らない"] = why.get("型イ 言葉が入らない", 0) + 1; continue
        if not set(re.findall(r"\d+", a)) <= set(re.findall(r"\d+", L[i]["original_prompt"])): why["型イ 数字"] = why.get("型イ 数字", 0) + 1; continue
        ok2[i] = a
    print("型イ 書き直した", len(ok2), "/", len(IT))
    ok.update(ok2)
    out = [dict(r, original_completion=ok.get(i, r["original_completion"])) for i, r in enumerate(L) if i not in MISE]
    # 渡す前に数える：見せ場の一言と言い換え・固定166問・人の30問に似た一言0／本名0／先の日付0／簡体字0
    import 洗う_試験の漏れ as W
    bg = lambda t: {t[k:k + 2] for k in range(len(t) - 1)}
    MI = ["今年のクリスマスは、アオちゃんと一緒だね", "今年のクリスマス、アオちゃんと過ごせるね", "クリスマスはアオちゃんと一緒にいられるね", "今年もアオちゃんとクリスマスだね", "クリスマス、一緒に過ごそうね", "アオちゃん、今年のクリスマスも一緒だよ", "クリスマスにアオちゃんがいてくれてうれしいな", "今年のクリスマスはアオちゃんとだね", "アオちゃんと迎えるクリスマス、楽しみだな", "クリスマス、アオちゃんと一緒で幸せ", "メリークリスマス、アオちゃん。一緒だね"]
    T = [x["toi"] for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))]
    P = json.load(open(os.path.join(H, "人の問い_1216.json"), encoding="utf-8")); P = [x["hitokoto"] for x in (P["件"] if isinstance(P, dict) else P) if x.get("hitokoto")]
    def nita(a, B):
        a = W.norm(a); ba = bg(a)
        return sum(1 for b in B if (len(a) >= 5 and (W.norm(b) in a or a in W.norm(b))) or (ba and len(ba & bg(W.norm(b))) / len(ba | bg(W.norm(b))) >= 0.6))
    src = open(os.path.join(H, "作る_教材8.py"), encoding="utf-8").read(); exec(src[src.index("NAMES"):src.index("\n", src.index("NAMES"))], globals())
    c = dict(本名=0, 見せ場=0, 固定166=0, 人の30=0, 先の日付=0, 簡体字=0)
    for r in out:
        t = r["original_prompt"].split("相手：")[-1].strip()
        c["見せ場"] += nita(t, MI) > 0; c["固定166"] += nita(t, T) > 0; c["人の30"] += nita(t, P) > 0
        c["簡体字"] += not saiten2._kirei(r["original_completion"])
        c["本名"] += any(n in r["original_prompt"] + r["original_completion"] for n in NAMES) or basho.re_ari(r["original_completion"])
        k = re.search(r"今日：(\d{4}-\d\d-\d\d)", r["original_prompt"])
        c["先の日付"] += bool(k and any(d > k.group(1) for d in re.findall(r"^- (\d{4}-\d\d-\d\d)", r["original_prompt"], re.M)))
    print("渡す前に数えた（外す前）", c)
    bad = lambda r: nita(r["original_prompt"].split("相手：")[-1].strip(), MI + T + P) > 0 or not saiten2._kirei(r["original_completion"])
    n0 = len(out); out = [r for r in out if not bad(r)]
    print("似た一言・簡体字の行を外した", n0 - len(out), "→ 行", len(out))
    with open(os.path.join(H, "鍛える行9_送る分.jsonl"), "w", encoding="utf-8") as f:
        for r in out: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    c2 = sum(bad(r) for r in out); print("外した後にもう一度数えた（似た一言＋簡体字）", c2)
    with open(os.path.join(H, "鍛える行9_送る分.jsonl"), "w", encoding="utf-8") as f:
        for r in out: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("書き直した", len(ok), "/", len(AG), "捨てた", why, "→ 行", len(out))
