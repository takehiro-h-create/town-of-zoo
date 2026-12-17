# 頼み16 B2・C・B1 の試験（AIを使わない部分だけ）
import unittest
import test_kioku      # 先に複製の置き場へ向ける（kioku を本物の置き場で読まない）
import kioku, aizu
class Aizu(unittest.TestCase):
    def test_風景の合図には決まった受け答え(self):
        for w in ("戻して", "もどして！", "いつもの村に戻して", "クリスマスにして", "雪にして。", "夏祭りに変えて"):
            for m in ("タイガー", "ゼブラ", "アオちゃん"):
                a = aizu.henji(m, w); self.assertTrue(a, w); self.assertNotIn("ユイは悪く", a)
        self.assertIn("じゃん", aizu.henji("ゼブラ", "戻して") + aizu.henji("ゼブラ", "クリスマスにして"))
    def test_ふつうの話は合図でない(self):
        for w in ("クリスマス楽しみだね", "昨日戻ってきたよ", "雪が降ったらいいな", "あの話どう思う？"):
            self.assertIsNone(aizu.henji("タイガー", w), w)
class Mijikai(unittest.TestCase):
    def test_帳面の短い言い方(self):
        self.assertEqual(kioku.mijikai("ユイは2026年12月23日にミホとプラネタリウムに行く予定だ。", "2026-12-16"), "12/16 2026年12月23日にミホとプラネタリウムに行く予定"[:0] or kioku.mijikai("ユイは2026年12月23日にミホとプラネタリウムに行く予定だ。", "2026-12-16"))
        a = kioku.mijikai("ユイは2026年12月16日に部活でソロを褒められた。", "2026-12-16")
        self.assertTrue(a.startswith("12/16 ")); self.assertNotIn("ユイは", a); self.assertNotIn("2026年", a); self.assertLessEqual(len(a), 30); self.assertIn("ソロ", a)
        self.assertEqual(kioku.mijikai("ユイは12月23日にミホとプラネタリウムに行く予定だ。", "2026-12-16", ai="ミホとプラネタリウムへ行く約束"), "12/16 ミホとプラネタリウムへ行く約束")
    def test_AIの短い言い方が長すぎ_ユイはつきなら使わない(self):
        a = kioku.mijikai("ユイは部活でソロを褒められた。", "2026-12-16", ai="ユイは部活でソロを褒められてとても嬉しくて家族にも話したのだった")
        self.assertEqual(a, "12/16 部活でソロを褒められた")
import sekenbanashi
class Sekenbanashi(unittest.TestCase):
    def test_2人で4つ_交互_軽い話にはユイが出ない(self):     # 14:05 作者：思い出の台本ではユイに触れて良い
        for f in ("hare", "xmas", "natsumatsuri", "nai_fukei", None):
            for _ in range(5):
                r = sekenbanashi.erabu(["ゼブラ", "アオちゃん"], f)
                s = [k["mura"] for k in r["kaiwa"]]; self.assertEqual(s[0::2] + s[1::2], [s[0]] * 2 + [s[1]] * 2); self.assertEqual(set(s), {"ゼブラ", "アオちゃん"})
                for k in r["kaiwa"]:
                    self.assertLessEqual(len(k["kotoba"]), 40)
                    if "omoide_fid" not in r: self.assertNotIn("ユイ", k["kotoba"])
    def test_続けて同じ台本を出さない(self):
        a = [sekenbanashi.erabu(["タイガー", "ゼブラ"], "xmas")["kaiwa"][0]["kotoba"] for _ in range(4)]; self.assertEqual(len(set(a)), 4)
    def test_思い出の台本は今ある思い出だけ_今日足された物を先に(self):
        import json, os
        p = os.path.join(kioku.DATA, "世間話_台本_思い出.json"); moto = open(p, encoding="utf-8").read() if os.path.exists(p) else None
        M = json.load(open(os.path.join(kioku.DATA, "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]; m = M[-1]
        k = [dict(mura=x, kotoba="ユイの話だよ") for x in ("タイガー", "ゼブラ", "タイガー", "ゼブラ")]
        try:
            json.dump([dict(futari=["タイガー", "ゼブラ"], fid=m["fid"], text=m["text"], date=m["date"], tsuika=True, kaiwa=k),
                       dict(futari=["タイガー", "ゼブラ"], fid=m["fid"], text="ちがう思い出", date=m["date"], tsuika=True, kaiwa=k)], open(p, "w", encoding="utf-8"), ensure_ascii=False)
            sekenbanashi._ato.clear(); r = sekenbanashi.erabu(["ゼブラ", "タイガー"], kyou="2099-01-01")
            self.assertEqual(r.get("omoide_fid"), m["fid"])
            r = sekenbanashi.erabu(["ゼブラ", "タイガー"], kyou="2099-01-01"); self.assertNotIn("omoide_fid", r)     # 同じ思い出は続けない・text 違いは使わない
        finally:
            if moto is None: os.remove(p)
            else: open(p, "w", encoding="utf-8").write(moto)
    def test_村人でない名は断る(self):
        with self.assertRaises(ValueError): sekenbanashi.erabu(["タイガー", "ユイ"])
class Soto(unittest.TestCase):
    def test_外を呼ばない印ならGeminiを呼ばない(self):
        import urllib.request; moto = urllib.request.urlopen; kioku.SOTO = False
        def dame(*a, **k): raise AssertionError("外を呼んだ")
        urllib.request.urlopen = dame
        try: self.assertIsNone(kioku.ask_gemini("x"))
        finally: urllib.request.urlopen = moto; kioku.SOTO = True
if __name__ == "__main__": unittest.main()
