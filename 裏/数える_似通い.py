# 頼み26：作者18:48の見立て「似通い過ぎ・曖昧」を実験10の教材（鍛える行9_送る分.jsonl）で数える。
import json, re, collections
L = [json.loads(l) for l in open("鍛える行9_送る分.jsonl", encoding="utf-8")]
ai = lambda r: r["original_prompt"].split("相手：")[-1].strip(); ko = lambda r: r["original_completion"].strip()
mu = lambda r: (re.search(r"村人：(\S+)", r["original_prompt"]) or [None, "?"])[1]
mem = lambda r: re.findall(r"\n- (.+)", r["original_prompt"])
bg = lambda t: {t[k:k+2] for k in range(len(t)-1)}
J = lambda a, b: len(a & b) / max(1, len(a | b))
N = len(L); print("行", N)
# 1a 一言がほぼ同じ（2字組の重なり0.8以上）
B = [bg(ai(r)) for r in L]; idx = collections.defaultdict(set)
for i, b in enumerate(B):
    for g in b: idx[g].add(i)
pair = 0; inv = set(); diff = 0
for i, b in enumerate(B):
    c = collections.Counter(j for g in b for j in idx[g] if j > i)
    for j, n in c.items():
        if n / max(1, len(b | B[j])) >= 0.8:
            pair += 1; inv |= {i, j}
            if J(bg(ko(L[i])), bg(ko(L[j]))) < 0.3: diff += 1
print("1a 一言ほぼ同じ組", pair, "関わる行", len(inv), "割合 %.1f%%" % (100*len(inv)/N))
print("2a そのうち返事が食い違う組(返事の重なり0.3未満)", diff)
K = collections.Counter(ko(r) for r in L); print("1b 返事が全く同じ行", sum(v for v in K.values() if v > 1))
H = collections.Counter(re.split(r"[。、！？]", ko(r))[0][:6] for r in L); print("1b 書き出し上位10", H.most_common(10))
T = collections.Counter(w for r in L for w in set(re.findall(r"クリスマス|誕生日|ラーメン|クレープ|レン君|ミホ|部活|吹奏楽|テスト|こたつ|お母さん|お父さん|カナ先輩|雪|夏祭り|花見|お正月", ai(r)+ko(r))))
print("1c 話題(行に出る語) 上位", [(w, "%.0f%%" % (100*v/N)) for w, v in T.most_common(8)])
print("1d 3頭", collections.Counter(mu(r) for r in L))
TOK = lambda t: set(re.findall(r"[一-龥]{2,}|[ァ-ヴー]{2,}|\d+", t))
nm = [r for r in L if mem(r)]; nokan = [r for r in nm if not (TOK(ko(r)) & set().union(*[TOK(m) for m in mem(r)]))]
print("2b 思い出つき", len(nm), "そのどれとも語が重ならない返事", len(nokan))
print("2c 一言が4字以下", sum(len(ai(r)) <= 4 for r in L), "例", [ai(r) for r in L if len(ai(r)) <= 4][:8])
sm = sd = same_in = same_in_diff = 0; ex = None
for i, b in enumerate(B):
    c = collections.Counter(j for g in b for j in idx[g] if j > i)
    for j, n in c.items():
        if n / max(1, len(b | B[j])) < 0.8: continue
        if mu(L[i]) != mu(L[j]): sd += 1; continue
        sm += 1
        if mem(L[i]) == mem(L[j]):
            same_in += 1
            if J(bg(ko(L[i])), bg(ko(L[j]))) < 0.3: same_in_diff += 1; ex = ex or (ai(L[i]), ko(L[i]), ko(L[j]))
print("内訳 別の村人どうし", sd, "同じ村人どうし", sm, "うち思い出3行も同じ", same_in, "そのうち返事が食い違う", same_in_diff, "例", ex)
print("一言の種類", len(set(ai(r) for r in L)))
