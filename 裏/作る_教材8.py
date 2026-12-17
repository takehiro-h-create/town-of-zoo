# 頼み12：鍛える行8＝鍛える行7_送る分に足す教材。(a)細部入れ：正しい思い出1行の固有名詞/数を返事に入れる行 (b)関係ない思い出ばかりで、使わず普通に返す行。
# Gemini は返事の文だけを作る（作り物のユイの思い出1行を渡す。本物の話は無い）。入力は 係と同じ形（新しい書き方・キーワード行・1〜3行）を自分で組む。
# 使い方: python3 作る_教材8.py 作る [細部の呼び出し数] [無関係の呼び出し数] ／ 組む（ためた答えから行にする・外す・数える）
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import json, os, re, sys, random, subprocess, urllib.request, time, datetime, threading, collections, unicodedata
import omoide, omoide_kw as K, omoide_fmt as F, saiten
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(H, "教材8_Geminiの答え.jsonl"); LOCK = threading.Lock(); NCALL = [0]
KEY = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip()
def gem(p, temp=0.9):
    U = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"
    b = {"contents": [{"parts": [{"text": p}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": temp}}
    for i in range(4):
        try:
            with LOCK: NCALL[0] += 1
            r = json.load(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(b).encode(), headers={"x-goog-api-key": KEY, "Content-Type": "application/json"}), timeout=120))
            return json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e: time.sleep(5 + 8 * i if "429" in str(e) else 2 + 3 * i)
    return None
STYLE = ("村人は3人。タイガー＝やさしいお姉さん（語尾は「〜だよ」「〜だったね」。例：「空気が澄んでいるって言ってたね。涼しい秋が好きだったよ。」）。"
         "ゼブラ＝からかう男の子（語尾は「〜じゃん」「〜だろ」。「べ、別に〜」を使う。例：「前も20分くらい撫でたじゃん。べ、別にどうでもいいけど。」）。"
         "アオちゃん＝クールな猫（語尾は「〜だね」「〜でしょ」。ユイを「君」と呼ぶ事がある。例：「君の前髪を毛づくろいしたでしょ。覚えてないの？」）。")
RULE = "全部作り物の話。返事は1〜2文・50字以内。かっこ（）は使わない。日本語だけ（中国語・英語を混ぜない）。実在の人の名前は出さない。"
def p_detail(line):
    return ("中学2年の女の子ユイ（作り物の人物）が、動物の村人3人に話しかけます。\n" + STYLE + "\n" + RULE +
            "\nユイが前に話した事（思い出の1行）：「%s」\n" % line +
            "村人3人（タイガー・ゼブラ・アオちゃん）それぞれについて、①ユイが今言いそうな一言 toi（5〜30字。この思い出の話題にそっと触れる。思い出の文の言い回しをそのまま写さず、人ごとに言い方も話題の角度も変える）と、②その一言への村人の返事 kaitou（村人の口ぶりのまま。思い出の1行にある固有名詞か数字の語を、1〜2個、思い出の文にあるとおりの字で必ず入れる。思い出に無い事実・数字は作らない）、③返事に入れた思い出の語のリスト ugo（思い出の1行に一字一句あるもの）を作ってください。\n"
            "JSONで {\"items\":[{\"mura\":\"タイガー\",\"toi\":\"…\",\"kaitou\":\"…\",\"ugo\":[\"…\"]},{...ゼブラ...},{...アオちゃん...}]} だけを返す。")
def p_free(lines):
    return ("中学2年の女の子ユイ（作り物の人物）が、動物の村人3人と雑談します。\n" + STYLE + "\n" + RULE +
            "\n村人の手元には、ユイが前に話した事のメモがあるが、今回の一言とは関係がない：\n" + "\n".join("- " + l for l in lines) +
            "\n村人3人それぞれについて、メモの話題とは関係のない、日常のひとこと toi（5〜30字・天気・眠い・宿題・おなか・ただの挨拶など。メモの語を使わない・人ごとに別の話題）と、村人の自然な返事 kaitou（口ぶりのまま。メモの事には触れない・知っているふりをしない・新しい事実を作らない）を作ってください。\n"
            "JSONで {\"items\":[{\"mura\":\"タイガー\",\"toi\":\"…\",\"kaitou\":\"…\"},{...},{...}]} だけを返す。")
M = K._memory()
def render(fid, mura, kyou): return F.line_list([dict(fid=fid, date=M[fid]["date"], text=M[fid]["text"])], mura, kyou)[0]
def keep(rec):
    with LOCK:
        with open(AN, "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
def job_detail(a):
    fid, kyou = a; r = gem(p_detail(render(fid, "アオちゃん", kyou)["text"]))   # 返事の細部の元になる行＝村人ごとに言い方が違うが、固有名詞は同じ
    if r: keep(dict(kind="detail", fid=fid, kyou=kyou, r=r))
def job_free(a):
    fids, kyou = a; r = gem(p_free([render(f, "アオちゃん", kyou)["text"] for f in fids]))
    if r: keep(dict(kind="free", fids=fids, kyou=kyou, r=r))
if __name__ == "__main__" and sys.argv[1] == "作る":
    nd, nf = int(sys.argv[2]), int(sys.argv[3]); rnd = random.Random(12)
    done = set()
    if os.path.exists(AN):
        for l in open(AN, encoding="utf-8"):
            d = json.loads(l); done.add((d["kind"], d.get("fid") or tuple(d["fids"])))
    kyous = ["2026-12-%02d" % d for d in range(15, 22)]
    fids = sorted(M); rnd.shuffle(fids)
    D = [(f, rnd.choice([k for k in kyous if k >= M[f]["date"]] or kyous[:1])) for f in fids if M[f]["date"] <= "2026-12-14" and ("detail", f) not in done][:nd]
    Fr = []
    for i in range(nf):
        fs = rnd.sample(fids, 3); Fr.append((fs, rnd.choice(kyous)))
    Fr = [x for x in Fr if ("free", tuple(x[0])) not in done]
    with ThreadPoolExecutor(4) as ex: list(ex.map(job_detail, D)); list(ex.map(job_free, Fr))
    print("呼び出し(再試行込み)", NCALL[0], "／細部", len(D), "／無関係", len(Fr))

# ───────── 組む：ためたGeminiの答えを、検品して入力＋返事の行にし、送る分に足して 鍛える行8 を作る ─────────
BG = omoide._bg
def jac(a, b):
    A, B = BG(a), BG(b); return len(A & B) / max(1, len(A | B))
def too_close(toi, others, th=0.7):
    t = unicodedata.normalize("NFKC", toi); nt = re.sub(r"[^\w]", "", t)
    for o in others:
        no = re.sub(r"[^\w]", "", unicodedata.normalize("NFKC", o))
        if len(nt) >= 5 and len(no) >= 5 and (nt in no or no in nt): return True
        if jac(toi, o) >= th: return True
    return False
NAMES = __import__("basho").honmyou(); KAN = saiten2_KAN = None
def bad_text(s):
    import saiten2
    return (not saiten2._kirei(s)) or any(n in s for n in NAMES) or basho.re_ari(s) or re.search(r"[（(）)]", s) or "2024" in s or "あなた" in s
def kumu():
    X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")); T = K.load()
    test_toi = [x["toi"] for x in X]; pf = os.path.join(H, "人の問い_1216.json"); human = []
    hfid = set()
    if os.path.exists(pf):
        for q in json.load(open(pf, encoding="utf-8")).get("件", []):
            if q.get("hitokoto"): human.append(q["hitokoto"])
            for k_ in ("fid", "nita_fid"):
                if q.get(k_): hfid.add(q[k_])
    rnd = random.Random(8); allfids = sorted(M); out = []; why = collections.Counter(); seen = set()
    G = F._groups()
    def gid(fid): g = G.get(fid); return g["id"] if g else fid
    hg = {gid(f) for f in hfid}
    recs = [json.loads(l) for l in open(AN, encoding="utf-8")]
    for rec in recs:
        kyou = rec["kyou"]; free = rec["kind"] == "free"
        for it in rec["r"].get("items", []):
            mura = it.get("mura"); toi = (it.get("toi") or "").strip(); ka = (it.get("kaitou") or "").strip()
            if mura not in ("タイガー", "ゼブラ", "アオちゃん") or not (4 <= len(toi) <= 40) or not (4 <= len(ka) <= 60): why["形が合わない"] += 1; continue
            if bad_text(toi) or bad_text(ka): why["かっこ・中国語・本名・2024"] += 1; continue
            if (mura, toi) in seen: why["同じ一言"] += 1; continue
            if too_close(toi, test_toi + human): why["試験の一言と似る"] += 1; continue
            own = [m for m in saiten.MARK[mura] if m in ka]; oth = [m for n, ms in saiten.MARK.items() if n != mura for m in ms if m in ka and m not in saiten.MARK[mura]]
            if not own or oth: why["口ぶりの印"] += 1; continue
            if free:
                fids = rec["fids"]; lines = [render(f, mura, kyou) for f in fids if M[f]["date"] <= kyou]; lines = F.line_list([dict(fid=l["fid"], date=l["date"], text=l["text"]) for l in lines], mura, kyou) if lines else []
                if not lines or re.search(r"\d", ka) or max(jac(toi, l["text"]) for l in lines) > 0.1 or K.keywords_of(T, toi, kyou, hi_de_shiboru=False) or any(w in toi for l in lines for w in re.findall(r"[ァ-ヶ一-龥]{3,}", l["text"])): why["無関係でない"] += 1; continue
                use = lines[:rnd.choice([1, 2, 3])]; kind = "kankei_nashi"; tgt = None
            else:
                fid = rec["fid"]
                if gid(fid) in hg: why["人の問いの思い出(最終評価)"] += 1; continue
                tl = render(fid, mura, kyou); ugo = [w for w in it.get("ugo", []) if w in tl["text"] and w in ka and w != "ユイ" and len(w) >= 2 and w not in toi]
                if not ugo: why["細部の語が返事に無い"] += 1; continue
                okn = set(re.findall(r"\d+", tl["text"] + toi + kyou))
                if [n for n in re.findall(r"\d+", ka) if n not in okn]: why["思い出に無い数"] += 1; continue
                k = rnd.choices([3, 2, 1], [0.6, 0.25, 0.15])[0]; rel = [m for m in K.erabu_kw(T, toi, kyou, k=12, hi_de_shiboru=False) if gid(m["fid"]) != gid(fid) and m["date"] <= kyou]
                cand = []
                if k > 1 and rel and rnd.random() < 0.7: cand.append(rel[0])
                pool = [f for f in allfids if M[f]["date"] <= kyou and gid(f) != gid(fid)]
                while len(cand) < k - 1: cand.append(dict(fid=(f := rnd.choice(pool)), date=M[f]["date"], text=M[f]["text"]))
                ls = F.line_list([dict(fid=m["fid"], date=m["date"], text=m["text"]) for m in cand + [dict(fid=fid, date=M[fid]["date"], text=M[fid]["text"])]], mura, kyou)
                if not any(l["text"] == tl["text"] for l in ls): why["正しい行が消えた"] += 1; continue
                ls = [l for l in ls if l["text"] != tl["text"]][:k - 1] + [tl]; rnd.shuffle(ls); use = ls; kind = "saibu"; tgt = tl["text"]
            pr = "村人：%s\n場面：ユイとの会話\n今日：%s\n思い出（ユイが前に話した事）：\n%s相手：%s" % (mura, kyou, "".join("- %s %s\n" % (m["date"], m["text"]) for m in use), toi)
            pr = K.kw_gyou(pr, T, toi, kyou, hi_de_shiboru=False)
            seen.add((mura, toi)); out.append(dict(shu=kind, mura=mura, kyou=kyou, n_omoide=len(use), prompt=pr, completion=ka, target=tgt, ugo=it.get("ugo")))
    return out, why
if __name__ == "__main__" and sys.argv[1] == "組む":
    out, why = kumu(); base = [json.loads(l) for l in open(os.path.join(H, "鍛える行7_送る分_1216.jsonl"), encoding="utf-8")]
    json.dump(out, open(os.path.join(H, "鍛える行8_足した行.json"), "w", encoding="utf-8"), ensure_ascii=False)
    with open(os.path.join(H, "鍛える行8_送る分.jsonl"), "w", encoding="utf-8") as f:
        for r in base: f.write(json.dumps(r, ensure_ascii=False) + "\n")
        for r in out: f.write(json.dumps({"original_prompt": r["prompt"], "original_completion": r["completion"]}, ensure_ascii=False) + "\n")
    print("足した行", len(out), dict(collections.Counter(r["shu"] for r in out)), "／捨てた", dict(why), "／全部", len(base) + len(out))
