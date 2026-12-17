# 頼み16 A ア：鍛えた小さいAI（実験6）に、村人同士の世間話を1つずつ言わせる（相手の一言を入力に）。20本作って読む。思い出は入れない。
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import json, os, random, time
from mlx_lm import load, generate
H = os.path.dirname(os.path.abspath(__file__))
m, t = load(basho.zunou("実験6", "鍛えたAI"))
MURA = ["タイガー", "ゼブラ", "アオちゃん"]; FUKEI = {"hare": "晴れのいつもの村", "xmas": "雪の降るクリスマスの村", "natsu": "夏祭りの夜の村", "yuki": "雪の積もった村"}
def say(mura, aite, aite_kotoba, fukei, kyou):
    pr = "村人：%s\n場面：%sとの世間話（%s）\n今日：%s\n相手：%s" % (mura, aite, FUKEI[fukei], kyou, aite_kotoba)
    p = t.apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
    return generate(m, t, prompt=p, max_tokens=60, verbose=False).strip()
rnd = random.Random(16); out = []; ts = []
for i in range(20):
    a, b = rnd.sample(MURA, 2); f = rnd.choice(list(FUKEI)); kyou = "2026-12-16"
    kaiwa = []; prev = ""
    for j in range(4):
        sp, ai = (a, b) if j % 2 == 0 else (b, a); t0 = time.time()
        k = say(sp, ai, prev, f, kyou); ts.append(time.time() - t0); kaiwa.append(dict(mura=sp, kotoba=k)); prev = k
    out.append(dict(futari=[a, b], fukei=f, kaiwa=kaiwa))
json.dump(out, open(os.path.join(H, "世間話_ア_20本.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("1つの秒 平均", round(sum(ts) / len(ts), 2))
for o in out:
    print("■", o["futari"], o["fukei"])
    for k in o["kaiwa"]: print("  ", k["mura"], ":", k["kotoba"])
