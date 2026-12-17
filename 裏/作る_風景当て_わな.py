# 言葉は入るが場面の話でない一言（答え＝替えない）。教材用と試し用を別に作る。
import json,sys
sys.argv=[sys.argv[0]]; import kioku
from concurrent.futures import ThreadPoolExecutor
T=json.load(open("../画面/道具/風景の表.json",encoding="utf-8"))["件"]
W=sorted({w for t in T for w in t["keywords"]+t["iikae"]})
def f(i):
    p=("作り物の中学生の女の子がふと言う一言を20個。どれも次の言葉のどれか1つをそのまま含むが、行事や季節の場面の話ではない一言にする"
       "（例：『雪見だいふく食べた』『合格点は何点？』『桜色のペン買った』『花火みたいな髪型』）。言葉："+"・".join(W)+
       f"。名前・日付・数字なし。1つ6〜25字。番号{i}。JSONの文字列の配列だけ。")
    return kioku.ask_gemini(p) or []
with ThreadPoolExecutor(6) as ex: R=sum(ex.map(f,range(10)),[])
json.dump(R,open("風景当て_わなの生.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print(len(R))
