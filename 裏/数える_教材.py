# 頼み11-2：鍛える行7_送る分（実験6を鍛えた10,300行）の思い出つきの行の中身を数える（厳密でなく語の重なり）。
import json, re, os, collections
import omoide, omoide_kw as K, omoide_fmt as F
H = os.path.dirname(os.path.abspath(__file__)); bg = omoide._bg
rows7 = {r["prompt"]: r for r in json.load(open(os.path.join(H, "鍛える行7_書き方直し.json"), encoding="utf-8"))}
send = [json.loads(l) for l in open(os.path.join(H, "鍛える行7_送る分_1216.jsonl"), encoding="utf-8")]
M = K._memory(); G = F._groups(); bytext = {m["text"]: m for m in M.values()}
def gid(fid): g = G.get(fid); return g["id"] if g else fid
txt2gid = {}
for g in G.values(): txt2gid[g["text"]] = g["id"]
def rel(a, b, th=1):      # 語の重なり：ひらがなだけの2字を除いた2文字の組が th 個以上かぶる
    return len(bg(a) & bg(b)) >= th
C = collections.Counter(); per = collections.Counter(); pos = collections.Counter(); relmix = collections.Counter(); notuse = collections.Counter(); sel = 0
for s in send:
    p = s["original_prompt"]; comp = s["original_completion"]; r = rows7.get(p)
    head, _, toi = p.rpartition("\n相手：")
    lines = re.findall(r"^- \d{4}-\d\d-\d\d (.+)$", head, flags=re.M)
    shu = r["shu"] if r else "?"
    C["行"] += 1; C["shu:" + shu] += 1
    if not lines: C["思い出0行"] += 1; continue
    n = len(lines); per[n] += 1
    # ① 返事に使われている行：返事と各行の重なり（最大の行・重なり2組以上）
    sc = [len(bg(l) & bg(comp)) for l in lines]; used = max(range(n), key=lambda i: sc[i]) if max(sc) >= 2 else None
    # 正解の行（kanren/toi の元の思い出）の位置も数える
    gold = (r or {}).get("omoide"); gg = None
    if gold and gold in bytext: gg = gid(bytext[gold]["fid"])
    gpos = None
    if gg:
        for i, l in enumerate(lines):
            if txt2gid.get(l) == gg or (gold and l == gold): gpos = i; break
    if used is None: pos["どれも使わない"] += 1
    else: pos["%d行目(重なり最大)" % (used + 1)] += 1
    if gpos is not None and n >= 2: pos["正解の行が%d行目(%d行中)" % (gpos + 1, n)] += 1
    # ② 関係：一言(相手)との重なり／キーワードとの重なりで、各行が一言に関係するか
    kwl = re.search(r"^キーワード：(.+)$", head, flags=re.M); kws = kwl.group(1).split("、") if kwl else []
    rl = [rel(l, toi) or any(w in l for w in kws) for l in lines] if toi.strip() else [None] * n
    if toi.strip():
        if n >= 2: relmix["3行とも一言に関係" if all(rl) and n == 3 else ("全部関係(%d行)" % n) if all(rl) else "関係ない行が混ざる" if any(rl) else "どの行も一言に関係なし"] += 1
    else: C["出迎え(一言なし)"] += 1
    # ③ 思い出はあるが使わず普通に返す
    if used is None: notuse["shu:" + shu] += 1
    # 選ぶ練習：2行以上で、使われた行が1つに決まる
    if n >= 2 and used is not None and (gpos is None or used == gpos): sel += 1
print("行", C["行"], "／思い出0行", C["思い出0行"], "／出迎え(一言なし)", C["出迎え(一言なし)"], "／行の種類", {k[4:]: v for k, v in C.items() if k.startswith("shu:")})
print("思い出の行数ごとの行", dict(per))
print("① 返事に使われた行", dict(pos))
print("② 一言との関係", dict(relmix))
print("③ 思い出はあるが使わない行の種類", dict(notuse))
print("選ぶ練習(2行以上で、使われた行が1つに決まる・正解の行と一致)", sel)
