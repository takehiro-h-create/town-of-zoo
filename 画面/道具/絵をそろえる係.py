#!/usr/bin/env python3
"""絵をそろえる係：キーワードの表を読み、絵がまだ無い物を絵の型で作って 絵/ に置き、絵/一覧.js を書き直す。画面の役・2026-12-16。
村の画面は 絵/一覧.js を20秒おきに読み直すので、ここが回れば人の手なしで「言葉 → 絵」が増える。

  python3 道具/絵をそろえる係.py                 1回だけ回る（1回に作るのは5枚まで）
  python3 道具/絵をそろえる係.py --saidai 20     1回に作る枚数の上限を変える
  python3 道具/絵をそろえる係.py --miru-dake     何を作るか見るだけ（絵の型を呼ばない）
  python3 道具/絵をそろえる係.py --mihari 60     60秒おきに表を見て、変わっていたら回る（止めるまで）

読む表：道具/風景の表.json（風景）と、置き場/裏/キーワード表.json（思い出の1枚）。形は 件[{id, keywords, iikae, e, …}]。
決まり：e が空・matsu が true の行は作らない／同じ行で2回しくじったら、もう頼まない（帳面 絵/元/係の帳面.json）／鍵は表示しない。"""
import os, sys, json, time, argparse, importlib.util

DOUGU = os.path.dirname(os.path.abspath(__file__)); KOKO = os.path.dirname(DOUGU)
E = os.path.join(KOKO, "絵"); MOTO = os.path.join(E, "元")
HYOU = [os.path.join(DOUGU, "風景の表.json"), os.path.join(KOKO, "..", "裏", "キーワード表.json")]
CHOUMEN = os.path.join(MOTO, "係の帳面.json"); ICHIRAN = os.path.join(E, "一覧.js")

GARA = ("Warm, soft Japanese picture-book illustration for a cozy village game: clean dark outlines, gentle flat shading, "
        "exactly the same drawing style, line weight and color feeling as the attached reference picture(s). ")
def bun_fukei(e):
    return (GARA + "The reference pictures show our village in two looks. Draw the SAME kind of village square as a wide side-on stage with the same composition: "
            "small cottages and trees in the middle distance, and the lower 30 percent of the image a wide, flat, EMPTY open path running across the full width "
            "(keep it clear - characters will walk there later). The upper sky area stays calm so that a large title can be overlaid. "
            "New look of the village (described in Japanese): 「%s」. "
            "No animals, no people, no characters. No text, no letters, no numbers, no logos anywhere." % e)
def neko_ga_deru(g):
    return any(w in (g.get("e") or "") for w in ("猫", "ネコ", "ねこ", "アオちゃん"))
def bun_omoide(e, neko):
    return (GARA + "Draw ONE memory snapshot, like a page of a picture diary. Scene (described in Japanese): 「" + e + "」. "
            "Who may appear: ユイ is a fictional junior-high-school girl with shoulder-length dark brown hair in a navy school blazer. "
            + ("アオちゃん is the gray Russian Blue cat with green eyes shown in the first reference picture - draw exactly that cat, with four legs, one tail and two ears. " if neko
               else "There is NO cat and no other animal in this scene - draw only what the scene describes. ")
            + "Other people are simple, gentle picture-book characters. Fill the whole frame with the scene, soft warm light. "
            "No text, no letters, no numbers, no speech bubbles, no logos.")

def yomu_hyou():
    gyou = []
    for h in HYOU:
        if not os.path.exists(h): continue
        try: d = json.load(open(h, encoding="utf-8"))
        except Exception as x: print("  ★表が読めない（とばす）:", os.path.basename(h), x); continue
        for k in d.get("件", []):
            if not k.get("id"): continue
            g = dict(k); g["shurui"] = k.get("shurui") or "omoide"
            g["kotoba"] = [w for w in list(k.get("keywords") or []) + list(k.get("iikae") or []) if isinstance(w, str) and len(w) >= 2]
            g["file"] = k.get("file") or "絵/%s_%s.jpg" % (g["shurui"], "".join(c for c in str(k["id"]) if c.isalnum() or c == "_"))
            gyou.append(g)
    return gyou

def kaku_ichiran(gyou):
    """絵が在る行だけを 絵/一覧.js に書く（画面はこれを読む）。"""
    f = {}
    for g in gyou:
        if not os.path.exists(os.path.join(KOKO, g["file"])): continue
        v = {"e": g["file"], "shurui": g["shurui"], "keyword": (g.get("keywords") or [""])[0], "kotoba": g["kotoba"]}
        for k in ("ji", "furu", "kimono", "akari", "fids", "hi"):
            if g.get(k): v[k] = g[k]
        if g["shurui"] == "omoide": v["midashi"] = "・".join((g.get("keywords") or [])[:2])
        f[str(g["id"])] = v
    nakami = "// 道具/絵をそろえる係.py が書く。手で直さない。\nwindow.MURA_ICHIRAN = " + json.dumps({"tsukutta": time.strftime("%Y-%m-%d %H:%M:%S"), "fukei": f}, ensure_ascii=False, indent=1) + ";\n"
    mae = open(ICHIRAN, encoding="utf-8").read() if os.path.exists(ICHIRAN) else ""
    if mae.split("\n", 2)[-1].split('"fukei"')[-1] != nakami.split("\n", 2)[-1].split('"fukei"')[-1]:
        tmp = ICHIRAN + ".tmp"; open(tmp, "w", encoding="utf-8").write(nakami); os.replace(tmp, ICHIRAN)
    return len(f)

OMOIDE_MO = False
def mawaru(saidai, miru_dake):
    gyou = yomu_hyou()
    choumen = json.load(open(CHOUMEN, encoding="utf-8")) if os.path.exists(CHOUMEN) else {}
    nai = [g for g in gyou if g.get("e") and not g.get("matsu") and not os.path.exists(os.path.join(KOKO, g["file"]))]
    if not OMOIDE_MO: nai = [g for g in nai if g["shurui"] != "omoide"]     # 思い出の絵は、決まるまで作らない（--omoide を付けた時だけ）
    akirame = [g for g in nai if choumen.get(str(g["id"]), {}).get("shippai", 0) >= 2]
    tsukuru = [g for g in nai if g not in akirame]
    matsu = sum(1 for g in gyou if g.get("matsu"))
    print("表 %d行／絵あり %d／作る物 %d件（今回は %d枚まで）／待ち %d／あきらめ %d" % (
        len(gyou), sum(1 for g in gyou if os.path.exists(os.path.join(KOKO, g["file"]))), len(tsukuru), min(saidai, len(tsukuru)), matsu, len(akirame)))
    for g in tsukuru[:saidai]: print("  作る:", g["id"], g["shurui"], g["e"][:40])
    if miru_dake: return 0
    tsukutta = 0
    if tsukuru[:saidai]:
        sp = importlib.util.spec_from_file_location("e_wo_tsukuru", os.path.join(DOUGU, "絵を作る.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        from PIL import Image
        for g in tsukuru[:saidai]:
            fk = g["shurui"] == "fukei"; na = "kw_%s_%s" % (g["shurui"], g["id"])
            try:
                if fk: out = m.yobu(na, bun_fukei(g["e"]), [os.path.join(E, "fukei_hare_a.jpg"), os.path.join(E, "fukei_xmas_a.jpg")], "16:9")
                else:
                    neko = neko_ga_deru(g)      # 猫の出ない場面には、猫の見本を渡さない（渡すと勝手に描き足す）
                    out = m.yobu(na, bun_omoide(g["e"], neko), ([os.path.join(MOTO, "ao_kijun.png")] if neko else []) + [os.path.join(E, "fukei_hare_a.jpg")], "4:3")
                Image.open(out).convert("RGB").save(os.path.join(KOKO, g["file"]), quality=88); tsukutta += 1
            except (SystemExit, Exception) as x:      # しくじっても止まらない。帳面に書いて次へ
                c = choumen.setdefault(str(g["id"]), {}); c["shippai"] = c.get("shippai", 0) + 1; c["wake"] = str(x)[:200]
                print("  ✗ しくじり:", g["id"], str(x)[:120])
                json.dump(choumen, open(CHOUMEN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = kaku_ichiran(gyou)
    print("一覧に %d件（今回作った %d枚）" % (n, tsukutta))
    return tsukutta

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--saidai", type=int, default=5); a.add_argument("--miru-dake", action="store_true"); a.add_argument("--mihari", type=int, default=0); a.add_argument("--omoide", action="store_true")
    v = a.parse_args()
    OMOIDE_MO = v.omoide
    if not v.mihari: mawaru(v.saidai, v.miru_dake); sys.exit(0)
    mae = None
    while True:                                     # 表が変わった時だけ回る
        ima = tuple(os.path.getmtime(h) if os.path.exists(h) else 0 for h in HYOU)
        if ima != mae:
            try: mawaru(v.saidai, False)
            except Exception as x: print("  ★回れなかった:", x)
            mae = ima
        time.sleep(v.mihari)
