# 頼み7：鍛える行の「相手：」に、固定試験の一言が（記号・空白・頭の「ねえ」等を取った形で）含まれる／含む行を数え、外す。
# 使い方: python3 洗う_試験の漏れ.py 数える|外す  （外す＝鍛える行7_書き方直し(+_渡す分.jsonl)から当たった行を外して書き直す。外す前の物は 〜_洗う前.json に控え）
import json, os, re, sys, unicodedata, shutil
H = os.path.dirname(os.path.abspath(__file__))
FILL = ["ねえねえ", "ねぇねぇ", "ねえ", "ねぇ", "ねー", "ところで", "あのさ", "あのね", "えっと", "ええと", "ちょっと", "ほら", "そういえば", "てか", "さあ", "ね"]
def norm(s):
    s = unicodedata.normalize("NFKC", s); s = re.sub(r"[^\w]", "", s).replace("_", "")
    for _ in range(3):
        for f in FILL:
            if s.startswith(f) and len(s) > len(f) + 3: s = s[len(f):]; break
    return s
def toi_of(prompt): return prompt.rpartition("相手：")[2]
X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))
TN = {}
for x in X: TN.setdefault(norm(x["toi"]), []).append(x["no"])
def hit(p):
    t = norm(toi_of(p))
    for n, nos in TN.items():
        if len(n) >= 5 and len(t) >= 5 and (n in t or t in n): return nos
    return None
def count(rows, name):
    H_ = [(r, hit(r["prompt"])) for r in rows]; H_ = [(r, h) for r, h in H_ if h]
    print(name, "行", len(rows), "→ 試験の一言を含む／含まれる行", len(H_), "／当たった試験の一言", len({n for _, h in H_ for n in h}), "問分")
    return H_
if __name__ == "__main__":
    files = ["鍛える行5_思い出つき.json", "鍛える行6_キーワードつき.json", "鍛える行7_書き方直し.json"]
    R = {f: count(json.load(open(os.path.join(H, f), encoding="utf-8")), f) for f in files}
    print("試験の問い（146種類・個性10問は3人分の同じ一言なので166問＝146種類の一言）／正規化後の長さ5字未満で見ない物:", sum(1 for n in TN if len(n) < 5))
    for r, h in R["鍛える行7_書き方直し.json"][:12]: print(" ", h, "|", toi_of(r["prompt"]))
    if len(sys.argv) > 1 and sys.argv[1] == "外す":
        src = os.path.join(H, "鍛える行7_書き方直し.json"); shutil.copy(src, os.path.join(H, "鍛える行7_書き方直し_洗う前.json"))
        rows = json.load(open(src, encoding="utf-8")); keep = [r for r in rows if not hit(r["prompt"])]
        json.dump(keep, open(src, "w", encoding="utf-8"), ensure_ascii=False)
        with open(os.path.join(H, "鍛える行7_書き方直し_渡す分.jsonl"), "w", encoding="utf-8") as f:
            for r in keep: f.write(json.dumps({"original_prompt": r["prompt"], "original_completion": r["completion"]}, ensure_ascii=False) + "\n")
        print("外した行", len(rows) - len(keep), "→ 残り", len(keep))
        count(keep, "洗った後の行7")
