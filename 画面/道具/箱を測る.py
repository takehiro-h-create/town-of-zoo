#!/usr/bin/env python3
"""ポーズごとの「体の箱」（512の枠の中で絵がある所。着ない絵と着る物つきを合わせた広い方）を測り、村.html の決まった1行に書く。
吹き出しを体に重ねないための物差し。絵を作り直したら流す： python3 道具/箱を測る.py   （--miru-dake で書かずに出すだけ）"""
import os, sys, glob, json, re, numpy as np
from PIL import Image
KOKO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def hakaru(mae="ao"):
    h = {}
    for f in sorted(glob.glob(os.path.join(KOKO, "絵", mae + "_*.png"))):
        pose = os.path.basename(f)[len(mae) + 1:-4].split("__")[0]
        a = np.asarray(Image.open(f).convert("RGBA"))[:, :, 3] > 40
        ys = np.where(a.any(axis=1))[0]; xs = np.where(a.any(axis=0))[0]
        b = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
        o = h.get(pose)
        h[pose] = b if not o else [min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3])]
    return h
if __name__ == "__main__":
    h = {os.path.basename(f)[:-10]: hakaru(os.path.basename(f)[:-10]) for f in sorted(glob.glob(os.path.join(KOKO, "絵", "*_tatsu.png")))}   # 村人ごと
    gyou = "  var HAKO = " + json.dumps(h, separators=(",", ":")) + ";   // ←道具/箱を測る.py が書く行（手で直さない）"
    print(gyou)
    if "--miru-dake" not in sys.argv:
        p = os.path.join(KOKO, "村.html"); t = open(p, encoding="utf-8").read()
        ms = re.findall(r"^  var HAKO = .*$", t, re.M)
        if len(ms) != 1: sys.exit("止め：村.html に HAKO の行が %d 個（1個のはず）" % len(ms))
        open(p, "w", encoding="utf-8").write(t.replace(ms[0], gyou))
