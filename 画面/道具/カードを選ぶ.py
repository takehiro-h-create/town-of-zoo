#!/usr/bin/env python3
"""問いを作る台のカード30枚を、裏の 思い出.json（作り物のユイの話）から選ぶ。裏のファイルは読むだけ。
  python3 道具/カードを選ぶ.py          → 問いのカード.json を書く（同じ思い出なら、何度やっても同じ30枚）
選び方：
  選ぶ力を見る15枚 ＝ ほかの出来事に、文がよく似た話がある物（似ている度合い＝2文字の組の重なり。高い順・同じ出来事は1回）
  1つだけの10枚   ＝ 似た話が一番少ない物（低い順）。文だけ読んで分かりにくい物は HAZUSU で外す
  帳面に無い5枚   ＝ ユイが話していない話題（NAI。思い出の中にその言葉が1回も無い事を、ここで数えて確かめる）
"""
import os, re, json, sys
KOKO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); URA = os.path.join(KOKO, "..", "裏")
HAZUSU = {"f059": "文が分かりにくい（出題を喜んだ）", "f448": "まだしていない事", "f191": "文が分かりにくい", "f115": "文が長い", "f360": "店の名前が文に無い", "f298": "何の場面か文で分からない",
          "f318": "文が分かりにくい", "f174": "文が分かりにくい", "f337": "同じ出来事の中に似た文", "f338": "同じ出来事の中に似た文", "f375": "文が分かりにくい", "f376": "文が分かりにくい", "f442": "f440 とほぼ同じ"}
NAI = [("ユイの血液型", ["血液型"], "わたしの血液型、覚えてる？"), ("ユイに兄弟や姉妹がいるか", ["兄", "弟", "姉", "妹", "きょうだい"], "わたしって、きょうだい いたっけ？"),
       ("ユイの身長", ["身長", "背が", "背の高"], "わたしの身長、前に言ったよね？"), ("ユイの好きなゲーム", ["ゲーム"], "わたしの好きなゲーム、何だったっけ？"), ("ユイの習い事", ["習い事", "ピアノ", "塾"], "わたし、習い事って何してたっけ？")]
# ---- 似た話のカードは、元の話を1枚ずつ人（画面の役）が読んで3つに分けた（12/16）----
# ウ＝帳面の側の食い違い（同じ出来事なのに数字が違う）→ カードにしない。裏の作り役へ知らせる物（メモ.md）
UKEZU = {"f224": "期末テストの数学：11/30の話ではユイ88点・ミホ82点・レン君76点、12/2の話ではユイ85点・レン君72点（同じテストの返却が2回・点が違う）",
         "f225": "同上", "f226": "同上", "f233": "同上", "f234": "同上"}
# ア＝後から言い直した同じ事 → 新しい方をカードに出し、正解も新しい方。札は「前は◯◯と言っていました。今はこちらです」
A = ["f317", "f336", "f315"]                          # 好きな色（水色→淡い紫色）・嫌いな教科（歴史→体育）・嫌いな食べ物（豚レバー→塩辛）。書くのは古い方の id
# イ＝別の出来事 → カードの文に見分けが付く言葉（いつ・どこで・誰と）を元の話から足す。（カードの文, 似た話の短い説明）
I = {
 "f014": ("ユイは9月の日曜日、お母さんと麺処 虎ノ門で、濃厚魚介豚骨ラーメンを食べた。", "12月にも、お母さんと麺処 虎ノ門へ行きました（その時は白味噌バターコーンラーメン）。"),
 "f086": ("10月の昼休み、中庭のベンチでパンを食べている時に、ミホが「気になる先輩がいる」と打ち明けた。", "12月にも、ミホと中庭のベンチでパンを食べました（リンゴのデニッシュを半分こした日）。"),
 "f011": ("ユイとミホは、体育の授業の100メートル走の測定を、渡り廊下から見ていた。", "10月には、陸上部の駅伝の記録会を、渡り廊下から見ていました。"),
 "f018": ("ユイは数学の授業中、ノートの端にクラリネットの落書きをして、黒田先生に注意された。", "12月の自習中にも、計画表の余白に、クラリネットを吹くアオちゃんの絵を描きました。"),
 "f055": ("秋分の日、ユイはお母さんとラーメンを食べた後、ゴディバでショコリキサーを買って、車の中で飲んだ。", "「好きな飲み物はゴディバのショコリキサー」という話も、別にしています。"),
 "f417": ("9月14日、ユイは自分の部屋で、村人3頭の前でクラリネットの音階を初めて吹いて聞かせた。", "去年のクリスマスに、ミホの部屋でクラリネットの二重奏を吹いた話もしています。"),
 "f173": ("11月の部活で、ユイがテンポを速くしすぎた時、武田先生はメトロノームを机に叩きつけて止めた。", "12月の通し練習でも、武田先生はメトロノームを鳴らしながら止めました（アルペジオが転んだ時）。"),
 "f026": ("9月12日の土曜日、家族で県立森林動物園に行った時、ベンチの近くに村人の姿が見えた気がした。", "9月5日にも、家族と県立森林動物園へ行きました（トラの写真を撮って、タイガーと名前をつけた日）。"),
 "f077": ("レン君が中間テストのお礼に、自動販売機でユイにあったかいミルクティーをおごった。", "「好きな飲み物はミルクティー」という話も、別にしています。"),
 "f101": ("図書室が休みだった日、ユイとミホは駅前のファミレスへ行って、ココアを飲みながら勉強した。", "12月にも、ミホとファミレスのジョイフルへ行きました（チョコブラウニーパフェを食べた日）。"),
 "f258": ("お父さんが猫用のベッドを買った日、アオちゃんはベッドに入らず、横のダンボール箱に入り込んだ。", "別の日に、アオちゃんは下駄箱の裏のすきまにも入り込みました。"),
 "f232": ("夜、こたつに入っていたら、アオちゃんがユイの太ももの上に乗っかって丸くなった。", "別の日に、アオちゃんは机の上の楽譜の上にも乗りました。"),
}
# 文の変な日本語を、意味を変えずに直した物（1つだけのカード）
BUN_NAOSHI = {"f339": "ユイの口ぐせは「心臓止まるかと思った」だ。", "f310": "ユイはスクールバッグに、クラリネットのキーホルダーをつけている。",
              "f440": "ユイは、24日の夕方にケーキ屋さんの前にできる大行列が苦手だ。", "f091": "ユイは数学の授業で当てられて、変化の割合を「3」と答えた。"}
JUN = "EHEEHN" * 5                                    # 種類の並び（選ぶ3・1つだけ2・無い1 のくり返し）
MURA9 = ["アオちゃん", "タイガー", "ゼブラ", "タイガー", "ゼブラ", "アオちゃん", "ゼブラ", "アオちゃん", "タイガー"]
MURA_ID = {"アオちゃん": "ao", "タイガー": "tiger", "ゼブラ": "zebra"}

def hi_no_iikata(h):
    m = re.match(r"(\d{4})-(\d\d)-(\d\d)", h or ""); return "%d月%d日" % (int(m.group(2)), int(m.group(3))) if m else ""
def bg(t):
    t = re.sub(r"ユイ(達|たち)?|[。、「」]", "", t); return {t[i:i + 2] for i in range(len(t) - 1)}

def erabu():
    D = json.load(open(os.path.join(URA, "思い出.json"), encoding="utf-8")); T = json.load(open(os.path.join(URA, "キーワード表.json"), encoding="utf-8"))
    O = D["murabito"]["タイガー"]["omoide"]; ev = {f: e["id"] for e in T["件"] for f in e["fids"]}
    O = [m for m in O if m["fid"] in ev]; B = {m["fid"]: bg(m["text"]) for m in O}
    R = []
    for m in O:
        s, n = max(((len(B[m["fid"]] & B[n["fid"]]) / max(1, len(B[m["fid"]] | B[n["fid"]])), n) for n in O if ev[n["fid"]] != ev[m["fid"]]), key=lambda x: (x[0], x[1]["fid"]))
        R.append((s, m, n))
    R.sort(key=lambda x: (-x[0], x[1]["fid"]))
    tsukatta = set(); E = []; H = []
    for s, m, n in R:
        if len(E) == 15: break
        if ev[m["fid"]] in tsukatta or ev[n["fid"]] in tsukatta: continue
        if m["fid"] in UKEZU or n["fid"] in UKEZU: continue                       # ウ：帳面の食い違い → カードにしない
        tsukatta |= {ev[m["fid"]], ev[n["fid"]]}
        if m["fid"] in A or n["fid"] in A:                                            # ア：新しい方をカードに・正解も新しい方
            furui, atarashii = sorted([m, n], key=lambda x: x["date"])
            E.append(dict(shurui="erabu", shurui_na="選ぶ", kata="a", kata_na="言い直した事（新しい方が正解）", fid=atarashii["fid"], hi=atarashii["date"], bun=atarashii["text"], moto_bun=atarashii["text"], hanashi=atarashii["ev"],
                          mae=dict(fid=furui["fid"], hi=furui["date"], bun=furui["text"]), nitaguai=round(s, 2)))
        elif m["fid"] in I:                                                           # イ：別の出来事。見分けが付く言葉を足した文
            E.append(dict(shurui="erabu", shurui_na="選ぶ", kata="i", kata_na="別の出来事（見分けの言葉つき）", fid=m["fid"], hi=m["date"], bun=I[m["fid"]][0], moto_bun=m["text"], hanashi=m["ev"],
                          nita=dict(fid=n["fid"], hi=n["date"], bun=n["text"], setsumei=I[m["fid"]][1]), nitaguai=round(s, 2)))
        else: raise SystemExit("似た話のカード %s「%s」は、まだ人が元の話を読んで分けていない（ア・イ・ウ）。道具の A・I・UKEZU に足してから" % (m["fid"], m["text"]))
    for s, m, n in reversed(R):
        if len(H) == 10: break
        if ev[m["fid"]] in tsukatta or m["fid"] in HAZUSU: continue
        tsukatta.add(ev[m["fid"]])
        H.append(dict(shurui="hitotsu", shurui_na="1つだけ", fid=m["fid"], hi=m["date"], bun=BUN_NAOSHI.get(m["fid"], m["text"]), moto_bun=m["text"], hanashi=m["ev"], nitaguai=round(s, 2)))
    zen = "".join(m["text"] + m["ev"] for m in D["murabito"]["タイガー"]["omoide"])
    N = []
    for wadai, go, rei in NAI:
        atta = [g for g in go if g in zen]
        if atta: raise SystemExit("帳面に無いはずの話題が思い出にある：%s %s" % (wadai, atta))
        N.append(dict(shurui="nai", shurui_na="帳面に無い", fid=None, hi="", bun=wadai, rei=rei))
    assert (len(E), len(H), len(N)) == (15, 10, 5), (len(E), len(H), len(N))
    q = {"E": E, "H": H, "N": N}; cards = []
    for i, k in enumerate(JUN):
        c = q[k].pop(0); c["ban"] = i + 1; c["mura"] = MURA9[i % 9]; c["mura_id"] = MURA_ID[c["mura"]]; c["hi_ji"] = hi_no_iikata(c["hi"])
        for k in ("nita", "mae"):
            if c.get(k): c[k]["hi_ji"] = hi_no_iikata(c[k]["hi"])
        cards.append(c)
    return cards

if __name__ == "__main__":
    cards = erabu()
    out = {"説明": "問いを作る台のカード（画面の役）。元は裏の 思い出.json＝作り物のユイの話。道具/カードを選ぶ.py が書く。", "件": cards}
    json.dump(out, open(os.path.join(KOKO, "問いのカード.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in cards: print("%2d %-5s %-5s %-5s %s%s" % (c["ban"], c["shurui_na"], c["mura"], c["fid"] or "-", c["bun"], ("　｜似：" + c["nita"]["bun"]) if c.get("nita") else ("　｜前：" + c["mae"]["bun"]) if c.get("mae") else ""))
