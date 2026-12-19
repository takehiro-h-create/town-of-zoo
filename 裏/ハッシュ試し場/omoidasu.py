# 「あ、思い出した！」の部品（作者 12/18 13:57『11秒かかっても逆手に取る。雑談してから、思い出したと答えても良い』）
# 1回目の返事は今の速い探し方で出す。その裏で：今の探し方で日記を上位 N 日に絞る → 大きいAI(Gemini)がその中から一番関係する日を1つ選ぶ。
# 選んだ日が1回目に使った思い出と違えば、その日の思い出を返す（係がそれで2回目の返事を作る）。同じなら None（2回目は言わない）。
# 測り（12/18 正解の日記が上位1件 試験105/人24）：今の村 79/16 → 絞る10日→Gemini 3.8 Flash 90/20。
import os, re, json, time, subprocess, urllib.request
import omoide, omoide_emb

N = int(os.environ.get("OMOIDASU_N", "10"))
MODEL = os.environ.get("OMOIDASU_MODEL", "gemini-3.8-flash")
WATASU = os.environ.get("OMOIDASU_WATASU", "nikki")      # nikki＝その日の日記全文／fuda＝その日の切れ端の札
THINK = os.environ.get("OMOIDASU_THINK", "")             # ""＝既定／"0"＝考えない／"low"
MATSU = float(os.environ.get("OMOIDASU_MATSU", "25"))     # これより遅ければあきらめる（秒）
_KEY = []

def _key():
    if not _KEY: _KEY.append(subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "gemini-api", "-w"], capture_output=True, text=True).stdout.strip())
    return _KEY[0]

def _fuda():
    p = os.path.join(omoide.DATA, "思い出_札.json")
    return json.load(open(p, encoding="utf-8"))["札"] if os.path.exists(p) else {}

def _hi(mura, kyou):
    """出来事（日記1日分＝ev）ごとに、その日の思い出をまとめる（今日より後の日は入れない）。"""
    hi = {}
    for m in omoide._D[mura]["omoide"]:
        if m["date"] <= kyou: hi.setdefault(m["ev"], []).append(m)
    return hi

def _ask(p):
    gc = {"temperature": 0}
    if THINK == "0": gc["thinkingConfig"] = {"thinkingBudget": 0}
    elif THINK: gc["thinkingConfig"] = {"thinkingLevel": THINK}
    body = json.dumps({"contents": [{"parts": [{"text": p}]}], "generationConfig": gc}).encode()
    r = urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s" % (MODEL, _key()), body, {"Content-Type": "application/json"}), timeout=MATSU)
    return json.load(r)["candidates"][0]["content"]["parts"][0]["text"]

def erabu(emb, mura, hitokoto, kyou, mae_fid=()):
    """戻り：dict(mem=[その日の思い出…], jikan=秒, ev=日記) か None（同じ日／選べない／遅すぎ／失敗）。"""
    t0 = time.time()
    hi = _hi(mura, kyou)
    R = omoide_emb.erabu_emb(emb, mura, hitokoto, kyou, k=60)
    ev_of = {m["fid"]: m["ev"] for ms in hi.values() for m in ms}
    c = []
    for r in R:
        ev = ev_of.get(r["fid"])
        if ev and ev not in c: c.append(ev)
        if len(c) >= N: break
    if not c: return None
    # 12/18 14:1x 直し：日を選ぶだけだと、その日の関係ない文（駐輪場・黒板を叩いた先生）まで村人に渡り、そっちを言ってしまった。→ 日と文を1つずつ選ばせ、その1文だけ渡す
    ls = {ev: sorted(hi[ev], key=lambda m: m["fid"]) for ev in c}
    kaku = "\n".join("%d) %s" % (j + 1, " ".join("[%d-%d] %s" % (j + 1, k + 1, m["text"]) for k, m in enumerate(ls[ev]))) for j, ev in enumerate(c))
    p = ("下はユイ（中学2年）の日記の一部を文ごとに番号を付けた物です。ユイが村人に言った一言に一番関係する文を1つ選び、[日-文] の番号だけ答えてください（例 3-2）。関係する文が無ければ 0 と答えてください。\n"
         "一言：%s\n\n%s" % (hitokoto, kaku))
    try: a = _ask(p)
    except Exception as e: return None
    n = re.search(r"(\d+)\s*-\s*(\d+)", a)
    if not n or not 0 < int(n.group(1)) <= len(c): return None
    ev = c[int(n.group(1)) - 1]
    if not 0 < int(n.group(2)) <= len(ls[ev]): return None
    if any(m["fid"] in set(mae_fid) for m in ls[ev]): return None      # 1回目と同じ日＝もう言った
    mem = [ls[ev][int(n.group(2)) - 1]]
    return dict(mem=mem, jikan=round(time.time() - t0, 2), ev=ev)
