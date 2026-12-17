#!/bin/zsh
# 頼み18：1回の鍛えを見張り→取り出し→合体→測る（係と同じ探し方・本物の係が話している間は待つ）→まとめを出す。使い方: 回す.sh 実験8 <experiment_id>
N=$1; E=$2; U=${0:A:h}; R=${TOZ_MODEL_DIR:-$U/../頭脳}; PY=${TOZ_PYTHON:-$U/../.venv/bin/python}   # 置き場所は README「動かし方」と同じ（環境変数で替えられる）
mkdir -p $R/$N && cp $R/実験7/見張って取る.sh $R/$N/ && cd $R/$N && zsh 見張って取る.sh $E > 記録_見張り.txt 2>&1
ls lora/**/adapter_model.safetensors >/dev/null 2>&1 || { echo "取り出せなかった"; tail -3 記録_見張り.txt; exit 1; }
matsu(){ while [[ -e $U/測りを止める ]] || { [[ -e $U/係が話した時刻.txt ]] && (( $(date +%s) - $(cut -d. -f1 $U/係が話した時刻.txt) < 90 )); }; do sleep 10; done; }
matsu; cd $U && HF_HUB_OFFLINE=1 /usr/sbin/taskpolicy -b $PY 合体.py $N > $R/$N/記録_合体.txt 2>&1 && matsu && HF_HUB_OFFLINE=1 /usr/sbin/taskpolicy -b $PY 測る12.py $R/$N/鍛えたAI $N > 記録_測る12_$N.txt 2>&1
matsu; HF_HUB_OFFLINE=1 /usr/sbin/taskpolicy -b $PY 測る_見せ場.py $R/$N/鍛えたAI $N 2>&1 | grep まとめ見せ場
tail -1 $R/$N/記録_見張り.txt; grep -v -i "warn\|it/s" 記録_測る12_$N.txt | tail -2
python3 - $N <<'P'
import json,re,sys
n=sys.argv[1]; X=set(json.load(open('数え直す_公平_結果.json'))['除く']); T=lambda v:v in(True,'True')
d=json.load(open('測定_%s_166.json'%n)); d2=[o for o in d if o['no'] not in X]
eng=sum(1 for o in d if re.search('[A-Za-z]{3,}',o['kotae'])); import saiten2
kan=sum(1 for o in d if not saiten2._kirei(o['kotae']))
print("まとめ",n,"第1版",sum(T(o['ok']) for o in d),"第2版",sum(T(o['ok2']) for o in d),"148",sum(T(o['ok']) for o in d2),sum(T(o['ok2']) for o in d2),"英語",eng,"きれいでない",kan,
  {s:sum(T(o['ok2']) for o in d if o['shu']==s) for s in ['思い出す','選ぶ','知らない','個性']})
P
