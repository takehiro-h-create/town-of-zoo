# 洗い（実験14候補）：土台の教材から ①同じ村人・同じ思い出3行・ほぼ同じ一言で返事が食い違う組は1つ残す（思い出と語が多く重なる方）②思い出3行のどれとも語が重ならない返事 ③全く同じ返事（2つ目から）を外す。
# 使い方：python3 作る_教材14.py <土台.jsonl> <出す.jsonl>（土台は実験13と10の良い方）
import json, re, sys, collections
src, dst = sys.argv[1], sys.argv[2]
L = [json.loads(l) for l in open(src, encoding="utf-8")]
ai = lambda r: r["original_prompt"].split("相手：")[-1].strip(); ko = lambda r: r["original_completion"].strip()
mu = lambda r: (re.search(r"村人：(\S+)", r["original_prompt"]) or [None, "?"])[1]
mem = lambda r: tuple(re.findall(r"\n- (.+)", r["original_prompt"]))
TOK = lambda t: set(re.findall(r"[一-龥]{2,}|[ァ-ヴー]{2,}|\d+", t))
bg = lambda t: {t[k:k+2] for k in range(len(t)-1)}; J = lambda a, b: len(a & b) / max(1, len(a | b))
fit = lambda r: len(TOK(ko(r)) & set().union(*[TOK(m) for m in mem(r)] or [set()]))
out = set(); why = collections.Counter()
for i, r in enumerate(L):                                     # ②（さっき行の『ウ』は思い出と無関係な事もあるので、さっき行つきは外さない）
    if mem(r) and "さっき：" not in r["original_prompt"] and fit(r) == 0: out.add(i); why["思い出と関係ない返事"] += 1
seen = {}
for i, r in enumerate(L):                                     # ③
    if i in out or "さっき：" in r["original_prompt"]: continue     # ウはわざと元の返事を使う
    if ko(r) in seen: out.add(i); why["全く同じ返事"] += 1
    else: seen[ko(r)] = i
G = collections.defaultdict(list)
for i, r in enumerate(L):
    if i not in out: G[(mu(r), mem(r))].append(i)
for g in G.values():                                          # ①
    if len(g) < 2: continue
    for a in g:
        for b in g:
            if a < b and a not in out and b not in out and J(bg(ai(L[a])), bg(ai(L[b]))) >= 0.8 and J(bg(ko(L[a])), bg(ko(L[b]))) < 0.3:
                d = b if fit(L[a]) >= fit(L[b]) else a; out.add(d); why["食い違う組の片方"] += 1
with open(dst, "w", encoding="utf-8") as f:
    for i, r in enumerate(L):
        if i not in out: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("土台", len(L), "外した", dict(why), "残り", len(L) - len(out))
