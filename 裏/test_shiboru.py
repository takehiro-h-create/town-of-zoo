# さっき行の絞り（KAKARI_SAKKI_SHIBORU=1）：短い聞き返し、または『前』『今は』『それ』等を含む一言の時だけ・2分。
import os, sys, unittest, importlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
class T(unittest.TestCase):
    def test(self):
        a0 = sys.argv; sys.argv = ["kakari.py"]; os.environ.update(KAKARI_SAKKI="1", KAKARI_SAKKI_SHIBORU="1"); import kakari; importlib.reload(kakari); sys.argv = a0
        p = "村人：アオちゃん\n相手：x"; kakari.sakki_oboeru("アオちゃん", "楽しい？", "楽しいね。", now=0)
        f = lambda t, n=60: "さっき" in kakari.sakki_ireru("アオちゃん", p, now=n, hitokoto=t)
        for t in ["それで？", "なんで？", "え？", "ほんとに？", "マジで？", "それは前の話だよ、今は抹茶だよ", "今はちがうよ"]: self.assertTrue(f(t), t)
        for t in ["元気だった？", "今日の給食おいしかった", "クリスマス楽しみだね"]: self.assertFalse(f(t), t)
        self.assertFalse(f("それで？", 121))                          # 2分で消える
        os.environ["KAKARI_SAKKI_SHIBORU"] = "0"; sys.argv = ["kakari.py"]; importlib.reload(kakari); sys.argv = a0
if __name__ == "__main__": unittest.main()
