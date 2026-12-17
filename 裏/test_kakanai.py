# 頼み21：書き込まない係（KAKARI_KAKANAI=1）。帳面・思い出・出迎えの印に何も書かない事を確かめる（置き場は仮のフォルダ）。
import os, sys, json, shutil, tempfile, unittest, subprocess
H = os.path.dirname(os.path.abspath(__file__))
class T(unittest.TestCase):
    def test_kakanai(self):
        d = tempfile.mkdtemp(); shutil.copy(os.path.join(H, "思い出.json"), d); shutil.copy(os.path.join(H, "キーワード表.json"), d)
        code = ("import kioku; kioku.choumen_tasu('アオちゃん','こんにちは','やあ','2026-12-16');"
                "kioku._write(kioku._p('思い出.json'), {'x':1}); kioku.demukae_shirushi('アオちゃん','2026-12-16') if hasattr(kioku,'demukae_shirushi') else None")
        env = dict(os.environ, KAKARI_DATA=d, KAKARI_KAKANAI="1", KAKARI_SOTO="0")
        subprocess.run([sys.executable, "-c", code], cwd=H, env=env, check=True)
        self.assertFalse(os.path.exists(os.path.join(d, "会話帳面.jsonl")), "帳面に書いた")
        self.assertNotEqual(json.load(open(os.path.join(d, "思い出.json"))), {"x": 1}, "思い出を書き換えた")
        shutil.rmtree(d)
if __name__ == "__main__": unittest.main()
