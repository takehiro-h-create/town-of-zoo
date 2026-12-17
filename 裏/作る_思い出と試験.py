# 実験4の作り物（ユイの帳面・事実・試験4）から「思い出.json」と「固定試験.json」を作る。作り物の人物ユイだけ。
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import json, os
SRC = basho.zunou("実験4")
H = os.path.dirname(os.path.abspath(__file__))
L = lambda n: json.load(open(os.path.join(SRC, n), encoding="utf-8"))
EP = {e["id"]: e for e in L("帳面.json")}; F = L("事実.json"); T = L("試験4.json")
FD = {f["fid"]: f for f in F}; FE = {}
for f in F: FE.setdefault(f["id"], []).append(f)
PERSONA = {"タイガー": "トラ。優しいお姉さん。包むように話す。「〜だよ」「〜だったね」",
           "ゼブラ": "シマウマの男の子。ちょっと意地悪でからかうが、ユイの事が気になっている。「〜じゃん」「〜だろ」「べ、別に」",
           "アオちゃん": "ユイの家の猫。クールで賢い。言葉は短め。「〜だね」「〜でしょ」"}
# 村人ごとの思い出のファイル。ユイが話した事（短い事実・日付つき）。いまは3頭とも同じ事を聞いている（村人ごとに足していける形）。
mem = [{"fid": f["fid"], "date": EP[f["id"]]["hi"], "text": f["jijitsu"], "kotae": f["kotae"], "ev": EP[f["id"]]["dekigoto"]} for f in F]
mem.sort(key=lambda m: (m["date"], m["fid"]))
json.dump({"about": "作り物の人物ユイが村人に話した事。日付はユイが話した日。", "murabito": {n: {"kuchiburi": p, "omoide": mem} for n, p in PERSONA.items()}},
          open(os.path.join(H, "思い出.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
out = []
for t in T:
    toi = t["toi"]; x = dict(no=t["no"], shu=t["shu"], mura=t["mura"], kyou=t["kyou"], toi=toi, id=t["id"], fid=t["fid"])
    x["ev"] = EP[t["id"]]["dekigoto"] if t["id"] in EP else ""
    if t["shu"] == "見せ場":
        x["kagi"] = ["出会|会った|初めて", "12月25日|25日|2024|2年前|二年前"]
        x["ref"] = "ユイは12月25日（2024年）の朝にアオちゃんと初めて会った。"; x["kotae_event"] = []
    elif t["shu"] in ("思い出す", "選ぶ"):
        evf = FE.get(t["id"], [])
        x["kagi"] = [k for k in t["kagi"] if k]
        x["ref"] = FD[t["fid"]]["jijitsu"] if t["fid"] in FD else "".join(f["jijitsu"] for f in evf)
        x["kotae_event"] = [f["kotae"] for f in evf]
    else:
        x["kagi"] = []; x["ref"] = ""; x["kotae_event"] = []
    out.append(x)
json.dump(out, open(os.path.join(H, "固定試験.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("思い出", len(mem), "固定試験", len(out))
