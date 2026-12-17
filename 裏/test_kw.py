# キーワード反応の部品の試験（先に書く）。実行: python3 -m unittest test_kw -v
import unittest, json, os
H = os.path.dirname(os.path.abspath(__file__))
import omoide_kw as K

MI = os.path.join(H, "キーワード表_見本.json")   # 見本3件で動きを確かめる（本番の表は別）

class Kw(unittest.TestCase):
    def setUp(self): self.T = K.load(MI)
    def test_語が入っていればその出来事の思い出を返す(self):
        r = K.erabu_kw(self.T, "今日さ、席替えしたんだ", "2026-12-01")
        self.assertEqual([m["fid"] for m in r], ["f001", "f002", "f003"])
    def test_言いかえの語でも反応する(self):
        r = K.erabu_kw(self.T, "猫が邪魔で宿題が進まない…", "2026-12-01")
        self.assertTrue(r and r[0]["fid"] == "f008", r)
    def test_語が無ければ何も足さない(self):
        self.assertEqual(K.erabu_kw(self.T, "私の靴のサイズ、何センチか知ってる？", "2026-12-15"), [])
    def test_3件まで(self):
        self.assertLessEqual(len(K.erabu_kw(self.T, "席替えとサンタと猫が邪魔", "2026-12-01", k=3)), 3)
    def test_今日より先の思い出は返さない(self):
        self.assertEqual(K.erabu_kw(self.T, "今日さ、席替えしたんだ", "2026-08-01"), [])
    def test_一致した語を返せる(self):
        r = K.erabu_kw(self.T, "今日さ、席替えしたんだ", "2026-12-01", detail=True)
        self.assertIn("席替え", r[0]["kw"])
    def test_1文字の語は使わない(self):
        T = K.load(MI); T["件"][0]["keywords"].append("席"); K.index(T)
        self.assertEqual(K.erabu_kw(T, "席", "2026-12-01"), [])
    def test_入力にキーワード行(self):
        p = K.nyuryoku_kw(self.T, "タイガー", "今日さ、席替えしたんだ", "2026-12-01")
        self.assertIn("キーワード：席替え", p); self.assertTrue(p.endswith("相手：今日さ、席替えしたんだ"))
        self.assertEqual(K.nyuryoku_kw(self.T, "タイガー", "こんにちは", "2026-12-01"), "村人：タイガー\n場面：ユイとの会話\n今日：2026-12-01\n相手：こんにちは")

class Dash(unittest.TestCase):
    """②'＝今の部品（意味で選ぶ）の結果が先・足りない分をキーワードで補う（12/16 統括の決め）"""
    def setUp(self): self.T = K.load(MI)
    def _imi(self, fids): return [dict(fid=f, date="2026-10-01", text="imi" + f) for f in fids]
    def test_今の部品が先(self):
        r = K.erabu_2dash(self.T, self._imi(["f425"]), "席替えしたんだ", "2026-12-01", k=3)
        self.assertEqual(r[0]["fid"], "f425"); self.assertEqual([m["fid"] for m in r[1:]], ["f001", "f002"])
    def test_足りなければキーワードで補い重ねない(self):
        r = K.erabu_2dash(self.T, self._imi(["f001", "f002", "f003"]), "席替えしたんだ", "2026-12-01", k=3)
        self.assertEqual([m["fid"] for m in r], ["f001", "f002", "f003"])
    def test_件数まで(self):
        self.assertEqual(len(K.erabu_2dash(self.T, self._imi(["f425", "f426", "f427", "f428", "f429"]), "席替え", "2026-12-01", k=5)), 5)
    def test_両方空なら空(self):
        self.assertEqual(K.erabu_2dash(self.T, [], "こんにちは", "2026-12-01", k=3), [])

def _tbl(events):
    T = {"件": events}; K.index(T); return T
def _ev(i, hi, kws, ik, fids): return {"id": i, "hi": hi, "keywords": kws, "iikae": ik, "fids": fids, "e": ""}

class 決まり(unittest.TestCase):
    """12/16 頼み5：見せ場の一言で出会いの思い出が入らなかった原因（語の途中一致・行事と日付・強い当たりが後回し）を、決まりとして直す"""
    def test_長い語の途中では当てない(self):
        T = _tbl([_ev("k1", "2026-10-01", ["リス"], [], ["f354"])])
        self.assertEqual(K.erabu_kw(T, "今年のクリスマスは楽しみだね", "2026-12-21"), [])      # クリスマス の中の リス
        self.assertEqual([m["fid"] for m in K.erabu_kw(T, "リスが好きなんだ", "2026-12-21")], ["f354"])
        self.assertEqual([m["fid"] for m in K.erabu_kw(T, "あのリスかわいい", "2026-12-21")], ["f354"])
    def test_行事の語と日付がつながる(self):
        T = _tbl([_ev("c1", "2026-12-01", ["12月25日", "猫"], [], ["f419"])])
        self.assertEqual([m["fid"] for m in K.erabu_kw(T, "もうすぐクリスマスだね", "2026-12-21")], ["f419"])
        T2 = _tbl([_ev("c2", "2026-12-01", ["クリスマス", "猫"], [], ["f421"])])
        self.assertEqual([m["fid"] for m in K.erabu_kw(T2, "12月25日が楽しみ", "2026-12-21")], ["f421"])
    def test_2語以上当たった出来事は意味の部品が満杯でも枠をもらう(self):
        T = _tbl([_ev("c1", "2026-12-01", ["アオちゃん", "クリスマス"], [], ["f419", "f420"])])
        imi = [dict(fid=f, date="2026-10-01", text="imi" + f) for f in ("f001", "f002", "f003")]
        r = K.erabu_2dash(T, imi, "今年のクリスマスはアオちゃんと一緒だね", "2026-12-21", k=3)
        self.assertIn("f419", [m["fid"] for m in r]); self.assertEqual(len(r), 3); self.assertEqual(r[0]["fid"], "f001")
    def test_1語だけの当たりは意味の部品を押しのけない(self):
        T = _tbl([_ev("c1", "2026-12-01", ["アオちゃん", "クリスマス"], [], ["f419", "f420"])])
        imi = [dict(fid=f, date="2026-10-01", text="imi" + f) for f in ("f001", "f002", "f003")]
        r = K.erabu_2dash(T, imi, "アオちゃんが寝てる", "2026-12-21", k=3)
        self.assertEqual([m["fid"] for m in r], ["f001", "f002", "f003"])

class 本番の表(unittest.TestCase):
    P = os.path.join(H, "キーワード表.json")
    def test_形と試験の一言が入っていない(self):
        T = K.load(self.P); X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))
        self.assertGreaterEqual(len(T["件"]), 150)
        terms = {w for e in T["件"] for w in e["keywords"] + e["iikae"]}
        tois = {x["toi"] for x in X}
        self.assertEqual([w for w in terms if w in tois or any(w == t.strip("。！？…") for t in tois)], [])
        for e in T["件"]: self.assertTrue(e["fids"] and e["keywords"] and "e" in e and "iikae" in e)
if __name__ == "__main__": unittest.main()

class 新しい書き方(unittest.TestCase):
    def test_強い当たりは3行に絞られても残る(self):
        T = _tbl([_ev("c1", "2026-12-01", ["アオちゃん", "クリスマス"], [], ["f419", "f420"])])
        imi = [dict(fid=f, date="2026-10-01", text="imi" + f, pmi=9) for f in ("f001", "f004", "f006", "f007", "f009", "f010")]
        r = K.erabu_shin(T, imi, "今年のクリスマスはアオちゃんと一緒だね", "2026-12-21", "アオちゃん", k=3)
        self.assertEqual(len(r), 3); self.assertTrue(any("初めて会った" in m["text"] for m in r))
