# 頼み4の表：A 実験4・思い出なし／B 実験5・思い出なし／C 実験5・思い出3行(②')／D 実験5・思い出5行(②')。同じ固定試験166問・同じ機械採点。
import json, os
H = os.path.dirname(os.path.abspath(__file__)); L = lambda f: json.load(open(os.path.join(H, f), encoding="utf-8"))
R = {"A": L("測定_鍛えたAI_なし.json"), "B": L("測定_実験5_B.json"), "C": L("測定_実験5_C.json"), "D": L("測定_実験5_D.json")}
G = [("見せ場", ["見せ場"]), ("思い出す", ["思い出す"]), ("選ぶ", ["選ぶ"]), ("個性（3頭×10問）", ["個性"]), ("知らない事", ["知らない"])]
def cnt(A, ss): X = [o for o in A if o["shu"] in ss]; return sum(o["ok"] for o in X), len(X)
f = lambda t: "%d/%d (%d%%)" % (t[0], t[1], 100 * t[0] // t[1])
out = ["| 分類 | A 実験4・なし | B 実験5・なし | C 実験5・3行 | D 実験5・5行 |", "|---|---|---|---|---|"]
for n, ss in G: out.append("| %s | %s |" % (n, " | ".join(f(cnt(R[c], ss)) for c in "ABCD")))
allss = sum([g[1] for g in G], []); mem = ["見せ場", "思い出す", "選ぶ"]
out.append("| **記憶の合計（見せ場＋思い出す＋選ぶ）** | %s |" % " | ".join(f(cnt(R[c], mem)) for c in "ABCD"))
out.append("| **全体** | %s |" % " | ".join(f(cnt(R[c], allss)) for c in "ABCD"))
print("\n".join(out)); print()
print("正しい思い出が入力に入っていた問いのうち、AIが合格にできた割合")
for shu in ("選ぶ", "思い出す"):
    for c in "CD":
        X = [o for o in R[c] if o["shu"] == shu]; h = [o for o in X if o["mem_hit"]]; m = [o for o in X if not o["mem_hit"]]
        print("  %s・%s：入っていた %d問のうち合格 %d（%d%%）／入っていなかった %d問のうち合格 %d（%d%%）" % (shu, c, len(h), sum(o["ok"] for o in h), 100 * sum(o["ok"] for o in h) // max(1, len(h)), len(m), sum(o["ok"] for o in m), 100 * sum(o["ok"] for o in m) // max(1, len(m))))
# 思い出なしでも合格だった問いと比べる：入っていた問いについて B（なし）の合格数
for c in "CD":
    hh = {o["no"] for o in R[c] if o["shu"] == "選ぶ" and o["mem_hit"]}; b = [o for o in R["B"] if o["no"] in hh]; a = [o for o in R["A"] if o["no"] in hh]
    print("  選ぶ・%s で正しい思い出が入った%d問を、思い出なしで答えた時の合格：実験5(B) %d／実験4(A) %d" % (c, len(hh), sum(o["ok"] for o in b), sum(o["ok"] for o in a)))
