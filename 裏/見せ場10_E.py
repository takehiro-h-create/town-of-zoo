# 頼み5：見せ場「今年のクリスマスは、アオちゃんと一緒だね」の言い換え10本を、本番と同じ経路(kakari.hanasu)で通す。
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["kakari.py", os.path.join(basho.ZUNOU, "実験6/鍛えたAI")]
os.environ["HF_HUB_OFFLINE"] = "1"; os.environ["KAKARI_SHIN"] = "1"; os.environ["KAKARI_DATA"] = os.path.join(H, "試し場2")
import kakari
Q = ["今年のクリスマスは、アオちゃんと一緒だね", "クリスマス、今年はアオちゃんといっしょだ", "もうすぐクリスマスだね", "アオちゃん、クリスマスなにする？",
     "クリスマスって、アオちゃんと会った日だよね", "12月25日、アオちゃんとすごしたいな", "今年もクリスマスが来るね。アオちゃんがいてくれてうれしい", "ねえアオちゃん、クリスマスの予定ある？",
     "クリスマスプレゼント、アオちゃんに何かあげようかな", "もうクリスマスかあ。アオちゃんとはもう2年だね"]
out = []
for q in Q:
    r = kakari.hanasu("アオちゃん", q, "2026-12-21")
    out.append(dict(toi=q, henji=r["henji"], omoide=[m["text"] for m in r["omoide"]]))
    out[-1]["nyuryoku_mem"] = r["omoide"]
    print(q, "→", r["henji"], [m["text"] for m in r["omoide"]], flush=True)
json.dump(out, open(os.path.join(H, "見せ場10_結果_E.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
