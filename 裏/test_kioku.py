# 頼み8：帳面→整理→思い出に足す→出迎え の輪（大きいAI・重いAIは使わない。整理の相手は偽物の返事で差し替える）。複製の置き場でだけ動かす
import os, sys, json, shutil, tempfile, unittest
H = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.mkdtemp(prefix="kioku_test_")
for f in ("思い出.json", "キーワード表.json", "思い出_まとめ.json"): shutil.copy(os.path.join(H, f), TMP)
os.environ["KAKARI_DATA"] = TMP
sys.path.insert(0, H)
import omoide, omoide_kw, omoide_fmt, kioku
FAKE = {"jijitsu": [
    {"hi": "2026-12-16", "text": "ユイは2026年12月26日にミホと水族館に行く予定だ。", "kotae": "水族館", "keywords": ["水族館", "ミホ", "12月26日"], "iikae": ["海の生き物", "イルカ", "ペンギン"], "e": "水族館の水槽の前に友だち2人", "moto": 0, "dup": False},
    {"hi": "2026-12-16", "text": "こんにちは", "kotae": "", "keywords": ["あいさつ"], "iikae": [], "e": "", "moto": 1, "dup": False},
    {"hi": "2026-12-16", "text": "ユイの席は窓側の一番後ろの席になった。", "kotae": "窓側", "keywords": ["窓側の席"], "iikae": [], "e": "", "moto": 2, "dup": True},
]}
class Kioku(unittest.TestCase):
    def setUp(self):       # 毎回、複製の置き場を元の状態に戻す
        assert os.path.realpath(kioku.DATA) == os.path.realpath(TMP), "kioku が本物の置き場を向いている（先に kioku を読んだ試験がある）。本物を触らないよう止める"
        for f in os.listdir(TMP):
            p = os.path.join(TMP, f); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
        for f in ("思い出.json", "キーワード表.json", "思い出_まとめ.json"): shutil.copy(os.path.join(H, f), TMP)
        kioku.modosu()      # 本物の置き場に画面の役の試しで足された行があっても、毎回まっさらな状態から始める
        for f in os.listdir(TMP):
            if f.startswith("戻す前の控え_"): shutil.rmtree(os.path.join(TMP, f))
        omoide.reload(); omoide_kw.reload_memory(); omoide_fmt.reload()
    def test_帳面に足す(self):
        kioku.choumen_tasu("アオちゃん", "来週の土曜、ミホと水族館に行くんだ", "楽しみだね", "2026-12-16")
        L = kioku.choumen_yomu(); self.assertEqual(L[-1]["mura"], "アオちゃん"); self.assertFalse(L[-1]["seiri"])
        self.assertEqual(len(kioku.mada()), len(L))
    def test_整理で思い出とキーワード表に足し_控えを取る(self):
        n0 = len(omoide._D["タイガー"]["omoide"]); t0 = len(json.load(open(os.path.join(TMP, "キーワード表.json"), encoding="utf-8"))["件"])
        kioku.choumen_tasu("タイガー", "来週の土曜、ミホと水族館に行くんだ", "いいね", "2026-12-16"); kioku.choumen_tasu("タイガー", "こんにちは", "やあ", "2026-12-16"); kioku.choumen_tasu("ゼブラ", "席替えしたんだ", "へえ", "2026-12-16")
        r = kioku.seiri("2026-12-16", ask=lambda p: FAKE)
        self.assertEqual(len(r["tsuika"]), 1); a = r["tsuika"][0]; self.assertIn("水族館", a["text"]); self.assertTrue(a["fid"].startswith("f"))
        for m in ("タイガー", "ゼブラ", "アオちゃん"): self.assertEqual(omoide._D[m]["omoide"][-1]["fid"], a["fid"])   # 3人とも同じ思い出を持つ
        self.assertEqual(len(omoide._D["タイガー"]["omoide"]), n0 + 1)
        T = json.load(open(os.path.join(TMP, "キーワード表.json"), encoding="utf-8")); self.assertEqual(len(T["件"]), t0 + 1); self.assertIn("水族館", T["件"][-1]["keywords"]); self.assertEqual(T["件"][-1]["fids"], [a["fid"]])
        self.assertTrue(any(f.startswith("思い出_整理前の控え_") for f in os.listdir(TMP)) and any(f.startswith("キーワード表_整理前の控え_") for f in os.listdir(TMP)))
        self.assertEqual(kioku.mada(), []); self.assertEqual(r["skip"], {"事実でない": 1, "すでにある": 1})
        # 足した思い出が、次の一言から選ばれる（手がかり・キーワードの両方）
        self.assertEqual(omoide.erabu("アオちゃん", "水族館に行くの楽しみ", "2026-12-17", k=1)[0]["fid"], a["fid"])
        T2 = omoide_kw.load(); self.assertEqual(omoide_kw.erabu_kw(T2, "ペンギンが見たいな", "2026-12-17")[0]["fid"], a["fid"])
    def test_整理するものが無ければ何もしない(self):
        r = kioku.seiri("2026-12-16", ask=lambda p: self.fail("呼ばないはず")); self.assertEqual(r["tsuika"], [])
    def test_整理が失敗したら帳面は未整理のまま(self):
        kioku.choumen_tasu("タイガー", "ひみつの話", "うん", "2026-12-16")
        with self.assertRaises(Exception): kioku.seiri("2026-12-16", ask=lambda p: None)
        self.assertEqual(len(kioku.mada()), 1)
    def test_出迎え_新しい物が先_使ったら次は使わない(self):
        kioku.choumen_tasu("タイガー", "x", "y", "2026-12-16"); kioku.seiri("2026-12-16", ask=lambda p: dict(FAKE, jijitsu=FAKE["jijitsu"][:1]))
        a = kioku.demukae_erabu("ゼブラ", "2026-12-17"); self.assertEqual(a["moto"], "atarashii"); self.assertIn("水族館", a["mem"][0]["text"])
        b = kioku.demukae_erabu("ゼブラ", "2026-12-17"); self.assertNotEqual(b["moto"], "atarashii")          # ゼブラはもう出迎えで使った
        c = kioku.demukae_erabu("タイガー", "2026-12-17"); self.assertEqual(c["moto"], "atarashii")          # タイガーはまだ
    def test_出迎え_行事の日と日付の近い物(self):
        r = kioku.demukae_erabu("アオちゃん", "2026-12-25"); self.assertEqual(r["moto"], "gyoji"); self.assertTrue(any("クリスマス" in m["text"] for m in r["mem"]))
        r = kioku.demukae_erabu("アオちゃん", "2026-11-05"); self.assertEqual(r["moto"], "chikai"); self.assertTrue(all(m["date"] <= "2026-11-05" for m in r["mem"])); self.assertEqual(len(r["mem"]), 1)
    def test_出迎えの入力はユイが村に来た形(self):
        p = kioku.demukae_nyuryoku("タイガー", "2026-12-17", [dict(fid="f001", date="2026-12-16", text="ユイは水族館に行く。")])
        self.assertEqual(p, "村人：タイガー\n場面：ユイが村に来た\n今日：2026-12-17\n思い出（ユイが前に話した事）：\n- 2026-12-16 ユイは水族館に行く。\n相手：")
    def test_初めの状態に戻す(self):
        n0 = len(omoide._D["タイガー"]["omoide"]); t0 = len(json.load(open(os.path.join(TMP, "キーワード表.json"), encoding="utf-8"))["件"])
        kioku.choumen_tasu("タイガー", "来週の土曜、ミホと水族館に行くんだ", "いいね", "2026-12-16"); kioku.seiri("2026-12-16", ask=lambda p: dict(FAKE, jijitsu=FAKE["jijitsu"][:1]))
        kioku.demukae_erabu("ゼブラ", "2026-12-17"); self.assertEqual(len(omoide._D["タイガー"]["omoide"]), n0 + 1)
        r = kioku.modosu(); omoide.reload(); omoide_kw.reload_memory(); omoide_fmt.reload()
        self.assertEqual(r["思い出"], 1); self.assertEqual(r["キーワード表"], 1); self.assertEqual(r["帳面"], 1)
        for m in ("タイガー", "ゼブラ", "アオちゃん"): self.assertEqual(len(omoide._D[m]["omoide"]), n0); self.assertFalse(any("tsuika" in x for x in omoide._D[m]["omoide"]))
        self.assertEqual(len(json.load(open(os.path.join(TMP, "キーワード表.json"), encoding="utf-8"))["件"]), t0)
        for f in ("会話帳面.jsonl", "会話帳面_整理済み.txt", "出迎え_済み.json", "整理_AIの答え.jsonl"): self.assertFalse(os.path.exists(os.path.join(TMP, f)), f)
        d = os.path.join(TMP, os.path.basename(r["控え"])); self.assertTrue(os.path.isdir(d))
        self.assertEqual(len(json.load(open(os.path.join(d, "思い出.json"), encoding="utf-8"))["murabito"]["タイガー"]["omoide"]), n0 + 1)     # 戻す前の物が控えにある
        self.assertEqual(kioku.mada(), [])
    def test_戻す物が無ければ何もしない(self):
        r = kioku.modosu(); self.assertEqual((r["思い出"], r["キーワード表"], r["帳面"]), (0, 0, 0)); self.assertIsNone(r["控え"])
if __name__ == "__main__": unittest.main()
