# 線B2本目：風景当ての教材。ユイの一言だけ → 11の答えのどれか1つ。作り物のユイ。Geminiで一言を作る。
import json, sys, re, random, os
sys.argv=[sys.argv[0]]; import kioku
T=json.load(open("../画面/道具/風景の表.json",encoding="utf-8"))["件"]
NAME={"xmas":"クリスマス","tanjoubi":"誕生日","hanami":"花見","shougatsu":"正月","nyuugaku":"入学","goukaku":"合格","sotsugyou":"卒業","natsumatsuri":"夏祭り","halloween":"ハロウィン","yuki":"雪"}
KW={NAME[t["id"]]:t["keywords"]+t["iikae"] for t in T}
def ask(label, how, n, seed):
    if label=="替えない":
        p=f"中学2年の女の子ユイ（作り物）が、動物の村人に話しかける短い一言を{n}個。ふだんの雑談（学校・部活・食べ物・天気・友だち・ゲーム・宿題など）。次の行事や季節の場面を思わせる言葉は使わない：{'・'.join(NAME.values())}・桜・花火・サンタ・ケーキ・受験。{how}"
    else:
        p=f"中学2年の女の子ユイ（作り物）が、動物の村人に話しかける短い一言を{n}個。どれも『{label}』の場面の話だと誰でも分かる一言。{how}"
    p+=f"人の名前・日付・数字は入れない。1つ8〜30字。重ならないように。番号{seed}。JSONの文字列の配列だけで返す。"
    r=kioku.ask_gemini(p) or []
    return [s.strip() for s in r if isinstance(s,str)]
HOW=["言葉『{k}』をそのまま入れる。","言葉『{k}』は使わず、言い換えや物・様子で分かるようにする（例：雪降ってきたね→雪）。"]
from concurrent.futures import ThreadPoolExecutor
jobs=[]
for lab in list(NAME.values())+["替えない"]:
    for i,h in enumerate(HOW*3 if lab!="替えない" else HOW[:1]*6):
        jobs.append((lab,h.format(k=lab) if lab!="替えない" else "",i))
with ThreadPoolExecutor(6) as ex: rs=list(ex.map(lambda j: (j[0],ask(j[0],j[1],35,j[2])), jobs))
out={}
for lab,r in rs: out.setdefault(lab,[]).extend(r)
for k,v in out.items(): print(k,len(v),flush=True)
json.dump(out,open("風景当て_生.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
