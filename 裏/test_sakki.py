# 実験13：係の入力に『さっき』行（村人ごとに直前1往復・5分で消す）。KAKARI_SAKKI=1 の時だけ。
import os, sys, unittest, importlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
class T(unittest.TestCase):
    def test(self):
        a0 = sys.argv; sys.argv = ["kakari.py"]; os.environ["KAKARI_SAKKI"] = "1"; import kakari; importlib.reload(kakari)
        p = "村人：アオちゃん\n思い出：\n- a\n相手：今は？"
        self.assertEqual(kakari.sakki_ireru("アオちゃん", p, now=100), p)          # まだ無い
        kakari.sakki_oboeru("アオちゃん", "好きな色は？", "水色でしょ。", now=100)
        self.assertEqual(kakari.sakki_ireru("アオちゃん", p, now=200), "村人：アオちゃん\n思い出：\n- a\nさっき：ユイ『好きな色は？』／アオちゃん『水色でしょ。』\n相手：今は？")
        self.assertEqual(kakari.sakki_ireru("タイガー", p, now=200), p)            # 村人ごと
        self.assertEqual(kakari.sakki_ireru("アオちゃん", p, now=100 + 301), p)    # 5分で消える
        os.environ["KAKARI_SAKKI"] = "0"; importlib.reload(kakari); sys.argv = a0; kakari.sakki_oboeru("アオちゃん", "x", "y", now=1)
        self.assertEqual(kakari.sakki_ireru("アオちゃん", p, now=2), p)            # 既定は入れない＝今の村は変わらない
if __name__ == "__main__": unittest.main()
