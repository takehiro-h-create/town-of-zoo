import unittest, datetime
import omoide_fmt as F
K = "2026-12-21"
class Namae(unittest.TestCase):
    def test_名前にそろえる(self):
        self.assertEqual(F.namae("アオはリビングに連れてこられた。"), "アオちゃんはリビングに連れてこられた。")
        self.assertEqual(F.namae("ユイはアオちゃんにミルクをあげた。"), "ユイはアオちゃんにミルクをあげた。")
    def test_名前の一部はそのまま(self):
        self.assertEqual(F.namae("ユイはアオイさんに会った。"), "ユイはアオイさんに会った。")
class Hizuke(unittest.TestCase):
    def test_行事つき(self):
        self.assertEqual(F.iikae("ユイがアオちゃんと初めて会ったのは、2024年12月25日のクリスマスの朝だ。", K), "ユイがアオちゃんと初めて会ったのは、2年前のクリスマス（12月25日）の朝だ。")
    def test_行事なしの去年(self):
        self.assertEqual(F.iikae("2025年8月10日に海へ行った。", K), "去年の8月10日に海へ行った。")
    def test_近い日(self):
        self.assertEqual(F.iikae("2026年12月21日に話した。", K), "今日に話した。")
        self.assertEqual(F.iikae("2026年12月20日に話した。", K), "昨日に話した。")
        self.assertEqual(F.iikae("2026年12月17日に話した。", K), "4日前（12月17日）に話した。")
        self.assertEqual(F.iikae("2026年12月12日に話した。", K), "先週（12月12日）に話した。")
        self.assertEqual(F.iikae("2026年11月5日に話した。", K), "先月（11月5日）に話した。")
        self.assertEqual(F.iikae("2026年9月1日に話した。", K), "3か月前（9月1日）に話した。")
    def test_先の日(self):
        self.assertEqual(F.iikae("2026年12月22日に行く。", K), "明日に行く。")
        self.assertEqual(F.iikae("2026年12月26日に行く。", K), "5日後（12月26日）に行く。")
        self.assertEqual(F.iikae("2026年12月28日に行く。", K), "来週（12月28日）に行く。")
        self.assertEqual(F.iikae("2027年1月20日に行く。", K), "来月（1月20日）に行く。")
    def test_年だけ(self):
        self.assertEqual(F.iikae("2024年に会った。", K), "2年前に会った。"); self.assertEqual(F.iikae("2025年に会った。", K), "去年に会った。")
    def test_年の無い日付は触らない_行事の名前だけ添える(self):
        self.assertEqual(F.iikae("12月23日にコンサートがある。", K), "12月23日にコンサートがある。")
        self.assertEqual(F.iikae("12月25日は楽しみだ。", K), "クリスマス（12月25日）は楽しみだ。")
    def test_日付が無ければそのまま(self):
        self.assertEqual(F.iikae("ユイは席替えをした。", K), "ユイは席替えをした。")
class Zettai(unittest.TestCase):       # 話した日(2026-12-16 水)から、相対の言い方を年月日に（AIに計算させない）
    def test_曜日(self):
        h = "2026-12-16"
        self.assertEqual(F.zettai("ユイは来週の土曜、ミホと水族館に行く。", h), "ユイは2026年12月26日、ミホと水族館に行く。")
        self.assertEqual(F.zettai("今度の日曜にクッキーを焼く。", h), "2026年12月20日にクッキーを焼く。")
        self.assertEqual(F.zettai("今週の金曜日に発表がある。", h), "2026年12月18日に発表がある。")
        self.assertEqual(F.zettai("再来週の月曜に試験だ。", h), "2026年12月28日に試験だ。")
    def test_日(self):
        h = "2026-12-16"
        self.assertEqual(F.zettai("明日と明後日と昨日と一昨日と今日", h), "2026年12月17日と2026年12月18日と2026年12月15日と2026年12月14日と2026年12月16日")
    def test_書いてなければそのまま(self):
        self.assertEqual(F.zettai("ユイは席替えをした。", "2026-12-16"), "ユイは席替えをした。")
class Kakko(unittest.TestCase):       # 返事に思い出の行の添え書きのかっこが声に出る（クリスマス（12月25日）に…）→ かっこの中を落とす後始末
    def test_かっこの中を落とす(self):
        self.assertEqual(F.kakko_otosu("クリスマス（12月25日）に会ったでしょ。"), "クリスマスに会ったでしょ。")
        self.assertEqual(F.kakko_otosu("先週(12月12日)のことだね。"), "先週のことだね。")
        self.assertEqual(F.kakko_otosu("3日後（12月20日）に焼く（楽しみ）約束だね。"), "3日後に焼く約束だね。")
    def test_かっこが無ければそのまま(self):
        self.assertEqual(F.kakko_otosu("忘れたの？"), "忘れたの？")
class Matome(unittest.TestCase):
    def test_同じまとめの行は1行に(self):
        mem = [dict(fid="f419", date="2026-12-01", text="a"), dict(fid="f001", date="2026-09-01", text="b"), dict(fid="f420", date="2026-12-01", text="c")]
        r = F.line_list(mem, "アオちゃん", K)
        self.assertEqual(len(r), 2); self.assertEqual(r[0]["fid"], "f419")
        self.assertIn("アオちゃん", r[0]["text"]); self.assertNotIn("あなた", r[0]["text"]); self.assertIn("2年前のクリスマス（12月25日）", r[0]["text"]); self.assertNotIn("猫", r[0]["text"])
    def test_まとめに無い番号はそのまま(self):
        r = F.line_list([dict(fid="f9999", date="2026-12-01", text="x")], "タイガー", K); self.assertEqual(r[0]["text"], "x")
if __name__ == "__main__": unittest.main()
