import os, sys, unittest, datetime
sys.argv = ["kakari.py"]; os.environ["KAKARI_KAKANAI"] = "1"
import kakari
class T(unittest.TestCase):
    def test_nashi(self):
        os.environ.pop("KAKARI_DEMUKAE_ZURASU", None)
        self.assertEqual(kakari.demukae_kyou(None), datetime.date.today().isoformat())
    def test_zurasu(self):
        os.environ["KAKARI_DEMUKAE_ZURASU"] = "2"
        self.assertEqual(kakari.demukae_kyou(None), (datetime.date.today() + datetime.timedelta(days=2)).isoformat())
        self.assertEqual(kakari.demukae_kyou("2026-12-20"), "2026-12-20")      # 渡された kyou はそのまま
        os.environ.pop("KAKARI_DEMUKAE_ZURASU")
unittest.main()
