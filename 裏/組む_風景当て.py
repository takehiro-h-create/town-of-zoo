import json,re,random,difflib
random.seed(16)
T=json.load(open("../画面/道具/風景の表.json",encoding="utf-8"))["件"]
NAME={"xmas":"クリスマス","tanjoubi":"誕生日","hanami":"花見","shougatsu":"正月","nyuugaku":"入学","goukaku":"合格","sotsugyou":"卒業","natsumatsuri":"夏祭り","halloween":"ハロウィン","yuki":"雪"}
KW={NAME[t["id"]]:t["keywords"]+t["iikae"] for t in T}
def icchi(s):
    for lab,ws in KW.items():
        if any(w in s for w in ws): return lab
    return "替えない"
KAN=re.compile(r"[们这说时间对为么欢哦吗呢让话还过见觉爱谢应该而那吧啊呀很您咱啦嘛]")
def ng(s): return bool(re.search(r"[0-9０-９]|月.{0,2}日|\d",s)) or bool(KAN.search(s)) or bool(re.search(r"[A-Za-z]",s)) or "さん" in s or "くん" in s or "君" in s or "ちゃん" in s
S=json.load(open("風景当て_試しの生.json",encoding="utf-8"))
test=[]
for lab,v in S.items():
    v=[s for s in v if not ng(s) and (lab=="替えない" or icchi(s)!=lab)]
    if lab=="替えない": v=[s for s in v if icchi(s)=="替えない"]
    test+= [(s,lab) for s in v[:(10 if lab=="替えない" else 4)]]
G=json.load(open("風景当て_生.json",encoding="utf-8"))
seen={};drop={"ng":0,"dup":0,"conf":0,"test_near":0,"kaenai_kw":0}
ts=[t for t,_ in test]
for lab,v in G.items():
    for s in v:
        s=s.strip("「」 ")
        if ng(s): drop["ng"]+=1; continue
        if lab=="替えない" and icchi(s)!="替えない": drop["kaenai_kw"]+=1; continue
        if any(difflib.SequenceMatcher(None,s,t).ratio()>0.7 for t in ts): drop["test_near"]+=1; continue
        if s in seen:
            if seen[s]!=lab: seen[s]=None; drop["conf"]+=1
            else: drop["dup"]+=1
            continue
        seen[s]=lab
rows=[(s,l) for s,l in seen.items() if l]
by={}
for s,l in rows: by.setdefault(l,[]).append(s)
CAP=min(len(v) for v in by.values()); CAP=min(CAP,140)
out=[]
for l,v in by.items(): random.shuffle(v); out+= [(s,l) for s in v[:CAP]]
random.shuffle(out)
P="ユイの一言に合う村の風景を1つ答える。\n一言："
with open("鍛える行B2_風景当て.jsonl","w",encoding="utf-8") as f:
    for s,l in out: f.write(json.dumps({"prompt":P+s,"completion":l},ensure_ascii=False)+"\n")
json.dump([{"hitokoto":s,"kotae":l} for s,l in test],open("風景当て_試し50.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("試し",len(test),"言葉の一致で当たる",sum(icchi(s)==l for s,l in test))
print("教材",len(out),"1答え",CAP,"外した",drop)
print("各答え",{l:min(len(v),CAP) for l,v in by.items()})
# 渡す前の数え
L=[json.loads(x) for x in open("鍛える行B2_風景当て.jsonl")]
print("数字・名前・英字・簡体字",sum(ng(r["prompt"][len(P):]) for r in L),"食い違い",len({r["prompt"] for r in L})-len(L))
