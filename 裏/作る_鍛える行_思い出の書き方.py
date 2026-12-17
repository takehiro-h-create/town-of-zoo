# 鍛える行7：鍛える行6（キーワードつき・新しい表）の入力の思い出の行を、頼み6の書き方にして作り直す（作るだけ。Adaption へは渡さない）。
#  ・同じ出来事の行は1行に／村人は名前のまま（猫・アオ→アオちゃん）／年月日は、その行の「今日」から数えた言い方に。
#  ・返事(completion)の中の「2024年」のような年つきの日付も、同じ決まり(omoide_fmt.iikae)で直す。
# 使い方: python3 作る_鍛える行_思い出の書き方.py [--src 鍛える行6_キーワードつき.json] [--out 鍛える行7_書き方直し]
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import json, os, re, argparse, collections
import omoide_kw as K, omoide_fmt as F
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--src", default="鍛える行6_キーワードつき.json"); ap.add_argument("--out", default="鍛える行7_書き方直し"); a = ap.parse_args()
T0 = K.load(); M = K._memory(); bytext = {m["text"]: m for m in M.values()}
import random, datetime
rnd = random.Random(7); rows = json.load(open(os.path.join(H, a.src), encoding="utf-8")); out = []; ncomp = 0; collapsed = 0; before = after = shifted = 0
for r in rows:
    day = re.search(r"今日：(\S+)", r["prompt"]).group(1); mura = re.search(r"村人：(\S+)", r["prompt"]).group(1)
    head, _, toi = r["prompt"].rpartition("\n相手：")
    pre, sep, mem = head.partition("\n思い出（ユイが前に話した事）：\n")
    if sep:
        L = [dict(fid=bytext[t]["fid"], date=d, text=t) for d, t in re.findall(r"^- (\d{4}-\d\d-\d\d) (.+)$", mem, flags=re.M) if t in bytext]
        src = L; new = F.line_list(src, mura, day); collapsed += len(new) < len(L)
        if len(new) < 3:   # まとめで行が減った分は、キーワード表で当たった別の出来事で埋める（元の行は先頭のまま）
            src = L + [dict(fid=m["fid"], date=m["date"], text=m["text"]) for m in K.erabu_kw(T0, toi, day, k=12, hi_de_shiboru=False)]
            new = F.line_list(src, mura, day)[:3]
        # 「ユイが前に話した事」なので、今日は一番新しい思い出の日付より後に（先なら、その日付の1〜7日後へ動かし、日付の言いかえをやり直す）
        mx = max(m["date"] for m in new); before += mx > day
        if mx > day:
            day = (datetime.date.fromisoformat(mx) + datetime.timedelta(days=rnd.randint(1, 7))).isoformat(); shifted += 1
            new = F.line_list(src, mura, day)[:3]
        after += max(m["date"] for m in new) > day
        pre = re.sub(r"今日：\S+", "今日：" + day, pre)
        head = pre + sep + "".join("- %s %s\n" % (m["date"], m["text"]) for m in new).rstrip("\n")
        n = len(new)
    else: n = 0
    comp = F.iikae(r["completion"], day); ncomp += comp != r["completion"]
    out.append(dict(r, prompt=head + "\n相手：" + toi, completion=comp, n_omoide=n))
json.dump(out, open(os.path.join(H, a.out + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
with open(os.path.join(H, a.out + "_渡す分.jsonl"), "w", encoding="utf-8") as f:
    for r in out: f.write(json.dumps({"original_prompt": r["prompt"], "original_completion": r["completion"]}, ensure_ascii=False) + "\n")
X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")); P = "\n".join(r["prompt"] + "\n" for r in out); allp = P + "\n".join(r["completion"] for r in out)
print("行", len(out), "／キーワード行つき", sum(1 for r in out if "\nキーワード：" in r["prompt"]), "／思い出行数", dict(collections.Counter(r["n_omoide"] for r in out)), "／まとめで行が減った行", collapsed, "／返事を直した行", ncomp)
print("固定試験の一言が入力に入っている数:", sum(1 for x in X if ("相手：" + x["toi"] + "\n") in P))
print("本名など:", {w: allp.count(w) for w in basho.honmyou()}, "／決まりの形:", basho.re_kazu(allp))
print("入力の『2024年』:", P.count("2024年"), "／入力の『猫』:", P.count("猫"), "／返事の『2024年』:", "\n".join(r["completion"] for r in out).count("2024年"))
print("今日より先の思い出の行を持つ行: 直す前", before, "→ 直した後", after, "／今日を動かした行", shifted)
print("あなた を含む行:", sum("あなた" in r["prompt"].split("相手：")[0] for r in out), "（0のはず）")
