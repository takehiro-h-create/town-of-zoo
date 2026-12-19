#!/usr/bin/env python3
"""写真1枚 → 村人の絵（立ち姿）1枚。画面の役・2026-12-16（頼み7）。
  python3 道具/写真から村人.py 写真.jpg [名前]      試し：1枚作って、かかった秒を出す
声の係（/mukae）からも tsukuru() を呼ぶ。
・絵の型（Gemini）を呼ぶのは1回だけ。写真は絵の型にだけ送る（ほかへは出さない）。鍵は 絵を作る.py が鍵束からその中でだけ読む。
・絵柄の手本に、村のアオちゃんの基準の絵（絵/元/ao_kijun.png）を一緒に渡す＝村の絵と同じ絵柄になる。
・できた絵は背景を抜き、村の絵と同じ枠（512×512・足元 y=480・体の高さ 430）に置いて 絵/mukae/ に書く。
"""
import os, sys, io, time, importlib.util
from PIL import Image, ImageOps

DOUGU = os.path.dirname(os.path.abspath(__file__)); KOKO = os.path.dirname(DOUGU)
MOTO = os.path.join(KOKO, "絵", "元"); SAKI = os.path.join(KOKO, "絵", "mukae")

def _yomu(na, fairu):
    sp = importlib.util.spec_from_file_location(na, os.path.join(DOUGU, fairu)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
_e = _yomu("e_wo_tsukuru", "絵を作る.py"); _n = _yomu("nuite_soroeru", "抜いてそろえる.py")

STYLE = "a warm, soft Japanese picture-book illustration style with clean dark-gray outlines and gentle flat shading with a few soft highlights, slightly simplified cute proportions (head a little larger)"
BUN = ("The FIRST image is a photo of a real pet animal. The LAST image is a cat villager from a cozy village game - use it ONLY as the art-style reference. "
       "Draw the animal from the photo as a villager of the same game, in exactly the same art style as the reference cat: " + STYLE + ". "
       "Keep the animal's own species, coat color, markings and eye color from the photo (ignore any warm or colored tint from the room lighting or photo filter: use the animal's true coat color). "
       "Pose: standing calmly on all four legs, full body in side view facing RIGHT, head turned slightly toward the viewer, tail relaxed, gentle friendly expression. "
       "No clothes, no accessories, no people. Correct anatomy for its species. The whole body including ears, feet and tail fully inside the frame with a margin. "
       "Background: one perfectly flat solid pure magenta color (#FF00FF) filling the entire image, no ground, no shadow, no gradient, no text.")

def shiro_awase(im):
    """色かぶりを取る（グレーワールド）：写真全体の平均が灰色になるよう、赤・緑・青の強さをそろえる。強すぎる直しは0.6〜1.6倍で止める"""
    import numpy as np
    a = np.asarray(im).astype(float); m = a.reshape(-1, 3).mean(0); k = np.clip(m.mean() / np.maximum(m, 1), 0.6, 1.6)
    return Image.fromarray(np.clip(a * k, 0, 255).astype("uint8"))

def tsukuru(shashin, namae="mukae"):
    """shashin＝写真のバイト列か道のり。戻り値 {"e": 絵/mukae/◯.png の名前, "byou": 秒}。失敗は RuntimeError（理由つき）。"""
    os.makedirs(SAKI, exist_ok=True); os.makedirs(os.path.join(MOTO, "むかえ"), exist_ok=True)
    im = Image.open(io.BytesIO(shashin) if isinstance(shashin, (bytes, bytearray)) else shashin)
    im = ImageOps.exif_transpose(im).convert("RGB"); im.thumbnail((1536, 1536))
    im = shiro_awase(im)                         # 照明やフィルターの色かぶり（電球の黄色など）を取ってから渡す（12/18 アオちゃんが茶色に描かれた）
    toki = time.strftime("%Y%m%d_%H%M%S")
    shashin_michi = os.path.join(MOTO, "むかえ", "写真_最新.jpg"); im.save(shashin_michi, "JPEG", quality=90)   # 絵の型へ渡すための仮の置き場（配らない所・毎回上書き）
    t0 = time.time()
    try: out = _e.yobu("mukae_" + toki, BUN, [shashin_michi, os.path.join(MOTO, "ao_kijun.png")], "1:1")
    except SystemExit as x: raise RuntimeError(str(x)[:300])
    byou = round(time.time() - t0, 1)
    b = _n.nuku(Image.open(out)); x0, x1, y0, y1 = _n.hako(b)
    e, _ = _n.oku(b, _n.TAKASA / (y1 - y0))
    na = "mukae_%s.png" % toki; e.save(os.path.join(SAKI, na))
    return {"e": na, "byou": byou}

if __name__ == "__main__":
    r = tsukuru(sys.argv[1]); print("できた 絵/mukae/%s 絵の型 %.1f 秒" % (r["e"], r["byou"]))
