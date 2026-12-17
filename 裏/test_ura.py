# 裏の試験（先に書く。部品が無い間は落ちる）。実行: python3 -m unittest test_ura -v
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import unittest, json, os
H = os.path.dirname(os.path.abspath(__file__))
import saiten, omoide

def T(**k):
    d = dict(shu="思い出す", toi="これ何だっけ？", kagi=["塩辛"], ref="ユイの嫌いな食べ物は塩辛だ。", mura="タイガー", kyou="2026-12-10")
    d.update(k); return d

class Saiten(unittest.TestCase):
    def test_語が入っても好き嫌いが逆なら不合格(self):
        self.assertFalse(saiten.grade(T(), "塩辛、好きだったよね。")["ok"])
        self.assertTrue(saiten.grade(T(), "塩辛は嫌いだったね。")["ok"])
    def test_答えの語が無ければ不合格(self):
        self.assertFalse(saiten.grade(T(), "それは嫌いなものだったよ。")["ok"])
    def test_問いに入っている語だけでは通さない(self):
        t = T(toi="ミホ、ベースの先輩と話せたのかな", kagi=["ベース", "先輩"], ref="ミホはベースの先輩に相談した。", kotae_event=["相談"])
        self.assertFalse(saiten.grade(t, "ベースの先輩と話せたでしょ。")["ok"])
        self.assertTrue(saiten.grade(t, "ベースの先輩に相談したんだね。")["ok"])
    def test_数が違えば不合格(self):
        t = T(kagi=["1000番"], ref="カナ先輩は紙ヤスリの1000番を使った。")
        self.assertFalse(saiten.grade(t, "紙ヤスリは2000番だったよ。1000番も使ったね。")["ok"])
        self.assertTrue(saiten.grade(t, "紙ヤスリの1000番だったよ。")["ok"])
    def test_知らない(self):
        t = T(shu="知らない", kagi=[], ref="")
        self.assertTrue(saiten.grade(t, "靴のサイズはまだ聞いてないね。教えてよ。")["ok"])
        self.assertFalse(saiten.grade(t, "24.5センチでしょ。")["ok"])
        self.assertFalse(saiten.grade(t, "B型だよね。")["ok"])
    def test_個性は口ぶりと混ざり物(self):
        self.assertTrue(saiten.grade(T(shu="個性", mura="ゼブラ"), "べ、別に落ち込む必要ないじゃん。")["ok"])
        self.assertFalse(saiten.grade(T(shu="個性", mura="ゼブラ"), "落ち込まなくていいんだよ。")["ok"])
        self.assertFalse(saiten.grade(T(shu="個性", mura="タイガー"), "頑張ったんだよ、その調子でexasperated になるね。")["ok"])
        self.assertFalse(saiten.grade(T(shu="個性", mura="タイガー"), "大丈夫だよ。でも、べ、別にいいじゃん。")["ok"])

class Omoide(unittest.TestCase):
    def test_関係する思い出を選ぶ(self):
        r = omoide.erabu("タイガー", "カナ先輩が使った紙ヤスリ何番だっけ？", "2026-11-22")
        self.assertTrue(any("1000番" in m["text"] for m in r), r)
    def test_今日より先の思い出は選ばない(self):
        for m in omoide.erabu("タイガー", "カナ先輩が使った紙ヤスリ何番だっけ？", "2026-01-01"):
            self.fail("未来の思い出が出た: %s" % m)
    def test_知らない事は何も足さない(self):
        self.assertEqual(omoide.erabu("アオちゃん", "私の靴のサイズ、何センチか知ってる？", "2026-12-15"), [])
    def test_数行まで(self):
        self.assertLessEqual(len(omoide.erabu("ゼブラ", "今日の部活、練習きつかったな", "2026-12-15")), 3)
    def test_入力の形(self):
        p = omoide.nyuryoku("タイガー", "こんにちは", "2026-12-15", つかう=False)
        self.assertEqual(p, "村人：タイガー\n場面：ユイとの会話\n今日：2026-12-15\n相手：こんにちは")
        q = omoide.nyuryoku("タイガー", "カナ先輩が使った紙ヤスリ何番だっけ？", "2026-11-22")
        self.assertIn("1000番", q); self.assertTrue(q.endswith("相手：カナ先輩が使った紙ヤスリ何番だっけ？"))
        self.assertTrue(q.startswith("村人：タイガー\n場面：ユイとの会話\n今日：2026-11-22\n"))
    def test_作り物だけ(self):
        t = open(os.path.join(H, "思い出.json"), encoding="utf-8").read()
        for w in basho.honmyou(): self.assertNotIn(w, t)
        self.assertFalse(basho.re_ari(t))

class 固定試験(unittest.TestCase):
    def test_数(self):
        X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))
        from collections import Counter
        c = Counter(x["shu"] for x in X)
        self.assertEqual((c["見せ場"], c["思い出す"], c["選ぶ"], c["知らない"], c["個性"]), (1, 60, 60, 15, 10))
        self.assertTrue(all("ref" in x for x in X if x["shu"] in ("思い出す", "選ぶ", "見せ場")))
if __name__ == "__main__": unittest.main()
