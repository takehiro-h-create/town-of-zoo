# 頼み24：整理で足す行に、関係する古い行の1文が添えられる・古い行は変わらない・結ぶ係が答えなければ今のまま。
import os, sys, json, shutil, tempfile, unittest, subprocess
H = os.path.dirname(os.path.abspath(__file__))
CODE = r'''
import sys, json; sys.path.insert(0, %r); import kioku
kioku.choumen_tasu("アオちゃん", "今年のクリスマスはアオちゃんと一緒だね", "いいね", "2026-12-21")
ask = lambda p: {"jijitsu": [{"text": "ユイは2026年12月25日のクリスマスにアオちゃんと一緒にいる予定だ。", "hi": "2026-12-21", "keywords": ["クリスマス"], "kotae": "クリスマス", "moto": 0}]}
mu = (lambda p: {"kekka": [{"i": 0, "soe": 0, "bun": "ユイは2026年12月25日のクリスマスにアオちゃんと一緒にいる予定だ。ユイがアオちゃんと初めて会ったのは、2024年12月25日のクリスマスの朝だ。"}]}) if sys.argv[1] == "1" else (lambda p: None)
r = kioku.seiri("2026-12-21", ask=ask, musubu=mu)
print(json.dumps([a["text"] for a in r["tsuika"]], ensure_ascii=False))
'''
class T(unittest.TestCase):
    def run1(self, f):
        d = tempfile.mkdtemp(); [shutil.copy(os.path.join(H, x), d) for x in os.listdir(H) if x.startswith(("思い出.json", "思い出_まとめ.json", "キーワード表.json", "思い出_埋め込み"))]
        old = json.load(open(os.path.join(d, "思い出.json")))["murabito"]["タイガー"]["omoide"]
        env = dict(os.environ, KAKARI_DATA=d, KAKARI_SOTO="0")
        o = subprocess.run([sys.executable, "-c", CODE % H, f], env=env, capture_output=True, text=True)
        new = json.load(open(os.path.join(d, "思い出.json")))["murabito"]["タイガー"]["omoide"]; shutil.rmtree(d)
        self.assertEqual(new[:len(old)], old)          # 古い行は変わらない
        return json.loads(o.stdout.strip().splitlines()[-1]) if o.returncode == 0 else self.fail(o.stderr[-400:])
    def test_soeru(self): self.assertIn("初めて会った", self.run1("1")[0])
    def test_kotaenai(self): self.assertEqual(self.run1("0"), ["ユイは2026年12月25日のクリスマスにアオちゃんと一緒にいる予定だ。"])
if __name__ == "__main__": unittest.main()
