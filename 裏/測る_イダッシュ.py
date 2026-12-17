# 頼み24：イ' を大きいAIに実際に書かせて測る（14本・条件ちがい）。写しの置き場のみ・本番の思い出は触らない。
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import musubi, 作る_世間話 as S
G = json.load(open(os.path.join(H, "思い出_まとめ.json"), encoding="utf-8"))["件"]
CASE = [("行事", "ユイは2026年12月25日のクリスマスにアオちゃんと一緒にいる予定だ。", {"c001"}),
        ("行事", "ユイは誕生日に家族でケーキを食べる予定を立てた。", {"k019"}),
        ("好み", "ユイの好きな色は、今はミントグリーンだ。", {"k008", "k028"}),
        ("好み", "ユイの好きなラーメン屋は、今は蒼穹家だ。", {"k003", "k026"}),
        ("好み", "ユイの好きな飲み物は、今は抹茶ラテだ。", {"k006", "k014", "k027"}),
        ("好み", "ユイの好きな季節は、今は冬になった。", {"k022"}),
        ("好み", "ユイの一番好きな動物は、今はペンギンだ。", {"k009"}),
        ("無し", "ユイは駅で傘を忘れて取りに戻った。", set()),
        ("無し", "ユイは今朝、新しい歯ブラシを使い始めた。", set()),
        ("無し", "ユイは窓から飛行機雲を見た。", set()),
        ("無し", "ユイはお正月に初詣に行く予定だ。", set()),
        ("些細", "ユイはこたつでアオちゃんとみかんを食べた。", {"e028", "k029", "e074", "e077"}),
        ("些細", "ユイはラ・ポムでまたクレープを食べた。", {"e049", "k020", "k018"}),
        ("些細", "ユイはクラリネットのキーホルダーを付け直した。", {"k004"})]
t0 = time.time(); R = musubi.soeru([c[1] for c in CASE], G, S.gem); sec = time.time() - t0
cnt = dict(正しい=0, 間違い=0, 無いのに添えた=0, 添えなかった=0, 数字ずれ=0)
for (kind, n, ok), r in zip(CASE, R):
    r["kind"] = kind; r["seikai"] = sorted(ok)
    if r["suji_dame"]: cnt["数字ずれ"] += 1
    if r["soe"] is None: cnt["添えなかった" if ok else "正しい"] += 1
    elif not ok: cnt["無いのに添えた"] += 1
    elif r["soe"] in ok: cnt["正しい"] += 1
    else: cnt["間違い"] += 1
    print(kind, r["soe"], "|", r["bun"])
print("まとめイダッシュ", json.dumps(cnt, ensure_ascii=False), "Gemini 1回 %.1f秒" % sec)
json.dump(R, open(os.path.join(H, "測定_イダッシュ_14本.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
