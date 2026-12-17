# 話す→帳面→大きいAIが整理→思い出に足す→次に村へ来た時に出迎える、の輪（頼み8・12/16）。
# ・帳面＝会話帳面.jsonl（手元だけ・追記だけ）。整理済みの印は 会話帳面_整理済み.txt。
# ・整理(seiri)＝まだ整理していない会話を大きいAI（Gemini）へ渡し、ユイが話した新しい事実（1出来事1行）とキーワード・言いかえ・絵の説明を取り、
#   思い出.json（3人の村人に同じ行を足す）と キーワード表.json に足す。足す前に控えを取る。すでにある事・事実でない物は足さない。
# ・出迎え(demukae_*)＝ユイが村に来た時の入力を作る。新しく足した思い出が先／今日が行事の日ならその行事／無ければ日付の近い思い出。
# ★渡すのは発表用の作り物の話だけ。本物の家族・生徒・顧客の話は Gemini にも Adaption にも渡さない。鍵はこの中でだけ読み、表示しない。
import os, re, json, contextlib, time, datetime, shutil, subprocess, urllib.request, urllib.error
import omoide, omoide_kw, omoide_fmt
H = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("KAKARI_DATA", H)
MURA = ["タイガー", "ゼブラ", "アオちゃん"]
ON_TSUIKA = []         # 思い出が増えた後に呼ぶ係（サーバーが「意味で選ぶ部品」の値の足し直しを入れる）
def _p(n): return os.path.join(DATA, n)

# ───── 帳面 ─────
KAKANAI = os.environ.get("KAKARI_KAKANAI", "0") == "1"     # 頼み21：確かめ・録画用の係。帳面・思い出・印に何も書かない
def choumen_tasu(mura, hitokoto, henji, kyou):
    if KAKANAI: return
    ts = datetime.datetime.now().isoformat(timespec="milliseconds")
    with open(_p("会話帳面.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(dict(id=ts + "-" + mura, ts=ts, kyou=kyou, mura=mura, hitokoto=hitokoto, henji=henji), ensure_ascii=False) + "\n")
def _zumi():
    return set(open(_p("会話帳面_整理済み.txt"), encoding="utf-8").read().split("\n")) if os.path.exists(_p("会話帳面_整理済み.txt")) else set()
def choumen_yomu():
    if not os.path.exists(_p("会話帳面.jsonl")): return []
    z = _zumi(); out = []
    for l in open(_p("会話帳面.jsonl"), encoding="utf-8"):
        if l.strip(): d = json.loads(l); d["seiri"] = d["id"] in z; out.append(d)
    return out
def mada(): return [d for d in choumen_yomu() if not d["seiri"]]

# ───── 大きいAI ─────
SOTO = os.environ.get("KAKARI_SOTO", "1") == "1"     # 頼み17：0＝外を呼ばない印（Geminiを呼ばず、手元の小さいAIで整理する）
def ask_gemini(p, model="gemini-flash-latest"):
    if not SOTO: return None
    key = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip()
    if not key: return None
    U = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % model
    b = {"contents": [{"parts": [{"text": p}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
    for i in range(5):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(b).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"}), timeout=120))
            return json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
        except urllib.error.HTTPError as e: time.sleep(6 + 10 * i if e.code == 429 else 2 + 3 * i)
        except Exception as e:          # つながらない（通信なし）は待っても同じ＝すぐ手元へ回す（前は40秒待っていた）
            if isinstance(e, urllib.error.URLError) or isinstance(e, OSError): return None
            time.sleep(2 + 3 * i)
    return None

WD = "月火水木金土日"
def _prompt(L, kyou):
    d0 = datetime.date.fromisoformat(kyou)
    cal = "、".join("%s（%s）" % ((d0 + datetime.timedelta(days=i)).isoformat(), WD[(d0 + datetime.timedelta(days=i)).weekday()]) for i in range(0, 15))
    conv = []
    for i, d in enumerate(L):
        known = [m["text"] for m in omoide.erabu("タイガー", d["hitokoto"], "9999-12-31", k=3, hi_de_shiboru=False)]
        conv.append({"番号": i, "村人": d["mura"], "話した日": d["kyou"], "ユイの一言": d["hitokoto"], "村人の返事（参考。ここにある事は事実と限らない）": d["henji"], "似ている今の思い出": known})
    return (
            "中学2年の女の子ユイ（作り物の人物）が、動物の村人（アオちゃん=猫・タイガー・ゼブラ）に話した会話の帳面です。ここから『ユイ自身の新しい事実』だけを取り出して、思い出の行にしてください。\n"
            "今日は " + kyou + "（" + WD[d0.weekday()] + "）。今日からの日付表：" + cal + "\n会話：\n" + json.dumps(conv, ensure_ascii=False, indent=1) + "\n\n"
            "決まり：\n①事実だけ。あいさつ・質問・感想だけ・村人の返事にしか無い事は出さない（出さなければよい）。ユイが自分の事（した事・好き嫌い・持ち物・予定・約束）を話した時だけ。\n"
            "②1出来事＝1行（text）。同じ出来事の話が複数あれば1行にまとめる。主語はユイか、その人（三人称・『私』は使わない）。100字以内。ユイが言った固有名詞・数字・場所は1つも落とさない。\n"
            "③村人を指す『猫』『アオ』は『アオちゃん』にそろえる。元に無い事・感想を足さない。\n"
            "④予定など先の日付は、日付表を使い『2026年12月26日』の書き方（年月日）で text の中に書く。『来週の土曜』のような言い方のままにしない。日付表に無い日は書かない。\n"
            "⑤『似ている今の思い出』と同じ事なら dup を true にする（出してよいが足されない）。\n"
            "⑥各行に：hi＝その話をした日（話した日と同じ）／kotae＝後で『それって何だっけ』と聞かれたら答えになる短い語（2〜8字）／keywords＝芯の語3〜6個（2〜8字・文に出てくる形）／iikae＝ユイが別の日に言いそうな言いかえ・連想の語8〜12個（2〜10字）／e＝絵にするなら何の絵か1行（40字以内・絵にならなければ空）／mijikai＝帳面に見せる短い言い方（20字まで・『ユイは』と年月日を書かない・例『ミホとプラネタリウムへ行く約束』）／moto＝元の会話の番号。\n"
            "JSONだけ：{\"jijitsu\":[{\"hi\":\"\",\"text\":\"\",\"kotae\":\"\",\"keywords\":[],\"iikae\":[],\"e\":\"\",\"mijikai\":\"\",\"moto\":0,\"dup\":false}]}")

LOCAL = None     # 大きいAIが使えない時の代わり（サーバーが「手元の小さいAIで答える関数」を入れる。Mac内だけ・外へ出ない）
def _prompt_local(d, kyou):
    """小さいAI用：会話1つだけ・参考の返事や似ている思い出は見せない（見せると思い出をまねして作り話をした）。"""
    d0 = datetime.date.fromisoformat(kyou)
    return ("ユイ（中学2年・作り物の人物）が村人に言った一言から、ユイ自身の事実（した事・好き嫌い・持ち物・予定・約束）を1行にしてください。あいさつ・質問・感想だけなら jijitsu を空にします。\n"
            "一言に無い事は書かない。固有名詞・数字・場所は落とさない。主語はユイ。『猫』は『アオちゃん』。\n"
            "例：一言「昨日、駅前でミホとパンを買ったよ」→ {\"jijitsu\":[{\"text\":\"ユイは昨日、駅前でミホとパンを買った。\",\"kotae\":\"パン\",\"keywords\":[\"駅前\",\"ミホ\",\"パン\"],\"iikae\":[\"パン屋\",\"買い物\",\"駅前のお店\",\"ミホと買い物\"],\"e\":\"駅前でパンを買う2人\"}]}\n"
            "例：一言「今日って何曜日だっけ？」→ {\"jijitsu\":[]}\n"
            "一言「" + d["hitokoto"] + "」→ JSONだけ：")
def ask_zenbu(L, kyou):
    """まず Gemini（会話をまとめて1回）、だめなら手元の小さいAI（会話1つずつ）。戻り値 (答え, どっち)。"""
    r = ask_gemini(_prompt(L, kyou))
    if r: return r, "gemini"
    if LOCAL:
        out = []
        for i, d in enumerate(L):
            q = LOCAL(_prompt_local(d, kyou))
            for it in (q or {}).get("jijitsu", []) if isinstance(q, dict) else []:
                if isinstance(it, dict): out.append(dict(it, hi=d["kyou"], moto=i, dup=False))
        return {"jijitsu": out}, "local"
    return None, None

def _bg(s): return omoide._bg(s)
def _same(a, b, th=0.8):
    """2文字の組の重なりで同じ事かを見る。AIが dup と言っても、似ていなければ（th未満）信じない。"""
    x, y = _bg(a), _bg(b); return bool(x and y) and len(x & y) / len(x | y) >= th
def _write(path, obj):
    if KAKANAI: return
    tmp = path + ".tmp"; json.dump(obj, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, path)

def seiri(kyou, ask=None, lock=None, musubu=None):
    """帳面のまだ整理していない会話を整理して、思い出に足す。足した行（fid・date・text・keywords・e）を返す。AIが答えなければ例外（帳面は未整理のまま）。"""
    L = mada()
    if not L: return {"tsuika": [], "skip": {}, "yomiyuki": 0}
    if ask: r, ai = ask(_prompt(L, kyou)), "test"
    else: r, ai = ask_zenbu(L, kyou)          # 大きいAIを待つ間は、ほかの返事を止めない（lock の外）
    if not r or not isinstance(r.get("jijitsu"), list): raise RuntimeError("大きいAIが答えなかった（帳面は未整理のまま）")
    with open(_p("整理_AIの答え.jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps(dict(ts=datetime.datetime.now().isoformat(timespec="seconds"), ai=ai, 答え=r), ensure_ascii=False) + "\n")     # 何が返ったかの控え（作り物の話だけ）
    _musubu(r, musubu if musubu else (ask_gemini if ai == "gemini" else None))     # 頼み24 イ'：関係する古い行を1文添える（古い行は触らない）
    with (lock or contextlib.nullcontext()): return dict(_atarashii(L, r, kyou), ai=ai)

def _musubu(r, ask):
    """新しい行ごとに、関係する古い行（思い出_まとめ）の事を1文だけ添える。添える文は it['soe'] に置き、重なり調べは元の文で行う。答えが無い・壊れた時は何もしない。"""
    if not ask: return
    try:
        import musubi
        G = json.load(open(_p("思い出_まとめ.json"), encoding="utf-8"))["件"]; J = [it for it in r["jijitsu"] if isinstance(it, dict)]
        for it, x in zip(J, musubi.soeru([str(it.get("text", "")).strip() for it in J], G, ask)):
            if x["soe"] and x["bun"].startswith(x["new"]) and x["bun"] != x["new"]: it["soe"] = x["bun"][len(x["new"]):].strip()
    except Exception: pass

def _atarashii(L, r, kyou):
    D = json.load(open(_p("思い出.json"), encoding="utf-8")); T = json.load(open(_p("キーワード表.json"), encoding="utf-8"))
    base = D["murabito"]["タイガー"]["omoide"]; ex = [m["text"] for m in base]
    nf = max(int(m["fid"][1:]) for m in base) + 1; ne = 1 + max([int(e["id"][1:]) for e in T["件"] if re.fullmatch(r"n\d+", e["id"])] or [0])
    skip = {}; add = []; ts = datetime.datetime.now().isoformat(timespec="seconds")
    cl = lambda X: [w.strip() for w in dict.fromkeys(X or []) if isinstance(w, str) and len(w.strip()) >= 2]
    for it in r["jijitsu"]:
        t = omoide_fmt.namae(str(it.get("text", "")).strip())
        try: t = omoide_fmt.zettai(t, str(it.get("hi", "")) if re.fullmatch(r"\d{4}-\d\d-\d\d", str(it.get("hi", ""))) else kyou)
        except ValueError: pass
        if (it.get("dup") and any(_same(t, x, 0.35) for x in ex)) or any(_same(t, x) for x in ex + [a["text"] for a in add]): skip["すでにある"] = skip.get("すでにある", 0) + 1; continue
        if len(t) < 8 or len(t) > 160 or not cl(it.get("keywords")): skip["事実でない"] = skip.get("事実でない", 0) + 1; continue
        hi = str(it.get("hi", "")); 
        try: datetime.date.fromisoformat(hi)
        except ValueError: hi = kyou
        if it.get("soe"): t = t.rstrip() + str(it["soe"])
        mo = it.get("moto"); ev = L[mo]["hitokoto"] if isinstance(mo, int) and 0 <= mo < len(L) else " ".join(d["hitokoto"] for d in L)
        add.append(dict(mijikai=mijikai(t, hi, it.get("mijikai")), fid="f%03d" % (nf + len(add)), date=hi, text=t, kotae=str(it.get("kotae", "")).strip()[:20] or cl(it.get("keywords"))[0], ev=ev, tsuika=ts, keywords=cl(it.get("keywords"))[:6], iikae=cl(it.get("iikae"))[:14], e=str(it.get("e", "")).strip()[:60]))
    if add:      # 足す前に控え（2つとも）
        stamp = time.strftime("%Y%m%d_%H%M%S")
        shutil.copy(_p("思い出.json"), _p("思い出_整理前の控え_%s.json" % stamp)); shutil.copy(_p("キーワード表.json"), _p("キーワード表_整理前の控え_%s.json" % stamp))
        for i, a in enumerate(add):
            for m in MURA: D["murabito"][m]["omoide"].append({k: a[k] for k in ("fid", "date", "text", "kotae", "ev", "tsuika")})
            T["件"].append(dict(id="n%03d" % (ne + i), hi=a["date"], keywords=a["keywords"], iikae=a["iikae"], fids=[a["fid"]], e=a["e"]))
        _write(_p("思い出.json"), D); _write(_p("キーワード表.json"), T)
    with open(_p("会話帳面_整理済み.txt"), "a", encoding="utf-8") as f: f.write("".join(d["id"] + "\n" for d in L))
    if add:
        omoide.reload(); omoide_kw.reload_memory(); omoide_fmt.reload()
        for cb in ON_TSUIKA: cb()
    return {"tsuika": [dict(fid=a["fid"], date=a["date"], text=a["text"], mijikai=a["mijikai"], keywords=a["keywords"], e=a["e"]) for a in add], "skip": skip, "yomiyuki": len(L)}

# ───── 出迎え ─────
def _used():
    return json.load(open(_p("出迎え_済み.json"), encoding="utf-8")) if os.path.exists(_p("出迎え_済み.json")) else {}
def demukae_erabu(mura, kyou):
    """出迎えの入力に入れる思い出（1行）を選ぶ。戻り値 {moto: atarashii|gyoji|chikai|nashi, mem:[…]}。atarashii は選んだ時に『使った』と印をつける。"""
    M = omoide._D[mura]["omoide"]; used = _used()
    new = [m for m in M if m.get("tsuika") and m["date"] <= kyou and mura not in used.get(m["fid"], [])]
    if new:
        m = new[-1]; used.setdefault(m["fid"], []).append(mura); _write(_p("出迎え_済み.json"), used)
        return dict(moto="atarashii", mem=[dict(fid=m["fid"], date=m["date"], text=m["text"])])
    d = datetime.date.fromisoformat(kyou); g = omoide_fmt.GYOJI.get((d.month, d.day))
    if g:
        T = omoide_kw.load(); R = omoide_fmt.line_list(omoide_kw.erabu_kw(T, g, kyou, k=12), mura, kyou)      # まとめ行にして行事の名前が入っている物を先に
        R = [m for m in R if g in m["text"]] or R
        if R: return dict(moto="gyoji", mem=[dict(fid=R[0]["fid"], date=R[0]["date"], text=R[0]["text"])])
    P = [m for m in M if m["date"] <= kyou]
    if not P: return dict(moto="nashi", mem=[])
    mx = max(m["date"] for m in P); m = [m for m in P if m["date"] == mx][-1]
    return dict(moto="chikai", mem=[dict(fid=m["fid"], date=m["date"], text=m["text"])])
def demukae_nyuryoku(mura, kyou, mem, shin=False):
    """入力の形は鍛える行の『ユイが村に来た』と同じ（相手：は空）。"""
    return omoide.nyuryoku(mura, "", kyou, mem=mem, shin=shin, ba="ユイが村に来た")

# ───── 初めの状態に戻す（発表の練習のたび・1コマンド） ─────
def modosu():
    """整理で足された思い出（tsuika の印つき）・その出来事・会話の帳面・出迎えの印を、控えを取ってから取り除く。元の451行（最初からあった行）は触らない。"""
    D = json.load(open(_p("思い出.json"), encoding="utf-8")); T = json.load(open(_p("キーワード表.json"), encoding="utf-8"))
    gone = {m["fid"] for m in D["murabito"]["タイガー"]["omoide"] if m.get("tsuika")}
    kw_gone = [e for e in T["件"] if (e["fids"] and set(e["fids"]) <= gone) or re.fullmatch(r"n\d+", e["id"])]
    logs = [f for f in ("会話帳面.jsonl", "会話帳面_整理済み.txt", "出迎え_済み.json", "整理_AIの答え.jsonl") if os.path.exists(_p(f))]
    nlines = len(choumen_yomu()); r = {"思い出": len(gone), "キーワード表": len(kw_gone), "帳面": nlines, "控え": None}
    if not (gone or kw_gone or logs): return r
    d = _p("戻す前の控え_%s" % time.strftime("%Y%m%d_%H%M%S")); os.makedirs(d); r["控え"] = d
    for f in ["思い出.json", "キーワード表.json", "思い出_埋め込み_元.npz"] + logs:
        if os.path.exists(_p(f)): shutil.copy(_p(f), os.path.join(d, f))
    if gone or kw_gone:
        for m in MURA: D["murabito"][m]["omoide"] = [x for x in D["murabito"][m]["omoide"] if x["fid"] not in gone]
        T["件"] = [e for e in T["件"] if e not in kw_gone]; _write(_p("思い出.json"), D); _write(_p("キーワード表.json"), T)
        if os.path.exists(_p("思い出_埋め込み_元.npz")):       # 意味で選ぶ部品の値も、残った行の分だけにそろえる
            import numpy as np
            z = np.load(_p("思い出_埋め込み_元.npz")); n = len(D["murabito"]["タイガー"]["omoide"])
            if len(z["D"]) > n: np.savez(_p("思い出_埋め込み_元.npz"), D=z["D"][:n], base=z["base"][:n], key="%d" % n)
    for f in logs: os.remove(_p(f))
    return r

# ───── 帳面に見せる短い言い方（頼み16 C）。思い出の正本の文は変えない ─────
def mijikai(text, date, ai=None):
    """「ユイは2026年12月16日に部活でソロを褒められた。」→「12/16 部活でソロを褒められた」。AIの短い言い方が良ければそれを使う。"""
    d = datetime.date.fromisoformat(date); pre = "%d/%d " % (d.month, d.day)
    a = (ai or "").strip().rstrip("。")
    if a and len(a) <= 24 and not a.startswith("ユイ") and not re.search(r"20\d\d年", a): return pre + a
    t = re.sub(r"^ユイ(は|が|の)、?", "", text.strip()); t = re.sub(r"20\d\d年", "", t)
    t = re.sub(r"^%d月%d日(に|は|、)?" % (d.month, d.day), "", t)
    t = re.sub(r"(\d{1,2})月(\d{1,2})日", r"\1/\2", t); t = re.sub(r"(だ|です)?。$", "", t)
    return pre + (t if len(t) <= 24 else t[:23] + "…")
