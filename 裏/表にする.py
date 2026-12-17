# 測定の結果を表1つにする。使い方: python3 表にする.py 測定の接頭辞
import sys, json, os
H = os.path.dirname(os.path.abspath(__file__)); pre = sys.argv[1]
R = {k: json.load(open(os.path.join(H, "%s_%s.json" % (pre, k)), encoding="utf-8")) for k in ("なし", "あり")}
G = [("記憶：見せ場", ["見せ場"]), ("記憶：思い出す", ["思い出す"]), ("記憶：選ぶ", ["選ぶ"]), ("3頭の個性", ["個性"]), ("知らない事", ["知らない"])]
def cnt(A, ss): X = [o for o in A if o["shu"] in ss]; return sum(o["ok"] for o in X), len(X)
L = ["| 分類 | ファイルなし | ファイルあり |", "|---|---|---|"]
for n, ss in G:
    a, b = cnt(R["なし"], ss), cnt(R["あり"], ss); L.append("| %s | %d/%d (%d%%) | %d/%d (%d%%) |" % (n, a[0], a[1], 100 * a[0] // a[1], b[0], b[1], 100 * b[0] // b[1]))
mem = ["見せ場", "思い出す", "選ぶ"]
for n, ss in (("記憶の合計", mem), ("全体", sum([g[1] for g in G], []))):
    a, b = cnt(R["なし"], ss), cnt(R["あり"], ss); L.append("| **%s** | %d/%d (%d%%) | %d/%d (%d%%) |" % (n, a[0], a[1], 100 * a[0] // a[1], b[0], b[1], 100 * b[0] // b[1]))
print("\n".join(L))
