# 「思い出した」の2回目が、どれだけ出て、出た時にどれだけ正しい日か（試験105＋人24・正解つき）
import sys, os, json, collections
from concurrent.futures import ThreadPoolExecutor
sys.argv=[sys.argv[0]]; exec(open("比べる_探し方.py").read().split("W = [")[0])
import omoidasu
def one(q):
    mae=[x["fid"] for x in omoide_emb.erabu_emb(emb, "アオちゃん", q["toi"], KYOU, k=3)]
    want=ev_of[q["fid"]]; mae_ok = want in [ev_of[f] for f in mae]
    r=omoidasu.erabu(emb, "アオちゃん", q["toi"], KYOU, mae)
    return mae_ok, (None if not r else ev_of[r["mem"][0]["fid"]]==want)
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one, Q))
c=collections.Counter((a, b) for a, b in R)
print("1回目の3件に正解の日：あり/なし =", sum(a for a,_ in R), "/", sum(not a for a,_ in R))
print("2回目が出た数", sum(b is not None for _,b in R), " うち正しい日", sum(b is True for _,b in R))
print("1回目が外れ→2回目で正しい日", c[(False,True)], "／1回目が外れ→2回目も外れ", c[(False,False)], "／1回目が外れ→2回目なし", c[(False,None)])
print("1回目が当たり→2回目が別の日を言った(余計)", c[(True,True)]+c[(True,False)])
