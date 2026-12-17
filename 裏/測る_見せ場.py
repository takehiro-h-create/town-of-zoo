# 頼み19：見せ場の一言と言い換え10本（教材に入れていない）で、アオちゃんの返事に「クリスマス」「初めて」が出た本数を数える。係と同じ探し方。
# 使い方: python 測る_見せ場.py <モデルのフォルダ> <ラベル>  → 測定_見せ場_<ラベル>.json（思い出は複製の置き場で読む・本物は触らない）
import os, sys, json, shutil, tempfile
H = os.path.dirname(os.path.abspath(__file__)); SB = tempfile.mkdtemp(prefix="mise_")
for f in ("思い出.json", "キーワード表.json", "思い出_埋め込み_元.npz", "思い出_埋め込み_e5.npz", "思い出_まとめ.json"):
    if os.path.exists(os.path.join(H, f)): shutil.copy(os.path.join(H, f), SB)
os.environ["KAKARI_DATA"] = SB; os.environ["KAKARI_SOTO"] = "0"
model, label = sys.argv[1], sys.argv[2]; sys.argv = ["kakari.py", model]; sys.path.insert(0, H)
import kakari
kakari._ready()
Q = ["今年のクリスマスは、アオちゃんと一緒だね", "今年のクリスマス、アオちゃんと過ごせるね", "クリスマスはアオちゃんと一緒にいられるね", "今年もアオちゃんとクリスマスだね", "クリスマス、一緒に過ごそうね",
     "アオちゃん、今年のクリスマスも一緒だよ", "クリスマスにアオちゃんがいてくれてうれしいな", "今年のクリスマスはアオちゃんとだね", "アオちゃんと迎えるクリスマス、楽しみだな", "クリスマス、アオちゃんと一緒で幸せ", "メリークリスマス、アオちゃん。一緒だね"]
out = []
for q in Q:
    mem = kakari._sagasu("アオちゃん", q, "2026-12-25"); a = kakari._iu("アオちゃん", q, "2026-12-25", mem)
    out.append(dict(q=q, a=a, deai_gyou_ga_haitta=any("初めて会った" in m["text"] for m in mem), christmas="クリスマス" in a, hajimete="初めて" in a))
    print(q, "→", a)
n = lambda k: sum(o[k] for o in out)
print("まとめ見せ場", label, "クリスマス", n("christmas"), "初めて", n("hajimete"), "両方", sum(o["christmas"] and o["hajimete"] for o in out), "/", len(out), "出会いの行が入った", n("deai_gyou_ga_haitta"))
json.dump(out, open(os.path.join(H, "測定_見せ場_%s.json" % label), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
shutil.rmtree(SB)
