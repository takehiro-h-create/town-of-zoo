# 風景当て：試し50本＋わな10本を、鍛えたAIと今の言葉の一致で並べる。答えの秒とメモリも。
import sys, json, time, os
from mlx_lm import load, generate
import mlx.core as mx
H=os.path.dirname(os.path.abspath(__file__)); model, label = sys.argv[1], sys.argv[2]
T=json.load(open(os.path.join(H,"../画面/道具/風景の表.json"),encoding="utf-8"))["件"]
NAME={"xmas":"クリスマス","tanjoubi":"誕生日","hanami":"花見","shougatsu":"正月","nyuugaku":"入学","goukaku":"合格","sotsugyou":"卒業","natsumatsuri":"夏祭り","halloween":"ハロウィン","yuki":"雪"}
KW={NAME[t["id"]]:t["keywords"]+t["iikae"] for t in T}
def icchi(s):
    for lab,ws in KW.items():
        if any(w in s for w in ws): return lab
    return "替えない"
X=json.load(open(os.path.join(H,"風景当て_試し50.json"),encoding="utf-8"))+json.load(open(os.path.join(H,"風景当て_試しわな10.json"),encoding="utf-8"))
t0=time.time(); m,tk=load(model); tl=time.time()-t0
P="ユイの一言に合う村の風景を1つ答える。\n一言："
out=[]; ts=[]
for x in X:
    p=tk.apply_chat_template([{"role":"user","content":P+x["hitokoto"]}],add_generation_prompt=True,tokenize=False,enable_thinking=False)
    a=time.time(); g=generate(m,tk,prompt=p,max_tokens=8,verbose=False).strip().split("\n")[0]; ts.append(time.time()-a)
    out.append(dict(x, ai=g, icchi=icchi(x["hitokoto"])))
def score(k):
    ba=[o for o in out[:50] if o["kotae"]!="替えない"]; ka=[o for o in out if o["kotae"]=="替えない"]
    return dict(替えるべき所で当たる=f'{sum(o[k]==o["kotae"] for o in ba)}/{len(ba)}', 替えない所で替えない=f'{sum(o[k]=="替えない" for o in ka)}/{len(ka)}', うちわな=f'{sum(o[k]=="替えない" for o in out[50:])}/10')
print("まとめ風景当て",label,json.dumps(dict(AI=score("ai"),言葉の一致=score("icchi"),秒の中央=round(sorted(ts)[len(ts)//2],2),秒の最大=round(max(ts),2),読み込み秒=round(tl,1),メモリGB=round(mx.get_peak_memory()/1e9,1)),ensure_ascii=False))
json.dump(out,open(os.path.join(H,f"測定_風景当て_{label}.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
