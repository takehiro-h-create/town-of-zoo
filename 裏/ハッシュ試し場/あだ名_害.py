# あだ名を全部覚えた後で、ふつうの試験129問が下がらないか
exec(open("あだ名_連想.py", encoding="utf-8").read().split("\ndef run(lam")[0])
TEp = [(q, want, *prep(q["toi"])) for q, want, fine, X in D]
def t129(R, lam):
    c = collections.Counter()
    for q, want, ids, Z, cs in TEp:
        ids2, s = R.score(ids, Z, cs, lam); o = [ids2[j] for j in np.argsort(-s)]
        c[(q["set"], 1)] += want == o[0]; c[(q["set"], 3)] += want in o[:3]
    return "試験 %d/%d 人 %d/%d" % (c[("試験", 1)], c[("試験", 3)], c[("人", 1)], c[("人", 3)])
for lam in (1, 3):
    R = Rensou(); print("強さ%g 覚える前" % lam, t129(R, lam))
    for d in PA:
        for x in d[:3]: R.learn(*x[1:], x[0], lam, 1)
    print("強さ%g あだ名90を覚えた後" % lam, t129(R, lam))
