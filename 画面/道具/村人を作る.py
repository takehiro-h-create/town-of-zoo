#!/usr/bin/env python3
"""村人1頭ぶんの元絵を、絵の型（Gemini）に作らせる。アオちゃんと同じ手順（基準1枚 → 1枚絵2 ＋ 並べ絵3 → マフラーつき5）。
使い方:  python3 道具/村人を作る.py tiger kijun      基準の1枚（写真＋アオちゃんの基準＝絵柄の手本）
         python3 道具/村人を作る.py tiger nokori     座る・話す・歩き4コマ・動き6つ・気持ち4つ（基準から）
         python3 道具/村人を作る.py tiger mafura     上の5枚にマフラーを巻く
         （後ろに名前を付けると、その絵だけ作り直す： … nokori sheet_kimochi）
出来た元絵は 絵/元/<id>_….png。そのあと 道具/抜いてそろえる.py --mura <id> で 絵/<id>_ポーズ.png になる。
鍵は 絵を作る.py の中でだけ読む。呼んだ回数は 絵/元/呼んだ記録.jsonl。"""
import os, sys, threading, importlib.util
KOKO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MOTO = os.path.join(KOKO, "絵", "元")
sp = importlib.util.spec_from_file_location("tsukuru", os.path.join(KOKO, "道具", "絵を作る.py")); tk = importlib.util.module_from_spec(sp); sp.loader.exec_module(tk)

MURA = {
 "tiger": dict(
   doubutsu="tiger", shashin=["tiger_1.jpg", "tiger_2.jpg"],
   karada="a tiger: orange fur with bold black stripes, white-cream belly, chest, cheeks and inner legs, rounded ears (black on the back with a white spot), pink nose, amber eyes, a long striped tail with a black tip",
   seikaku="She is a gentle, kind big-sister character: soft warm eyes with small eyelashes, a calm friendly smile. Not scary at all: no bared teeth, no claws showing.",
   shippo="tail raised in a soft curve",
   kezukuroi="GROOMING: sitting, licking one raised front paw, eyes closed.",
   neru="SLEEPING: curled up lying down on its side in a round ball, eyes closed, tail wrapped around the body.",
   nobi="a big cat STRETCH: front legs extended forward flat on the ground, chest low, rump raised high, tail up, eyes closed happily."),
 "zebra": dict(
   doubutsu="zebra", shashin=["zebra_1.jpg", "zebra_2.jpg"],
   karada="a plains zebra: white coat with bold black stripes over the whole body, legs and face, a short upright black-and-white striped mane along the neck, dark muzzle, upright ears, dark eyes, four dark hooves, a tail with a black tuft at the end",
   seikaku="He is a teasing, slightly smug character who secretly likes the others: half-lidded confident eyes, one eyebrow raised, a small sly smirk. Cute and likeable, not evil.",
   shippo="tail hanging down with a slight swing",
   kezukuroi="GROOMING: standing on four legs, neck bent around to nibble and scratch its own shoulder, eyes closed.",
   neru="SLEEPING: lying down on its belly with all four legs folded under the body, neck curled so the head rests on the ground, eyes closed.",
   nobi="a big STRETCH: front legs extended far forward with chest lowered in a playful bow, rump raised high, eyes closed happily."),
}
STYLE = "a warm, soft Japanese picture-book illustration style with clean dark-gray outlines and gentle flat shading with a few soft highlights, slightly simplified cute proportions (head a little larger)"
BG = "Background: one perfectly flat solid pure magenta color (#FF00FF) filling the entire image, no ground, no shadow, no gradient, no text."

def bun_no_hyou(mid):
    m = MURA[mid]; d = m["doubutsu"]
    stripes = "The stripe pattern must look natural and consistent: similar stripes on the left and right side of the body, stripes on all four legs and the tail, no stripes floating off the body."
    anat = "Anatomy must be correct in every drawing: exactly four legs (two front, two hind), exactly one tail, exactly two ears. " + stripes
    head = "The attached image is the character sheet of a %s villager (%s). Draw a SPRITE SHEET of this SAME character: identical face, colors, stripe style, outline thickness and flat picture-book shading as the reference." % (d, m["karada"])
    tail = "Rules: every drawing is the same scale (same head size), centered in its own grid cell with generous empty space between drawings; drawings must not touch or overlap each other; no borders, no grid lines, no labels, no numbers, no text, no ground, no shadows, no motion lines, no speed lines, no afterimages or ghost copies of any body part. " + anat + " Background: one perfectly flat solid pure magenta (#FF00FF) everywhere."
    one = "The attached image is the character sheet of a %s villager (%s). Draw this SAME character (identical face, colors, stripe style, outline thickness and flat picture-book shading) in a new pose: " % (d, m["karada"])
    one_tail = " Full body inside the frame with a margin. No clothes, no accessories. Exactly four legs, one tail, two ears. " + stripes + " " + BG
    return {
     "kijun": ("These photos show a real %s. The LAST image is a cat villager from a cozy village game - it is ONLY the art-style reference. Draw a %s (%s) as another villager of the same game, in exactly the same art style as the cat: %s. %s Pose: standing calmly on all four legs, full body in side view facing RIGHT, head turned slightly toward the viewer, %s. No clothes, no accessories. Exactly four legs, one tail, two ears. %s The whole body including ears, feet and tail must be fully inside the frame with a margin. %s"
               % (d, d, m["karada"], STYLE, m["seikaku"], m["shippo"], stripes, BG), "1:1", None),
     "suwaru": (one + "SITTING calmly on its haunches, body turned three-quarters toward the viewer and facing right, front legs straight, tail resting on the ground beside the body, mouth closed, same expression as the reference." + one_tail, "1:1", None),
     "hanasu": (one + "SITTING on its haunches exactly as when resting, body turned three-quarters toward the viewer and facing right, but TALKING: mouth open in a friendly way, lively eyes." + one_tail, "1:1", None),
     "sheet_aruku2": (head + " Layout: 4 drawings in a grid of 2 columns x 2 rows. They are the 4 key frames of a side-view WALK CYCLE. STRICT: in ALL four frames (top row AND bottom row) the %s walks to the RIGHT: the head is at the RIGHT end of each drawing and the tail at the LEFT end, body in clean side profile, %s; never facing left, never mirrored, never turned to the viewer. It is really walking with long strides, not standing. Reading order (top-left, top-right, bottom-left, bottom-right): Frame 1 CONTACT: legs spread wide apart - near front leg stretched far forward, near hind leg stretched far back, far legs crossing the other way. Frame 2 PASSING: near front leg vertical under the shoulder bearing weight, far front leg lifted high and bent, hind legs passing each other under the body. Frame 3 CONTACT (mirror of frame 1): far front leg stretched far forward, near front leg stretched far back, near hind leg forward, far hind leg back. Frame 4 PASSING (mirror of frame 2): far front leg vertical bearing weight, near front leg lifted high and bent off the ground. The leg positions must be clearly different between the four frames; the body size and head must be identical in all four. " % (d, m["shippo"]) + tail, "1:1", "2K"),
     "sheet_ugoki": (head + " Layout: 6 drawings in a grid of 3 columns x 2 rows, the %s facing right in each. Reading order: (1) standing calmly on four legs exactly like the reference. (2) standing on four legs like the reference but the tail swished to a clearly different position, as if wagging. (3) %s (4) %s (5) %s (6) standing on four legs with the body facing right, LOOKING BACK over its shoulder toward the left with a curious face. " % (d, m["nobi"], m["kezukuroi"], m["neru"]) + tail, "3:2", "2K"),
     "sheet_kimochi": (head + " Layout: 4 drawings in a grid of 2 columns x 2 rows. Reading order: (1) standing calmly on four legs exactly like the reference, facing right. (2) LISTENING: sitting upright on its haunches facing the viewer, head tilted to one side with big curious eyes and ears pricked, mouth closed. (3) OVERJOYED: standing upright on its two hind legs, both front legs (only two) raised high in the air, eyes closed in happy arcs, big open smile; the two hind legs are on the ground - in total exactly four limbs. (4) JUMPING for joy: whole body in the air in a happy leap, facing right, all four legs clearly off the ground, tail flying, happy open mouth. " + tail, "1:1", "2K"),
    }
MAFURA = "Edit this image: put a cozy red knitted winter scarf with two cream-white stripes near each end and a short fringe around the neck of the %s in EVERY drawing. Keep everything else exactly the same: same poses, same positions, same sizes, same faces, same stripes, same outlines, same flat solid pure magenta (#FF00FF) background. Do not add or remove any legs, tails or ears. No text."
HANASU = "Edit this image: make the %s TALK - open its mouth in a friendly way (a little pink tongue visible) and make the eyes a bit livelier. Change ONLY the mouth and eyes. Keep everything else pixel-for-pixel the same: same pose, same position, same size, same body, legs, tail, ears, stripes, clothes, outlines, and the same flat solid pure magenta (#FF00FF) background. No text."
NOKORI = ["suwaru", "hanasu", "sheet_aruku2", "sheet_ugoki", "sheet_kimochi"]

def hitotsu(mid, na, kimono=""):
    m = MURA[mid]; hyou = bun_no_hyou(mid); bun, hi, okisa = hyou[na]
    saki = "%s_%s%s" % (mid, na, "__" + kimono if kimono else "")
    try:
        if na == "hanasu":      # 話す＝座るの絵の口だけ開ける（口を動かした時に体やしっぽが飛ばないように）
            tk.yobu(saki, HANASU % m["doubutsu"], [os.path.join(MOTO, "%s_suwaru%s.png" % (mid, "__" + kimono if kimono else ""))], hi)
        elif kimono: tk.yobu(saki, MAFURA % m["doubutsu"], [os.path.join(MOTO, "%s_%s.png" % (mid, na))], hi, okisa=okisa)
        elif na == "kijun": tk.yobu(saki, bun, [os.path.join(MOTO, "写真", s) for s in m["shashin"]] + [os.path.join(MOTO, "ao_kijun.png")], hi)
        else: tk.yobu(saki, bun, [os.path.join(MOTO, mid + "_kijun.png")], hi, okisa=okisa)
    except SystemExit as x: print("  ★しくじり", saki, str(x)[:300])

if __name__ == "__main__":
    mid, dan = sys.argv[1], sys.argv[2]; dore = sys.argv[3:]
    if dan == "kijun": hitotsu(mid, "kijun")
    else:
        ts = [threading.Thread(target=hitotsu, args=(mid, na, "mafura" if dan == "mafura" else "")) for na in (dore or NOKORI)]
        for t in ts: t.start()
        for t in ts: t.join()
