import json,sys
sys.argv=[sys.argv[0]]; import kioku
from concurrent.futures import ThreadPoolExecutor
T=json.load(open("../画面/道具/風景の表.json",encoding="utf-8"))["件"]
NAME={"xmas":"クリスマス","tanjoubi":"誕生日","hanami":"花見","shougatsu":"正月","nyuugaku":"入学","goukaku":"合格","sotsugyou":"卒業","natsumatsuri":"夏祭り","halloween":"ハロウィン","yuki":"雪"}
KW={NAME[t["id"]]:t["keywords"]+t["iikae"] for t in T}
def f(lab):
    ng="・".join(KW[lab])
    p=f"作り物の中学生の女の子が友だちにふと言う一言を8個。話の場面は『{lab}』だと分かるが、次の言葉は1つも使わない：{ng}。持ち物・食べ物・天気・気持ちなど遠回しな手がかりで。名前・日付・数字なし。1つ6〜25字。JSONの文字列の配列だけ。"
    return lab,kioku.ask_gemini(p) or []
with ThreadPoolExecutor(6) as ex: R=dict(ex.map(f,list(NAME.values())))
R["替えない"]=kioku.ask_gemini("作り物の中学生の女の子が友だちにふと言う、ふだんの一言を12個。行事・季節の祝い・雪・桜・花火の話はしない。名前・日付・数字なし。1つ6〜25字。JSONの文字列の配列だけ。") or []
json.dump(R,open("風景当て_試しの生.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for k,v in R.items(): print(k,len(v))
