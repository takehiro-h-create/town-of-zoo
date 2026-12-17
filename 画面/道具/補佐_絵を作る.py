#!/usr/bin/env python3
"""補佐（画面の役の手伝い）・2026-12-16。足す絵：アオちゃんのあくび／3頭の 奥へ歩く（後ろ姿）・手前へ歩く（こちら向き）。
作り方は今の道具と同じ（絵の型 gemini-3.1-flash-image・マゼンタの背景で描かせて抜く・枠512・足元480・立つ高さ430）。
今の道具（絵を作る.py・抜いてそろえる.py）は読み込んで使うだけで、書き換えない。
使い方:
  python3 道具/補佐_絵を作る.py tsukuru ao_akubi tiger_sheet_ura …   絵の型を呼ぶ（1つ＝1回）
  python3 道具/補佐_絵を作る.py soroeru                               絵/元/ の元絵 → 絵/<id>_akubi・_aruku_oku・_aruku_temae[__mafura].png
元絵の名前： ao_akubi[__mafura].png ／ <id>_sheet_ura[__mafura].png（3つ並び：立つ＝物差し・奥へ歩く・手前へ歩く）"""
import os, sys, threading, importlib.util
import numpy as np
from PIL import Image
KOKO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MOTO = os.path.join(KOKO, "絵", "元"); SAKI = os.path.join(KOKO, "絵")
def _yomu(na, f):
    sp = importlib.util.spec_from_file_location(na, os.path.join(KOKO, "道具", f)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
tk = _yomu("tsukuru", "絵を作る.py"); ns = _yomu("nuku", "抜いてそろえる.py")

KARADA = {
 "ao": ("cat", "a slim Russian Blue cat: smooth blue-gray fur, bright green eyes, pink inner ears, gray nose, a long thin gray tail"),
 "tiger": ("tiger", "a tiger: orange fur with bold black stripes, white-cream belly, chest, cheeks and inner legs, rounded ears (black on the back with a white spot), pink nose, amber eyes, a long striped tail with a black tip"),
 "zebra": ("zebra", "a plains zebra: white coat with bold black stripes over the whole body, legs and face, a short upright black-and-white striped mane along the neck, dark muzzle, upright ears, dark eyes, four dark hooves, a tail with a black tuft at the end"),
}
ANAT = "Anatomy must be correct in every drawing: exactly four legs (two front, two hind), exactly one tail, exactly two ears."
AKUBI = ("Edit this image: make the cat do a big sleepy YAWN - mouth opened very wide (pink mouth, small fangs and a little curled pink tongue visible), "
         "eyes squeezed shut in happy curved lines, whiskers/cheeks pushed back, ears slightly flattened back. Change ONLY the head (mouth, eyes, ears). "
         "Keep everything else exactly the same: same sitting pose, same position, same size, same body, legs, tail, clothes, outlines and flat shading, "
         "and the same flat solid pure magenta (#FF00FF) background. Exactly four legs, one tail, two ears. No text, no motion lines.")
MAFURA = ("Edit this image: put a cozy red knitted winter scarf with two cream-white stripes near each end and a short fringe around the neck of the %s in EVERY drawing "
          "(in the back view the scarf is seen from behind, its knot and ends hanging at the back or side). Keep everything else exactly the same: same poses, same positions, "
          "same sizes, same faces, same stripes, same outlines, same flat solid pure magenta (#FF00FF) background. Do not add or remove any legs, tails or ears. No text.")

def ura_no_bun(mid):
    d, k = KARADA[mid]
    return ("The attached image is the character sheet of a %s villager (%s). Draw a SPRITE SHEET of this SAME character: identical face, colors, %soutline thickness "
            "and flat picture-book shading as the reference. Layout: 3 drawings side by side in ONE row (3 columns x 1 row). Reading order left to right: "
            "(1) standing calmly on four legs exactly like the reference, side view facing right (this is the size reference). "
            "(2) WALKING AWAY from the viewer, seen from directly BEHIND: we see its back, rump and the back of its head and ears; the tail is in the middle of the rump hanging/curving naturally; "
            "mid-stride - one hind leg forward and the other back so the legs are clearly walking; the face is NOT visible. "
            "(3) WALKING TOWARD the viewer, seen from directly in FRONT: face looking at the viewer with a friendly expression, chest toward us, mid-stride - one front leg stepping forward and lifted a little, "
            "hind legs partly visible behind the front legs; the tail may peek out behind. "
            "Drawings (2) and (3) have the same head size as drawing (1). "
            "Rules: every drawing centered in its own cell with generous empty space between drawings; drawings must not touch or overlap each other; no borders, no grid lines, no labels, "
            "no numbers, no text, no ground, no shadows, no motion lines, no afterimages or ghost copies of any body part. No clothes, no accessories. %s "
            "Background: one perfectly flat solid pure magenta (#FF00FF) everywhere."
            % (d, k, "" if mid == "ao" else "stripe style, ", ANAT + ("" if mid == "ao" else " Stripes on the back view and front view must match the side view (stripes on legs and tail too).")))

def shigoto(na):
    """na ＝ ao_akubi / ao_akubi__mafura / <id>_sheet_ura / <id>_sheet_ura__mafura （後ろに _2 等を付けると別の名前で描き直す）"""
    base = na.split("__")[0]; mafura = "__mafura" in na
    try:
        if base.startswith("ao_akubi"):
            tk.yobu(na, AKUBI, [os.path.join(MOTO, "ao_suwaru%s.png" % ("__mafura" if mafura else ""))], "1:1")
        else:
            mid = base.split("_")[0]
            if mafura: tk.yobu(na, MAFURA % KARADA[mid][0], [os.path.join(MOTO, base + ".png")], "16:9", okisa="2K")
            else: tk.yobu(na, ura_no_bun(mid), [os.path.join(MOTO, mid + "_kijun.png")], "16:9", okisa="2K")
    except SystemExit as x: print("  ★しくじり", na, str(x)[:400])

def soroeru(erabi=None):
    """erabi: {元絵の基の名前: 使う元絵の名前}（描き直した方を使う時）"""
    erabi = erabi or {}; deta = []
    def dasu(na, e, ritsu):
        im, (w, h, r) = ns.oku(e, ritsu, "hako"); im.save(os.path.join(SAKI, na + ".png"), optimize=True); deta.append("%s　幅×高さ %d×%d　率 %s" % (na, w, h, r))
    for tsuke in ["", "__mafura"]:
        m = os.path.join(MOTO, erabi.get("ao_akubi" + tsuke, "ao_akubi" + tsuke) + ".png")
        if os.path.exists(m):
            e = ns.nuku(Image.open(m)); dasu("ao_akubi" + tsuke, e, 0.5 * 1024 / e.shape[0])
        for mid in KARADA:
            m = os.path.join(MOTO, erabi.get(mid + "_sheet_ura" + tsuke, mid + "_sheet_ura" + tsuke) + ".png")
            if not os.path.exists(m): continue
            ko = ns.katamari(ns.nuku(Image.open(m)), 3, 1)
            if len(ko) != 3: print("  ★ますの数が合わない", m, len(ko)); continue
            x0, x1, y0, y1 = ns.hako(ko[0]); ritsu = ns.TAKASA / float(y1 - y0)
            dasu("%s_aruku_oku%s" % (mid, tsuke), ko[1], ritsu); dasu("%s_aruku_temae%s" % (mid, tsuke), ko[2], ritsu)
    return deta

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "tsukuru":
        ts = [threading.Thread(target=shigoto, args=(n,)) for n in a[1:]]
        for t in ts: t.start()
        for t in ts: t.join()
    elif a[0] == "soroeru":
        erabi = dict(x.split("=") for x in a[1:])
        for l in soroeru(erabi): print(" ", l)
