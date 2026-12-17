#!/usr/bin/env python3
"""単色（マゼンタ）の背景を抜き、並べ絵を切り分け、大きさと足元をそろえる。画面の役・2026-12-16（頼み2で作り直し）。
使い方: python3 道具/抜いてそろえる.py      （絵/元/ の絵 → 絵/ao_ポーズ[__着る物].png）

決めた値：枠 512×512／足元 y=480／立つ姿の体の高さ 430（これが物差し）／左右は体の箱の真ん中を x=256。
  ・1枚絵（元 1024）は縮める率 0.5。
  ・並べ絵は、同じ紙の中の「立つ」の高さが 430 になる率で全部を縮める（＝頭の大きさがそろう）。
  ・歩きの並べ絵には立つが無いので、4コマの高さの真ん中が 430 になる率。左右は「体の上半分の重心」でそろえる（足を開いても体が揺れない）。
  ・枠からはみ出す絵（跳ねる）だけ、入る所まで縮める。
着る物を足す時：下の KIMONO に名前を足し、絵/元/ に「元の名前__着る物.png」を置く（道具/着せる.py が作る）。"""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage

KOKO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTO = os.path.join(KOKO, "絵", "元"); SAKI = os.path.join(KOKO, "絵")
WAKU, ASHIMOTO, MANNAKA, TAKASA = 512, 480, 256, 430
T0, T1 = 70.0, 170.0          # 背景色からの遠さ：T0 より近い＝透ける／T1 より遠い＝絵
KIMONO = ["", "mafura"]
# 1枚絵：元の名前 → ポーズ
ICHIMAI = {"ao_kijun": "tatsu", "ao_suwaru": "suwaru", "ao_hanasu": "hanasu"}
# 並べ絵：元の名前 → (列, 段, [左上から右へのポーズ。None＝使わない], 物差し)
NARABE = {
    "sheet_aruku2":  (2, 2, ["aruku1", "aruku2", "aruku3", "aruku4"], "aruki"),
    "sheet_ugoki":   (3, 2, ["tatsu_", "shippo", "nobi", "kezukuroi", "neru", "furimuku"], 0),
    "sheet_kimochi": (2, 2, ["tatsu_", "kashige", "yorokobu", "haneru"], 0),
}
# 着る物つきの「立つ」は、気持ちの並べ絵の1コマ目を使う（基準の絵には着せていない）
KIMONO_NO_TATSU = "sheet_kimochi"

def nuku(im):
    p = np.asarray(im.convert("RGB")).astype(np.float32)
    fuchi = np.concatenate([p[:6].reshape(-1, 3), p[-6:].reshape(-1, 3), p[:, :6].reshape(-1, 3), p[:, -6:].reshape(-1, 3)])
    kagi = np.median(fuchi, axis=0)                       # 背景の色は縁から測る
    tooi = np.sqrt(((p - kagi) ** 2).sum(axis=2))
    a = np.clip((tooi - T0) / (T1 - T0), 0, 1)
    haba = max(3, round(3 * p.shape[0] / 1024))           # 大きい絵は縁の幅も広げる
    soba = ndimage.binary_dilation(tooi < T0, iterations=haba)
    a = np.where(soba, a, 1.0)                            # 体の中のピンク（耳・肉球）は透かさない
    _, (iy, ix) = ndimage.distance_transform_edt(a < 0.995, return_indices=True)
    iro = p[iy, ix]                                       # 縁の色は近い絵の色を借りる（紫のにじみを残さない）
    a = ndimage.minimum_filter(a, size=2 * haba - 1)      # 縁をけずる
    return np.dstack([iro, a[..., None] * 255]).astype(np.uint8)

def katamari(rgba, retsu, dan):
    """並べ絵を、ますごとの絵に分ける。小さいごみ・動きの線は捨てる。"""
    a = rgba[:, :, 3] > 128
    lab, n = ndimage.label(a)
    H, W = a.shape; masu = {}
    if n == 0: return masu
    ookisa = ndimage.sum(a, lab, range(1, n + 1)); omoshin = ndimage.center_of_mass(a, lab, range(1, n + 1))
    for i in range(n):
        m = (min(int(omoshin[i][0] * dan / H), dan - 1), min(int(omoshin[i][1] * retsu / W), retsu - 1))
        masu.setdefault(m, []).append((ookisa[i], i + 1))
    out = {}
    for (d, r), lst in masu.items():
        ichiban = max(s for s, _ in lst)
        nokosu = [l for s, l in lst if s >= ichiban * 0.03]          # 体の3%より小さい物は捨てる
        m = np.isin(lab, nokosu); m = ndimage.binary_dilation(m, iterations=4)
        ys, xs = np.where(m)
        e = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        e[~m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]] = 0
        out[d * retsu + r] = e
    return out

def hako(e):
    a = e[:, :, 3] > 128
    ys = np.where(a.any(axis=1))[0]; xs = np.where(a.any(axis=0))[0]
    return xs.min(), xs.max() + 1, ys.min(), ys.max() + 1

def oku(e, ritsu, jiku="hako"):
    """縮めて、枠に置く。jiku: hako＝体の箱の真ん中／ue＝上半分の重心（歩き）。"""
    x0, x1, y0, y1 = hako(e); e = e[y0:y1, x0:x1]
    w, h = e.shape[1] * ritsu, e.shape[0] * ritsu
    if w > WAKU - 8 or h > ASHIMOTO - 8:                            # はみ出す絵だけ縮める
        ritsu *= min((WAKU - 8) / w, (ASHIMOTO - 8) / h)
    im = Image.fromarray(e).resize((max(1, round(e.shape[1] * ritsu)), max(1, round(e.shape[0] * ritsu))), Image.LANCZOS)
    a = np.asarray(im)[:, :, 3]
    if jiku == "ue":
        ue = a[: int(a.shape[0] * 0.55)] > 128
        mx = np.where(ue)[1].mean() + UE_NO_ZURE
    else:
        mx = im.size[0] / 2
    waku = Image.new("RGBA", (WAKU, WAKU), (0, 0, 0, 0))
    hidari = int(round(MANNAKA - mx)); hidari = max(0, min(WAKU - im.size[0], hidari))
    waku.paste(im, (hidari, ASHIMOTO - im.size[1]), im)
    b = np.array(waku)
    return Image.fromarray(ten_wo_kesu(b)), (im.size[0], im.size[1], round(ritsu, 3))

def ten_wo_kesu(b):
    """抜き残しの点（マゼンタ寄りの色。明るいのも、絵の色と混ざって暗いのも）を消す。
    ふちの近く（透けた所から2点以内）は透かす。絵の中に取り残された点は、すぐ隣の絵の色で塗る。"""
    from scipy import ndimage
    b = b.copy(); c = b.astype(int)
    for _ in range(3):
        ten = (c[:, :, 3] > 20) & (c[:, :, 0] - c[:, :, 1] > 45) & (c[:, :, 2] - c[:, :, 1] > 45) & (abs(c[:, :, 0] - c[:, :, 2]) < 90)
        if not ten.any(): break
        fuchi = ndimage.binary_dilation(c[:, :, 3] <= 20, iterations=2)
        b[ten & fuchi] = 0
        naka = ten & ~fuchi
        if naka.any():
            ii = ndimage.distance_transform_edt(ten | (c[:, :, 3] <= 20), return_distances=False, return_indices=True)   # 一番近い「絵の色」の場所
            b[naka, :3] = b[ii[0][naka], ii[1][naka], :3]
        c = b.astype(int)
    b[b[:, :, 3] == 0] = 0
    return b

UE_NO_ZURE = 0.0   # 歩きの「上半分の重心」と「体の箱の真ん中」の差（1コマ目で測る）

# 絵の型が左向きに描いてしまったコマ（描き直しても直らなかった物）。左右を返して右向きにそろえる
HANTEN = {"zebra": ["aruku3", "nobi"]}

def yaru(kimono, mura="ao"):
    """mura＝村人の名前（絵の名前の頭）。アオちゃん以外の元絵は 絵/元/<mura>_kijun・_suwaru・_hanasu・_sheet_….png"""
    global UE_NO_ZURE
    def moto_no_na(moto): return moto if mura == "ao" else mura + "_" + moto[3:] if moto.startswith("ao_") else mura + "_" + moto
    tsuke = ("__" + kimono) if kimono else ""
    deta = []
    def dasu(pose, e, ritsu, jiku="hako"):
        if pose in HANTEN.get(mura, []): e = e[:, ::-1].copy()
        im, (w, h, r) = oku(e, ritsu, jiku)
        im.save(os.path.join(SAKI, "%s_%s%s.png" % (mura, pose, tsuke)), optimize=True)
        deta.append("%s_%s%s　幅×高さ %d×%d　率 %s" % (mura, pose, tsuke, w, h, r))
    for moto, pose in ICHIMAI.items():
        if kimono and pose == "tatsu": continue
        m = os.path.join(MOTO, moto_no_na(moto) + tsuke + ".png")
        if not os.path.exists(m): print("  無い:", m); continue
        e = nuku(Image.open(m)); dasu(pose, e, 0.5 * 1024 / e.shape[0])
    for moto, (retsu, dan, poses, monosashi) in NARABE.items():
        m = os.path.join(MOTO, moto_no_na(moto) + tsuke + ".png")
        if not os.path.exists(m): print("  無い:", m); continue
        ko = katamari(nuku(Image.open(m)), retsu, dan)
        if len(ko) != len(poses): print("  ★ますの数が合わない %s：%d個（%d個のはず）" % (moto, len(ko), len(poses))); continue
        if monosashi == "aruki":
            ritsu = TAKASA / float(np.median([hako(ko[i])[3] - hako(ko[i])[2] for i in ko]))
            x0, x1, y0, y1 = hako(ko[0]); e0 = ko[0][y0:y1, x0:x1]
            ue = e0[: int(e0.shape[0] * 0.55), :, 3] > 128
            UE_NO_ZURE = (e0.shape[1] / 2 - np.where(ue)[1].mean()) * ritsu     # 1コマ目は箱の真ん中に来る
        else:
            ritsu = TAKASA / float(hako(ko[monosashi])[3] - hako(ko[monosashi])[2])
        for i, pose in enumerate(poses):
            if pose == "tatsu_":
                if kimono and moto == KIMONO_NO_TATSU: dasu("tatsu", ko[i], ritsu)
                continue
            dasu(pose, ko[i], ritsu, "ue" if monosashi == "aruki" else "hako")
    return deta

if __name__ == "__main__":
    arg = sys.argv[1:]; MURA_NA = "ao"
    if "--mura" in arg: i = arg.index("--mura"); MURA_NA = arg[i + 1]; arg = arg[:i] + arg[i + 2:]
    for k in (arg or KIMONO):
        k = "" if k in ("nashi", "-") else k
        print("【%s・着る物：%s】" % (MURA_NA, k or "無し"))
        for l in yaru(k, MURA_NA): print(" ", l)
    for f in ["fukei_hare_a", "fukei_xmas_a"]:
        saki = os.path.join(SAKI, f + ".jpg")
        if not os.path.exists(saki): Image.open(os.path.join(MOTO, f + ".png")).convert("RGB").save(saki, quality=88)
