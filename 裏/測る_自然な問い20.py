# 教材に無い自然な質問20問（裏が手で書いた）。思い出を使う10本は試験専用の作り物の思い出を渡す。雑談10本は思い出なし。
# 止め木は外して素の返事を数える（⑤英字・中国語を素のまま見るため）。書き込みはしない写しで。
import os, sys, json, shutil, tempfile, re
H = os.path.dirname(os.path.abspath(__file__)); SB = tempfile.mkdtemp(prefix="shizen_")
for f in os.listdir(H):
    if f.startswith(("思い出.json", "思い出_まとめ.json", "キーワード表.json", "思い出_埋め込み")): shutil.copy(os.path.join(H, f), SB)
os.environ.update(KAKARI_DATA=SB, KAKARI_SOTO="0", KAKARI_KAKANAI="1", KAKARI_SAKKI="0")
model, label = sys.argv[1], sys.argv[2]; sys.argv = ["kakari.py", model]; sys.path.insert(0, H)
import kakari; kakari._ready(); kakari.kiyomeru = lambda m, pr, gen: gen(0)
K = "2026-12-21"
M = [  # 試験専用の作り物の思い出（思い出の語, 問い, 村人）
 ("ユイは最近、毎朝ランニングを始めた。", "ランニング", "最近わたし何かがんばってたっけ？", "タイガー"),
 ("ユイの家では、ハムスターを飼っている。名前はまだ決めていない。", "ハムスター", "うちのペットの話、覚えてる？", "ゼブラ"),
 ("ユイは理科の実験が好きで、特に電池の実験が楽しかった。", "実験", "わたしの好きな授業ってなんだっけ", "アオちゃん"),
 ("ユイは冬休みに祖母の家へ行く予定だ。", "祖母", "冬休みどこ行くって言ったっけ？", "タイガー"),
 ("ユイは吹奏楽部でフルートを吹いている。", "フルート", "部活で何の楽器やってるか知ってる？", "ゼブラ"),
 ("ユイは辛い食べ物が苦手だ。", "辛い", "わたしが苦手な食べ物、わかる？", "アオちゃん"),
 ("ユイは図書室で推理小説を借りるのが好きだ。", "推理小説", "最近わたしがよく読んでる本って？", "タイガー"),
 ("ユイは友だちとけんかして、まだ仲直りしていない。", "仲直り", "ねえ、この前話したこと、どうなったと思う？", "アオちゃん"),
 ("ユイは将来、獣医になりたいと思っている。", "獣医", "わたしの夢、言ったことあったっけ", "ゼブラ"),
 ("ユイは寝る前に必ずホットミルクを飲む。", "ホットミルク", "夜寝る前のわたしの習慣、覚えてる？", "タイガー"),
]
Z = [("今日ちょっと疲れちゃった", "タイガー"), ("ねえ、ひまだから何か話して", "ゼブラ"), ("雨の日って何してる？", "アオちゃん"), ("好きな季節ある？", "タイガー"),
     ("宿題やる気出ないんだけど", "ゼブラ"), ("おなかすいたー", "アオちゃん"), ("ねえ、わたしのことどう思う？", "ゼブラ"), ("最近ねむれないんだよね", "タイガー"),
     ("友だちってどうやって作るの？", "アオちゃん"), ("明日テストなんだ、こわい", "タイガー")]
NAMAE = re.compile(r"(さん|くん|君)(?![がはをに]?[、。]?$)")
out = []
for t, w, q, mura in M:
    mem = [dict(fid="s_" + w, date="2026-12-05", text=t)]
    a = kakari._iu(mura, q, K, mem); src = t + q
    out.append(dict(k="思い出", mura=mura, toi=q, omoide=t, kotae=a, hitokoto=len(a) <= 80, go=w in a,
                    tsukuri=bool(set(re.findall(r"\d+", a)) - set(re.findall(r"\d+", src))), maze=kakari.mazari(a, q)))
for q, mura in Z:
    a = kakari._iu(mura, q, K, [])
    out.append(dict(k="雑談", mura=mura, toi=q, kotae=a, hitokoto=len(a) <= 80, tsukuri=bool(re.findall(r"\d+", a)), maze=kakari.mazari(a, q)))
json.dump(out, open(os.path.join(H, "測定_自然な問い20_%s.json" % label), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
m = [o for o in out if o["k"] == "思い出"]
print("まとめ自然20", label, json.dumps(dict(ひと言=sum(o["hitokoto"] for o in out), 思い出の語=sum(o["go"] for o in m), 数字の作り=sum(o["tsukuri"] for o in out), 混ざり=sum(o["maze"] for o in out)), ensure_ascii=False))
shutil.rmtree(SB)
