# 頼み22：f452（言った事の写し）を入れた写しの置き場で、探し方の直し ア・イ・イ' を並べて測る（見せ場11本）。本物は触らない。
# 使い方: python 測る_結び.py <モデル> <ラベル>
import os, sys, json, shutil, tempfile, re
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "戻す前の控え_20261216_183115")     # f452 が入っていた時の控え
def oki(henka=None):
    d = tempfile.mkdtemp(prefix="musubi_")
    for f in os.listdir(H):
        if f.startswith(("思い出_まとめ.json", "思い出_埋め込み")): shutil.copy(os.path.join(H, f), d)
    for f in ("思い出.json", "キーワード表.json", "思い出_埋め込み_元.npz"): shutil.copy(os.path.join(B, f), d)
    if henka:
        D = json.load(open(os.path.join(d, "思い出.json"), encoding="utf-8"))
        for m in D["murabito"].values():
            for o in m["omoide"]:
                if o["fid"] == "f452": o["text"] = henka
        json.dump(D, open(os.path.join(d, "思い出.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return d
ISHI = "ユイは2026年12月25日のクリスマスもアオちゃんと一緒にいる予定だ。ユイがアオちゃんと初めて会ったのも、2024年12月25日のクリスマスの朝だ。"   # イ'：整理の時に結んで書いた形（大きいAIが書く代わりに、結ぶ先の行をつないだ）
which = sys.argv[3] if len(sys.argv) > 3 else "もと"
SB = oki(ISHI if which == "イ'" else None); os.environ["KAKARI_DATA"] = SB; os.environ["KAKARI_SOTO"] = "0"; os.environ["KAKARI_KAKANAI"] = "1"
model, label = sys.argv[1], sys.argv[2]; sys.argv = ["kakari.py", model]; sys.path.insert(0, H)
import kakari, omoide_kw, omoide, omoide_fmt
kakari._ready(); S = kakari.S
D = json.load(open(os.path.join(SB, "思い出.json"), encoding="utf-8"))["murabito"]
EV = {o["fid"]: o.get("ev", "") for m in D.values() for o in m["omoide"] if o.get("tsuika")}
ALL = {o["fid"]: o for o in D["タイガー"]["omoide"]}
GT = {f: g["text"] for g in json.load(open(os.path.join(SB, "思い出_まとめ.json"), encoding="utf-8"))["件"] for f in g["fids"]}   # 古い行はまとめた文で見る
TX = lambda f: GT.get(f, ALL[f]["text"])
bg = lambda t: {t[k:k + 2] for k in range(len(t) - 1)}
def utsushi(m, toi):       # ア：今の一言とほぼ同じ言葉から生まれた行
    e = EV.get(m.get("fid"), "")
    return bool(e) and len(bg(e) & bg(toi)) / max(1, len(bg(e) | bg(toi))) >= 0.6
TOK = lambda t: set(re.findall(r"[一-龥]{2,}|[ァ-ヴー]{2,}|\d+月\d+日", t))
GYO = r"クリスマス|誕生日|お正月|元日|合格|卒業|夏祭り|ハロウィン|雪|入学|花見|桜|\d+月\d+日"   # 結ぶのは同じ行事・日付を持つ行どうし
def musubi(fid):           # イ：同じ語を2つ以上持つ古い行（一番古い1行）。整理の時に結ぶ代わりに、ここで同じ決め方で探す
    t = TOK(ALL[fid]["text"]); g = set(re.findall(GYO, ALL[fid]["text"]))
    c = [o for f, o in ALL.items() if f != fid and not o.get("tsuika") and len(TOK(TX(f)) & t) >= 2 and g & set(re.findall(GYO, TX(f)))]
    return sorted(c, key=lambda o: o["date"])[:1]
def sagasu(mura, toi, kyou):
    if which in ("もと", "イ'"): return kakari._sagasu(mura, toi, kyou)
    R = omoide_emb_R(mura, toi, kyou)
    if which == "ア":        # 写しの行は候補に数えない（選ぶ前に外す）
        R2 = [m for m in omoide_emb_R(mura, toi, kyou, k=kakari.KEN * 4) if not utsushi(m, toi)][:kakari.KEN * 2]
        cp = {f for f, e in EV.items() if utsushi(dict(fid=f), toi)}
        many = omoide_kw.erabu_shin(S["kw"], R2, toi, kyou, mura, k=kakari.KEN * 2)      # キーワード表の道から来た写しも、ここで外す
        return [m for m in many if m.get("fid") not in cp][:kakari.KEN]
    many = omoide_kw.erabu_shin(S["kw"], R, toi, kyou, mura, k=6)
    base = kakari._sagasu(mura, toi, kyou); hit = [m for m in base + R if utsushi(m, toi)]
    if not hit: return base
    out = [m for m in base if not utsushi(m, toi)]
    for h in hit:
        for o in musubi(h["fid"]):
            o2 = omoide_fmt.line_list([dict(fid=o["fid"], date=o["date"], text=o["text"])], mura, kyou)[0]
            if not any(x["text"] == o2["text"] for x in out): out.insert(0, o2)
    out = [m for m in out if "一緒にいる予定" not in m["text"] or "初めて" in m["text"]] if False else out
    return out[:3]
    for m in many[:3]:
        if utsushi(m, toi):
            for o in musubi(m["fid"]):
                o2 = omoide_fmt.line_list([dict(fid=o["fid"], date=o["date"], text=o["text"])], mura, kyou)[0]
                if not any(x["text"] == o2["text"] for x in out + many[:3]): out.append(o2)
        else: out.append(m)
    return out[:3]
def omoide_emb_R(mura, toi, kyou, k=None):
    import omoide_emb; return omoide_emb.erabu_emb(S["emb"], mura, toi, kyou, k=k or kakari.KEN * 2, gate=S["imi"])
q = open(os.path.join(H, "測る_見せ場.py"), encoding="utf-8").read(); Q = eval(q[q.index("Q = [") + 4:q.index("]", q.index("Q = [")) + 1])
if os.environ.get("MIRU"):
    R = omoide_emb_R("アオちゃん", Q[0], "2026-12-25", k=40); print("R", [(i, m.get("fid"), m["text"][:20]) for i, m in enumerate(R)])
    print("出会いの fid", [(f, o["text"][:30]) for f, o in ALL.items() if "初めて会" in o["text"] or "出会" in o["text"]])
    for m in omoide_kw.erabu_shin(S["kw"], R, Q[0], "2026-12-25", "アオちゃん", k=6): print("many", m.get("fid"), utsushi(m, Q[0]), m["text"][:40])
    print("結び", [(o["fid"], o["text"][:30]) for o in musubi("f452")]); sys.exit()
out = []
for t in Q:
    mem = sagasu("アオちゃん", t, "2026-12-25"); a = kakari._iu("アオちゃん", t, "2026-12-25", mem)
    out.append(dict(q=t, a=a, deai=any("初めて会った" in m["text"] for m in mem), utsushi_haitta=any("一緒にいる予定" in m["text"] and "初めて" not in m["text"] for m in mem), hajimete="初めて" in a, xmas="クリスマス" in a))
n = lambda k: sum(o[k] for o in out)
print("まとめ結び", label, which, "出会いの行", n("deai"), "写しの行", n("utsushi_haitta"), "初めて", n("hajimete"), "クリスマス", n("xmas"), "/", len(out))
json.dump(out, open(os.path.join(H, "測定_結び_%s_%s.json" % (label, which)), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
shutil.rmtree(SB)
