import unittest, os, sys, json, tempfile, threading, time
class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); os.environ["KAKARI_DATA"] = self.d
        import importlib, fukei_ate; self.f = importlib.reload(fukei_ate)
    def test_kotoba_icchi_hikae(self):     # AIが無い時は言葉の一致で答える
        r = self.f.ateru("メリークリスマス！", gen=None)
        self.assertEqual((r["id"], r["dore"]), ("xmas", "言葉の一致"))
    def test_ai_no_kotae(self):
        r = self.f.ateru("ポチ袋もらった", gen=lambda p: "正月")
        self.assertEqual((r["id"], r["dore"]), ("shougatsu", "AI"))
    def test_kaenai(self):
        r = self.f.ateru("雪見だいふく食べた", gen=lambda p: "替えない")
        self.assertEqual((r["id"], r["kotae"]), (None, "替えない"))
    def test_hen_na_kotae_wa_hikae(self):   # 答えの形でなければ言葉の一致へ
        r = self.f.ateru("クリスマスだね", gen=lambda p: "「クリスマスだね」")
        self.assertEqual((r["id"], r["dore"]), ("xmas", "言葉の一致"))
    def test_ochitara_hikae(self):
        def g(p): raise RuntimeError("x")
        self.assertEqual(self.f.ateru("お花見いこう", gen=g)["dore"], "言葉の一致")
    def test_isogashii_to_hikae(self):     # 係が話していて1秒待っても空かなければ言葉の一致
        lk = threading.Lock(); lk.acquire()
        r = self.f.ateru("花見いこう", gen=lambda p: "花見", lock=lk, matsu=0.2)
        self.assertEqual(r["dore"], "言葉の一致")
    def test_kiroku(self):
        self.f.ateru("ポチ袋", gen=lambda p: "正月")
        L = [json.loads(l) for l in open(os.path.join(self.d, "風景当ての記録.jsonl"), encoding="utf-8")]
        self.assertEqual((L[-1]["dore"], L[-1]["id"]), ("AI", "shougatsu"))
if __name__ == "__main__": unittest.main()
