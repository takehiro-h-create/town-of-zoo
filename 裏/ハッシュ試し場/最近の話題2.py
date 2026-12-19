# 作者15:54『Adaptive Thresholding の考え方を使うと最近の話題が強くなるのでは？』
# 日ごとの「最近話題になった度」R[日] を EDM で持つ：話題になったら R=max(R×γ,1)、1問ごとに全部γ倍
# 適応しきい値：R が「今の全体の平均＋c×ばらつき」を超えた日だけ押し上げる（全部が最近っぽい時は誰も押さない）
# 会話の流れを作る：同じ日の問いが2つ以上ある日を「話題が続く」として、間に他の問いを3つ挟んで並べる
import random
exec(open("多解像度_EDM.py", encoding="utf-8").split if False else open("多解像度_EDM.py", encoding="utf-8").read().split("def run(")[0])
byday = collections.defaultdict(list)
for j, t in enumerate(TEr): byday[t[1]].append(j)
multi = {d: js for d, js in byday.items() if len(js) >= 2}
print("同じ日の問いが2つ以上ある日", len(multi), "日・問い", sum(len(v) for v in multi.values()))
def stream(seed):
    r = random.Random(seed); others = [j for d, js in byday.items() if len(js) < 2 for j in js]; r.shuffle(others)
    days = list(multi); r.shuffle(days); out = []
    for d in days:
        js = multi[d][:]; r.shuffle(js)
        for j in js: out.append(j); out += [others.pop() for _ in range(3) if others]
    return out + others
def run(lam, gam, mode, c=1.0, label="正解"):
    t2 = collections.Counter(); t1 = collections.Counter(); n2 = n1 = 0
    for seed in range(5):
        R = collections.defaultdict(float); seen = set()
        for j in stream(seed):
            q, want, fine, ids, Z, H = TEr[j]; s = base_s(Z)
            if lam and R:
                v = np.array(list(R.values())); th = v.mean() + c * v.std() if mode == "適応" else 0.0
                s = s + lam * np.array([max(R.get(i, 0) - th, 0) for i in ids])
            o = [ids[x] for x in np.argsort(-s)]
            if want in seen:
                n2 += 1
                for kk in (1, 3): t2[kk] += want in o[:kk]
            else:
                n1 += 1
                for kk in (1, 3): t1[kk] += want in o[:kk]
            for d in R: R[d] *= gam
            top = want if label == "正解" else o[0]
            R[top] = max(R[top], 1.0); seen.add(want)
    return "続く話題 %d問 上位1 %d・3 %d ｜ 初めての話題 %d問 上位1 %d・3 %d" % (n2, t2[1], t2[3], n1, t1[1], t1[3])
print("押し上げなし                ", run(0, .9, "なし"))
for lab in ("正解", "村の1位"):
    for mode in ("なし", "適応"):
        print("%s %s γ0.9 強さ3  " % (lab, "EDMだけ" if mode == "なし" else "EDM＋適応しきい"), run(3, .9, mode, label=lab))
