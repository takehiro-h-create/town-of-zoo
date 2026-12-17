# 意味で選ぶ部品の試験（元のAIを読むので1〜3分かかる）。実行: HF_HUB_OFFLINE=1 <venv>/bin/python -m unittest test_imi -v
import unittest, json, os
H = os.path.dirname(os.path.abspath(__file__))
from mlx_lm import load
import omoide
_m, _t = load(os.environ.get("IMI_MODEL", "Qwen/Qwen3.5-4B")); IMI = omoide.Imi(_m, _t, os.path.join(H, "思い出_埋め込み_元.npz"))
X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))

def hit(x, R):
    return any((r["fid"] == x["fid"]) if x["fid"] else any(k in r["text"] for k in x["kotae_event"]) for r in R)

class Imi(unittest.TestCase):
    def test_選ぶ60問で3行入れて正しい思い出が入る数(self):
        S = [x for x in X if x["shu"] == "選ぶ"]
        n = sum(hit(x, omoide.erabu_imi(IMI, x["mura"], x["toi"], x["kyou"], k=3, hi_de_shiboru=False)) for x in S)
        print("選ぶ top3(足さない判断つき):", n, "/", len(S)); self.assertGreaterEqual(n, 30)      # 手がかりだけの部品は23だった
    def test_言い換えでも選べる(self):
        # 「クリーミーなラーメン」→ 手がかりの重なりは弱いが、意味で「鶏白湯塩ラーメン」の思い出に届く
        R = omoide.erabu_imi(IMI, "タイガー", "またあのクリーミーなラーメン食べたいな", "2026-12-10", k=3, hi_de_shiboru=False)
        self.assertTrue(any("鶏白湯" in r["text"] for r in R), R)
    def test_知らない事には何も足さない(self):
        for q in ("私の靴のサイズ、何センチか知ってる？", "私の血液型、何型か当ててみて！"):
            self.assertEqual(omoide.erabu_imi(IMI, "アオちゃん", q, "2026-12-15", k=3, hi_de_shiboru=False), [], q)
    def test_部品だけの数は固定の数と同じ(self):
        # 抜けた時に気づく用：選ぶ60問・思い出す60問で、上位3件に正しい思い出が入る数（並べ替えだけ。足さない判断は外して数える）
        for shu, lo in (("選ぶ", 33), ("思い出す", 53)):
            S = [x for x in X if x["shu"] == shu]
            n = sum(hit(x, omoide.erabu_imi(IMI, x["mura"], x["toi"], x["kyou"], k=3, hi_de_shiboru=False, abstain=False)) for x in S)
            self.assertGreaterEqual(n, lo - 1, shu)
    def test_一言が空でも落ちない(self):
        for q in ("", "  ", "…"): self.assertEqual(omoide.erabu_imi(IMI, "タイガー", q, "2026-12-15", k=3), [], repr(q))
    def test_今日より先は出さない(self):
        for r in omoide.erabu_imi(IMI, "タイガー", "カナ先輩の紙ヤスリ何番だっけ？", "2026-10-01", k=3): self.assertLessEqual(r["date"], "2026-10-01")
if __name__ == "__main__": unittest.main()
