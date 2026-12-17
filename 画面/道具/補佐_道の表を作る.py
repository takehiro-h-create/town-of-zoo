import json, sys
H={"hare":0.48,"xmas":0.64}
def s(f,y): return round(max(0.08,min(1.0,(y-H[f])/(0.88-H[f]))),2)   # 12/16 17:45 下限 0.2→0.08（もう一段奥を足したため）
T={
"hare":dict(file="絵/fukei_hare_a.jpg",ten=[
 ("t1",0.12,0.87,{}),("t2",0.30,0.88,{}),("t3",0.50,0.88,{"yoru":True}),("t4",0.69,0.87,{}),("t5",0.88,0.87,{}),
 ("m1",0.20,0.79,{}),("m2",0.40,0.79,{}),("m3",0.69,0.79,{}),("m4",0.90,0.79,{}),
 ("k1",0.69,0.715,{}),("o1",0.665,0.64,{}),("o2",0.625,0.598,{"neru":True}),("o3",0.75,0.655,{}),("o4",0.81,0.64,{"neru":True})],
 sen=[("t1","t2"),("t2","t3"),("t3","t4"),("t4","t5"),("m1","m2"),("m2","m3"),("m3","m4"),
      ("t1","m1"),("t2","m1"),("t2","m2"),("t3","m2"),("t3","m3"),("t4","m3"),("t5","m4"),
      ("m3","k1"),("k1","o1"),("o1","o2"),("o1","o3"),("o3","o4")]),
"xmas":dict(file="絵/fukei_xmas_a.jpg",ten=[
 ("t1",0.12,0.88,{}),("t2",0.30,0.88,{}),("t3",0.50,0.88,{"yoru":True}),("t4",0.70,0.88,{}),("t5",0.88,0.88,{}),
 ("m1",0.20,0.81,{}),("m2",0.50,0.81,{}),("m3",0.80,0.81,{}),
 ("o1",0.22,0.735,{}),("o2",0.36,0.705,{"neru":True}),("o3",0.50,0.755,{}),("o4",0.66,0.715,{}),("o5",0.80,0.735,{}),("o6",0.86,0.735,{"neru":True})],
 sen=[("t1","t2"),("t2","t3"),("t3","t4"),("t4","t5"),("m1","m2"),("m2","m3"),
      ("t1","m1"),("t2","m1"),("t3","m2"),("t4","m3"),("t5","m3"),
      ("m1","o1"),("o1","o2"),("o2","o3"),("m2","o3"),("o3","o4"),("o4","o5"),("o5","o6"),("m3","o5")]),
}
out={"版":1,
 "説明":"見えない道の表（画面の補佐・2026-12-16）。風景ごとに、村人が歩いて良い点(ten)と、点をつなぐ線(sen)。歩くのは線の上だけ。"
  "x,y＝村人の足元の場所（風景の絵の幅・高さに対する割合。y は上が0）。ookisa＝その点での村人の大きさ（今の手前の大きさ＝1。各村人の ookisa にさらに掛ける）。"
  "線の途中は、両端の点の x・y・ookisa をまっすぐ割って使う。oku＝true は柵や花壇より奥（村人を家並みの手前・ほかの村人より後ろに描く）。"
  "neru＝奥で寝る場所。yoru＝名前を呼ばれて寄って来る場所（手前の真ん中）。chiheisen＝大きさの計算に使った線（ookisa＝(y−chiheisen)/(0.88−chiheisen)、y=0.88で1）。"
  "建物・水・柵・木・街灯の上には点も線も置いていない。建物の後ろへ回る線は無い。",
 "fukei":{}}
for f,v in T.items():
    ids={t[0] for t in v["ten"]}
    assert all(a in ids and b in ids for a,b in v["sen"])
    out["fukei"][f]={"file":v["file"],"chiheisen":H[f],
      "ten":[dict(id=i,x=x,y=y,ookisa=s(f,y),oku=y<0.76 if f=="xmas" else y<0.73,**e) for i,x,y,e in v["ten"]],
      "sen":[list(p) for p in v["sen"]]}
json.dump(out,open("道具/道の表.json","w"),ensure_ascii=False,indent=1)
print({f:len(v["ten"]) for f,v in out["fukei"].items()})

# ---- 残りの9枚（いつもの村と同じ家並み。違う物の所だけ点を動かす・消す）----
import copy
BASE = T["hare"]
def ika(fid, kesu=(), ugokasu=None, tasu=(), sen_tasu=(), neru=None):
    ten = [list(t) for t in copy.deepcopy(BASE["ten"]) if t[0] not in kesu]
    for t in ten:
        if ugokasu and t[0] in ugokasu: t[1], t[2] = ugokasu[t[0]]
        e = dict(t[3]); e.pop("neru", None)
        if neru and t[0] in neru: e["neru"] = True
        t[3] = e
    ten += [list(t) for t in tasu]
    ids = {t[0] for t in ten}
    sen = [s for s in BASE["sen"] if s[0] in ids and s[1] in ids] + list(sen_tasu)
    H[fid] = H["hare"]
    T2[fid] = dict(file="絵/fukei_%s.jpg" % fid, ten=[tuple(t) for t in ten], sen=sen)
T2 = {}
ika("tanjoubi", kesu=["o2"], ugokasu={"o3": (0.78, 0.655)}, neru=["o4"])
ika("shougatsu", kesu=["o2"], neru=["o4"])
ika("goukaku", ugokasu={"o2": (0.645, 0.605), "o3": (0.76, 0.66)}, neru=["o2", "o4"])
ika("sotsugyou", kesu=["o4"], ugokasu={"o3": (0.725, 0.655)}, neru=["o2"])
ika("natsumatsuri", ugokasu={"o3": (0.73, 0.655)}, neru=["o2", "o4"])
ika("halloween", ugokasu={"o1": (0.655, 0.645), "o3": (0.765, 0.66), "o4": (0.815, 0.645)}, neru=["o2", "o4"])
ika("yuki", kesu=["o3", "o4"], ugokasu={"k1": (0.685, 0.715)}, neru=["o2"])
ika("nyuugaku", ugokasu={"k1": (0.68, 0.72), "o1": (0.675, 0.65), }, kesu=["o2", "o3", "o4"],
    tasu=[("mc", 0.50, 0.79, {}), ("kc", 0.50, 0.72, {}), ("ob", 0.50, 0.68, {"neru": True})],
    sen_tasu=[("m2", "mc"), ("mc", "m3"), ("t3", "mc"), ("mc", "kc"), ("kc", "ob")])
# 花見：柵が無い。ござの上も歩ける。ぼんぼりの柱をよける
ika("hanami", kesu=["o1", "o2", "o3"], ugokasu={"k1": (0.685, 0.725)},
    tasu=[("g1", 0.11, 0.72, {"neru": True}), ("g2", 0.23, 0.655, {}), ("g3", 0.76, 0.725, {}), ("o5", 0.70, 0.645, {})],
    sen_tasu=[("m1", "g1"), ("t1", "g1"), ("g1", "g2"), ("k1", "g3"), ("m4", "g3"), ("k1", "o5"), ("o5", "o4")], neru=["g3"])
for f, v in T2.items():
    ids = {t[0] for t in v["ten"]}
    assert all(a in ids and b in ids for a, b in v["sen"]), f
    # 重なった点の名前を作り直さない（o4 等が2つにならないように）
    assert len(ids) == len(v["ten"]), f
    out["fukei"][f] = {"file": v["file"], "chiheisen": H[f],
      "ten": [dict(id=i, x=x, y=y, ookisa=s(f, y), oku=y < 0.73, **{k: e[k] for k in e}) for i, x, y, e in v["ten"]],
      "sen": [list(p) for p in v["sen"]]}
json.dump(out, open("道具/道の表.json", "w"), ensure_ascii=False, indent=1)
print({f: (len(v["ten"]), len(v["sen"]), sum(1 for t in v["ten"] if t.get("neru")), sum(1 for t in v["ten"] if t.get("yoru"))) for f, v in out["fukei"].items()})

# ---- 12/16 17:45 晴れ・クリスマスを広げる（作者「もう一段奥まで・アオちゃんのところからも・遠近法」）----
# 晴れ：手前の道から奥へ上がれる地面は、右の花壇と柵のすき間（k1）だけ。左は柵（x0.07〜0.37）と花壇（0.355〜0.655）が続いていて、すき間が無い（柵の端と花壇の角の間は約0.01で村人が通れない）。
#   → 奥の中で左へ回す：o2 → 花壇の裏（o5）→ 池の橋（b1→b2→b3）→ 飛び石（o6）→ 赤い家の横・池の左（o7・寝る）。左の村人も道の表の一番短い道で奥へ入れる。
#   もう一段奥：石で囲んだ花畑と店の間（s1）・井戸とわら屋根の家の間（s3）。これより奥は家・小川・花畑・奥の柵で地面が見えないので点を置かない。
TASU = {
 "hare": ([("o5",0.48,0.586,{}),("b1",0.405,0.583,{}),("b2",0.37,0.562,{}),("b3",0.335,0.588,{}),("o6",0.265,0.578,{}),("o7",0.225,0.625,{"neru":True}),
           ("s1",0.527,0.566,{"neru":True}),("s3",0.76,0.575,{"neru":True})],
          [("o2","o5"),("o5","b1"),("b1","b2"),("b2","b3"),("b3","o6"),("o6","o7"),("o5","s1"),("o3","s3")]),
# クリスマス：左（m1→o1）からも右からも入れる。もう一段奥＝ツリーの左右の奥へ続く雪の道（s1・s2・寝る）。ツリーの裏は通らない。
 "xmas": ([("s1",0.415,0.668,{"neru":True}),("s2",0.565,0.668,{"neru":True})],
          [("o2","s1"),("o3","s1"),("o3","s2"),("o4","s2")]),
}
for f,(ten,sen) in TASU.items():
    v=out["fukei"][f]; ids={t["id"] for t in v["ten"]}
    for i,x,y,e in ten:
        assert i not in ids, (f,i); ids.add(i)
        v["ten"].append(dict(id=i,x=x,y=y,ookisa=s(f,y),oku=True,**e))
    for a,b in sen: assert a in ids and b in ids,(f,a,b); v["sen"].append([a,b])
out["版"]=2
out["説明"]+=" 版2（12/16 17:45）：晴れ・クリスマスに、もう一段奥の点（s で始まる名前・大きさ0.1〜0.24）と、晴れの奥を左へ回る道（花壇の裏→池の橋→飛び石→赤い家の横）を足した。点と線の形は版1と同じ。"
json.dump(out, open("道具/道の表.json", "w"), ensure_ascii=False, indent=1)
print({f:[(t["id"],t["ookisa"]) for t in out["fukei"][f]["ten"] if t["id"][0] in "sbo"] for f in TASU})

# ---- 12/16 17:55 猫の道（作者「アオちゃんどんなところでも通っていくもん」）----
# 点の印：neko=true＝アオちゃんだけが立てる点／tobu=true＝この点へは飛び乗る（高い所・低い所へ）。
# 線：猫の道は sen に混ぜず、別の欄 neko_sen に入れる（今の村.html は sen だけ読むので、画面の役が対応するまでタイガー・ゼブラが通ることは無い）。
# 高い所の点の ookisa は、その物が立っている地面の深さで決めた（柵の上＝柵の足元の大きさ）。水の上・空中は通さない。
NEKO = {
 "hare": ([("nk1",0.20,0.73,{"ookisa":s("hare",0.73)}),              # 柵の手前の草
           ("nk2",0.20,0.672,{"ookisa":s("hare",0.715),"tobu":True}),  # 柵の上（左のアオちゃんの側から奥へ）
           ("nk3",0.44,0.702,{"ookisa":s("hare",0.715),"tobu":True}),  # 花壇の前の縁石
           ("nk4",0.455,0.663,{"ookisa":s("hare",0.68)}),              # 花壇の中の石の仕切り（花の間）
           ("nk5",0.47,0.603,{"ookisa":s("hare",0.61)}),               # 花壇の裏の縁
           ("nk6",0.17,0.594,{"ookisa":s("hare",0.61),"tobu":True,"neru":True}),   # 赤い家の縁側で寝る
           ("nk7",0.695,0.597,{"ookisa":s("hare",0.625),"tobu":True}),  # 井戸のふち
           ("nk8",0.705,0.525,{"ookisa":s("hare",0.625),"tobu":True,"neru":True}), # 井戸の屋根で寝る
           ("nk9",0.86,0.588,{"ookisa":s("hare",0.60),"tobu":True})],   # わら屋根の家の縁側
          [("m1","nk1"),("t1","nk1"),("nk1","nk2"),("nk2","o7"),
           ("m2","nk3"),("t2","nk3"),("nk3","nk4"),("nk4","nk5"),("nk5","o5"),
           ("o7","nk6"),("o6","nk6"),
           ("o1","nk7"),("nk7","nk8"),
           ("o4","nk9"),("s3","nk9")]),
 "xmas": ([("nk1",0.33,0.682,{"ookisa":s("xmas",0.682)}),             # パン屋の窓の前
           ("nk2",0.33,0.657,{"ookisa":s("xmas",0.675),"tobu":True}),  # パン屋の窓のふち
           ("nk3",0.35,0.578,{"ookisa":s("xmas",0.675),"tobu":True,"neru":True}),  # パン屋の日よけの上で寝る
           ("nk4",0.795,0.665,{"ookisa":s("xmas",0.705),"tobu":True}), # 看板の上
           ("nk5",0.865,0.59,{"ookisa":s("xmas",0.71),"tobu":True})],  # 右の店の日よけの上
          [("o2","nk1"),("nk1","nk2"),("nk2","nk3"),("o5","nk4"),("nk4","nk5")]),
}
for f,(ten,sen) in NEKO.items():
    v=out["fukei"][f]; ids={t["id"] for t in v["ten"]}
    for i,x,y,e in ten:
        assert i not in ids,(f,i); ids.add(i)
        v["ten"].append(dict(id=i,x=x,y=y,ookisa=e.pop("ookisa"),oku=True,neko=True,**e))
    for a,b in sen: assert a in ids and b in ids,(f,a,b)
    v["neko_sen"]=[list(p) for p in sen]
out["版"]=3
out["説明"]+=" 版3（12/16 17:55）：猫の道。neko=true の点はアオちゃんだけ立てる点、tobu=true はその点へ飛び乗る印。猫の道の線は sen ではなく neko_sen（アオちゃんだけ通る。sen と合わせて使う）。高い所の点の ookisa は、その物の足元の深さの大きさ。"
json.dump(out, open("道具/道の表.json", "w"), ensure_ascii=False, indent=1)
print({f:[(t["id"],t["ookisa"],t.get("tobu",False),t.get("neru",False)) for t in out["fukei"][f]["ten"] if t.get("neko")] for f in NEKO})

# ---- 12/16 18:05 残りの9枚にも「もう一段奥」と「猫の道」（家並みは晴れと同じ。その絵の飾りに当たる点は置かない）----
HT, HS = TASU["hare"]; NT, NS = NEKO["hare"]
NOOK = {i: o for i, x, y, o in [(t[0], t[1], t[2], t[3]) for t in []]}
nook = {t["id"]: t["ookisa"] for t in out["fukei"]["hare"]["ten"] if t.get("neko")}
KUBARU = {   # 置かない点（と訳）・動かす点・足す線（地面 sen／猫 neko）
 "tanjoubi":    dict(nuku="o5 s1 nk3 nk4 nk5 s3", why="真ん中はケーキの台と贈り物、井戸の右は風船"),
 "shougatsu":   dict(nuku="", why="門松は花壇の両端だけで、点に当たらない"),
 "goukaku":     dict(nuku="o5 s1 b1 nk3 nk4 nk5 s3", why="真ん中はだるまの台・くす玉・花の壺、井戸の右は紅白の幕"),
 "sotsugyou":   dict(nuku="s3", why="井戸の右に石灯籠", neko=[("o3","nk9")]),
 "natsumatsuri":dict(nuku="o5 s1 nk3 nk4 nk5 b1 b2 b3 s3", why="真ん中はやぐら、橋の前と井戸の右はのぼり"),
 "halloween":   dict(nuku="nk3", why="花壇の前にかぼちゃ", ugokasu={"o5":(0.505,0.586),"nk9":(0.815,0.586),"nk6":(0.19,0.594)}),
 "yuki":        dict(nuku="s3 nk9", why="o3・o4 が無い絵で、井戸の右へ行く道がつながらない（右の雪だるま）", ugokasu={"o7":(0.205,0.618)}),   # 左の雪だるまの頭に寝ないよう少し左へ
 "nyuugaku":    dict(nuku="o5 s1 nk3 nk4 nk5 nk8 s3 nk9", why="真ん中は桜の木とベンチ、井戸は花のアーチの中（屋根に乗れない）、o3・o4 が無い"),
 "hanami":      dict(nuku="o5 s1 nk1 nk2 nk3 nk4 nk5", why="柵が無い（ござの所から入れる）・花壇の角にぼんぼり・o5 は花見の表で使っている名前",
                     sen=[("g2","o7"),("o4","s3")], neko=[("s3","nk7")]),
}
for f, k in KUBARU.items():
    v = out["fukei"][f]; ids = {t["id"] for t in v["ten"]}; nuku = set(k["nuku"].split())
    mv = k.get("ugokasu", {})
    for i, x, y, e in HT:
        if i in nuku: continue
        assert i not in ids, (f, i); x, y = mv.get(i, (x, y)); ids.add(i)
        v["ten"].append(dict(id=i, x=x, y=y, ookisa=s(f, y), oku=True, **e))
    for i, x, y, e in NT:
        if i in nuku: continue
        assert i not in ids, (f, i); x, y = mv.get(i, (x, y)); ids.add(i)
        e2 = {a: b for a, b in e.items() if a != "ookisa"}
        v["ten"].append(dict(id=i, x=x, y=y, ookisa=nook[i], oku=True, neko=True, **e2))
    v["sen"] += [[a, b] for a, b in HS + k.get("sen", []) if a in ids and b in ids]
    v["neko_sen"] = [[a, b] for a, b in NS + k.get("neko", []) if a in ids and b in ids]
    v["tasanakatta"] = k["why"]
out["版"] = 4
out["説明"] += " 版4（12/16 18:05）：残りの9枚にも、もう一段奥（s1・s3）・奥を左へ回る道・猫の道を、その絵の飾りに当たらない所だけ足した。置かなかった訳は各風景の tasanakatta。"
json.dump(out, open("道具/道の表.json", "w"), ensure_ascii=False, indent=1)
print({f: (len(out["fukei"][f]["ten"]), len(out["fukei"][f]["sen"]), len(out["fukei"][f].get("neko_sen", []))) for f in out["fukei"]})
