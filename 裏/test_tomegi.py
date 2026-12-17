# 止め木：返事に英字・簡体字が混ざったら1回だけ言い直し、まだ混ざれば村人ごとの決まった一言。元から入力にある英字（LINE 等）は混ざりと数えない。
import os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
a0 = sys.argv; sys.argv = ["kakari.py"]; import kakari; sys.argv = a0
class T(unittest.TestCase):
    def test_mazari(self):
        self.assertTrue(kakari.mazari("丁寧に thing してて", "相手：どう思ってる？"))
        self.assertTrue(kakari.mazari("我很喜欢你哦。", "相手：どう思ってる？"))
        self.assertTrue(kakari.mazari("ユイは夜而不能入だね", "相手：x"))
        self.assertTrue(kakari.mazari("気にしてる那点だけ", "相手：x"))
        self.assertFalse(kakari.mazari("LINEで送ったでしょ。", "- ユイはLINEで送った。\n相手：あれ"))
        self.assertFalse(kakari.mazari("プリントを没収されたね。", "相手：先生"))
    def test_nagare(self):
        kakari.TOMEGI_LOG = os.devnull
        g = iter(["英 word です", "言い直したよ"]); self.assertEqual(kakari.kiyomeru("タイガー", "相手：x", lambda k: next(g)), "言い直したよ")
        g = iter(["a word", "b word"]); self.assertEqual(kakari.kiyomeru("アオちゃん", "相手：x", lambda k: next(g)), kakari.KIMARI["アオちゃん"])
        g = iter(["そのまま"]); self.assertEqual(kakari.kiyomeru("ゼブラ", "相手：x", lambda k: next(g)), "そのまま")
if __name__ == "__main__": unittest.main()
