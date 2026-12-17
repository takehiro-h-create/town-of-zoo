#!/usr/bin/env python3
"""絵の型（Gemini の絵の型）を呼んで絵を1枚作る道具。画面の役・2026-12-16。
使い方: python3 絵を作る.py 出す名前 "頼みの文" [--e 入れる絵…] [--hi 1:1]
鍵は Mac の鍵束からこの中でだけ読む（表示しない・書き残さない）。
呼んだ回数と使った量は 絵/元/呼んだ記録.jsonl に1行ずつ足す（鍵は書かない）。"""
import sys, os, json, base64, subprocess, time, io, urllib.request, urllib.error, argparse
from PIL import Image

KOKO = os.path.dirname(os.path.abspath(__file__))
MOTO = os.path.join(KOKO, "..", "絵", "元")
KATA = os.environ.get("E_NO_KATA", "gemini-3.1-flash-image")

def kagi():
    r = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"],
                       capture_output=True, text=True, timeout=20)
    if r.returncode != 0 or not r.stdout.strip():
        sys.exit("止め：鍵束から鍵を読めなかった（security の戻り %d）" % r.returncode)
    return r.stdout.strip()

def e_wo_tsumeru(michi, saidai=1536):
    im = Image.open(michi).convert("RGB")
    im.thumbnail((saidai, saidai))
    b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    return base64.b64encode(b.getvalue()).decode()

def yobu(namae, bun, e=(), hi="1:1", kata=None, okisa=None):
    kata = kata or KATA
    parts = [{"inlineData": {"mimeType": "image/jpeg", "data": e_wo_tsumeru(m)}} for m in e]
    parts.append({"text": bun})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": hi}}}
    if okisa: body["generationConfig"]["imageConfig"]["imageSize"] = okisa
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % kata,
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": kagi()})
    t0 = time.time(); kiroku = {"toki": time.strftime("%Y-%m-%d %H:%M:%S"), "namae": namae, "kata": kata, "ireta_e": len(e)}
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            d = json.load(r)
    except urllib.error.HTTPError as x:
        kiroku.update(kekka="失敗", http=x.code, byou=round(time.time() - t0, 1))
        _nokosu(kiroku)
        sys.exit("失敗 HTTP %d: %s" % (x.code, x.read().decode("utf-8", "replace")[:800]))
    kiroku["byou"] = round(time.time() - t0, 1)
    kiroku["ryou"] = d.get("usageMetadata", {})
    out = None
    for c in d.get("candidates", []):
        for p in (c.get("content") or {}).get("parts", []):
            if "inlineData" in p:
                raw = base64.b64decode(p["inlineData"]["data"])
                out = os.path.join(MOTO, namae + ".png")
                Image.open(io.BytesIO(raw)).save(out)
    kiroku["kekka"] = "できた" if out else "絵が返らなかった"
    _nokosu(kiroku)
    if not out:
        sys.exit("絵が返らなかった: " + json.dumps(d, ensure_ascii=False)[:800])
    print("できた", out, kiroku["byou"], "秒")
    return out

def _nokosu(k):
    os.makedirs(MOTO, exist_ok=True)
    with open(os.path.join(MOTO, "呼んだ記録.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(k, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("namae"); a.add_argument("bun")
    a.add_argument("--e", nargs="*", default=[]); a.add_argument("--hi", default="1:1"); a.add_argument("--okisa", default=None)
    v = a.parse_args()
    yobu(v.namae, v.bun, v.e, v.hi, okisa=v.okisa)
