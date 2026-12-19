#!/usr/bin/env python3
"""声の係：村の画面から声（WAV）を受け取り、AmiVoice で文字にして返す、手元の小さい係。画面の役・2026-12-16。
鍵を持つのはこの係だけ（キーチェーンの service「arepita-amivoice」をこの中でだけ読む。表示しない・書き残さない・画面へ渡さない）。
村の画面もこの係が配る（http://127.0.0.1:8781/ ＝ マイクが使える開き方）。配るのは 村.html と 絵/ だけ（絵/元/ は配らない）。

  python3 道具/声の係.py            127.0.0.1:8781 で待つ（このMacの中からだけ届く）
  KOE_PORT=8799 KOE_NISE=こんにちは python3 道具/声の係.py     試験用：AmiVoice を呼ばず、決まった字を返す

口：GET /genki（生きているか）／POST /koe（体＝WAV。返り {"ok":true,"moji":"…"}）
声は AmiVoice の「ログを残さない口（nolog）」へ送る。帳面（道具/声の帳面.jsonl）には 時刻・長さ・字数だけ書く（声も字も残さない）。"""
import os, sys, json, time, subprocess, uuid, mimetypes, urllib.request, urllib.error, urllib.parse, base64, re
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

DOUGU = os.path.dirname(os.path.abspath(__file__)); KOKO = os.path.dirname(DOUGU)
PORT = int(os.environ.get("KOE_PORT", "8781")); NISE = os.environ.get("KOE_NISE", "")
AMI = "https://acp-api.amivoice.com/v1/nolog/recognize"
URA = os.environ.get("KOE_URA", "http://127.0.0.1:8780")   # 裏の係（返事を作る小さいAI）。画面はここへ直に呼ばず、この係が取り次ぐ
KAKANAI = os.environ.get("KOE_KAKANAI") == "1"   # 確かめ・録画用（8784）：図鑑と問いを書かない（裏も書き込まない係 8782 につなぐ）
URA_MATSU = float(os.environ.get("KOE_URA_MATSU", "45"))  # 裏の返事を待つ秒（初めの1回は読み込みで長い）
NAMAE = "アオちゃん あおちゃん|タイガー たいがー|ゼブラ ぜぶら"          # 村人の名前を聞き取りやすくする（「書き方 読み方」。足す時は | でつなぐ）
SAIDAI = 2_500_000                      # 受け取る声の上限（16kHzで約75秒）
YURUSU = ("null", "http://127.0.0.1:%d" % PORT, "http://localhost:%d" % PORT)   # 声を受け取る相手：file で開いた村／この係が配った村
YURUSU += tuple(o for o in os.environ.get("KOE_YURUSU_TSUIKA", "").split() if o.startswith("https://"))   # 録画用だけ：tailnetの口（12/17 携帯撮影）。既定は空＝本物の係は変わらない
_kagi = None
def kagi():
    global _kagi
    if _kagi is None:
        r = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "arepita-amivoice", "-w"], capture_output=True, text=True, timeout=20)
        if r.returncode != 0 or not r.stdout.strip(): raise RuntimeError("鍵束から鍵を読めなかった")
        _kagi = r.stdout.strip()
    return _kagi

def moji_ni_suru(wav):
    if NISE: return NISE
    b = uuid.uuid4().hex; nl = b"\r\n"
    def ran(na, v): return b"--" + b.encode() + nl + ('Content-Disposition: form-data; name="%s"' % na).encode() + nl + nl + v + nl
    body = ran("u", kagi().encode()) + ran("d", ("grammarFileNames=-a-general profileWords=" + urllib.parse.quote(NAMAE)).encode()) + \
        b"--" + b.encode() + nl + b'Content-Disposition: form-data; name="a"; filename="koe.wav"' + nl + b"Content-Type: application/octet-stream" + nl + nl + wav + nl + b"--" + b.encode() + b"--" + nl
    req = urllib.request.Request(AMI, data=body, headers={"Content-Type": "multipart/form-data; boundary=" + b})
    with urllib.request.urlopen(req, timeout=30) as r: d = json.load(r)
    if d.get("code"): raise RuntimeError("AmiVoice の断り: %s %s" % (d.get("code"), d.get("message")))
    return (d.get("text") or "").strip()

# ---- 裏の返事を、画面が読む1つの形にそろえる（裏の名前のゆれを吸う。裏のメモに形が書かれたら、ここだけ合わせる）----
def _hitotsu(d, *na):
    for n in na:
        if d.get(n): return d[n]
    return None
def sorou_demukae(d):
    """→ {"ok":true, "mura":"", "ji":"おかえり、…", "moto":"atarashii|gyoji|chikai|nashi"}（裏は henji・omoide・moto を返す。画面には一言と、元の種類だけ渡す）"""
    return {"ok": True, "mura": str(_hitotsu(d, "mura", "murabito", "dare") or "")[:20], "ji": str(_hitotsu(d, "henji", "demukae", "hitokoto", "kotoba", "text", "ji") or "").strip()[:300], "moto": str(d.get("moto") or "")[:20]}
def _gyou(x, mura=""):
    if isinstance(x, str): return {"mura": mura, "hi": "", "ji": x.strip()[:200]}
    if not isinstance(x, dict): return None
    ji = str(_hitotsu(x, "text", "oboeta", "koto", "ji", "naiyou", "omoide") or "").strip()
    return {"mura": str(_hitotsu(x, "mura", "murabito", "dare") or mura)[:20], "hi": str(_hitotsu(x, "date", "hi", "kyou", "hizuke") or "")[:10], "ji": ji[:200]} if ji else None
def _narabi(v):
    if isinstance(v, dict):                          # 村人ごとに分かれた形 {"アオちゃん":[…]} も受ける
        return [g for mura, lst in v.items() if isinstance(lst, list) for g in (_gyou(x, mura) for x in lst) if g]
    return [g for g in (_gyou(x) for x in (v or [])) if g] if isinstance(v, list) else []
def sorou_seiri(d):
    """→ {"ok":true, "atarashii":[{"mura","hi","ji"}…]（今回新しく覚えた事）, "ichiran":[…]（帳面の全部。裏が返さなければ空）}"""
    return {"ok": True, "atarashii": _narabi(_hitotsu(d, "tsuika", "atarashii", "oboeta", "shinki", "new", "tashita"))[:20], "ichiran": _narabi(_hitotsu(d, "ichiran", "choumen", "zenbu", "all"))[:300]}

# ---- 問いを作る台（作者が声で作る試験の問い）。出来た物は 裏/人の問い_1216.json。書くのはこの係だけ ----
TOI_CARD = os.path.join(KOKO, "問いのカード.json")
TOI_SAKI = os.environ.get("KOE_TOI_SAKI") or os.path.join(KOKO, "..", "裏", "人の問い_1216.json")
TOI_HIKAE = os.environ.get("KOE_TOI_HIKAE") or os.path.join(KOKO, "道具", "問いの帳面.jsonl")   # 書くたびの控え（書き直す前の物も残る）
def _toi_cards(): return json.load(open(TOI_CARD, encoding="utf-8"))["件"]
def _toi_ken():
    try: return json.load(open(TOI_SAKI, encoding="utf-8")).get("件", [])
    except Exception: return []
def toi_yomu(): return {"ok": True, "cards": _toi_cards(), "kotae": _toi_ken()}
def toi_kaku(ban, hitokoto, tobasu):
    if KAKANAI: raise ValueError("確かめ用の係では問いを書きません")
    c = [x for x in _toi_cards() if x["ban"] == ban][0]; hitokoto = "" if tobasu else hitokoto.strip()[:200]
    if not tobasu and not hitokoto: raise ValueError("一言が空")
    g = {"ban": ban, "mura": c["mura"], "hitokoto": hitokoto, "fid": c["fid"], "shurui": c["shurui"], "shurui_na": c["shurui_na"], "card": c["bun"], "toki": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if c.get("kata"): g["kata"] = c["kata"]; g["kata_na"] = c.get("kata_na", "")          # a＝言い直した事（fid＝新しい方が正解）／i＝別の出来事
    if c.get("mae"): g["mae_fid"] = c["mae"]["fid"]                                         # 言い直す前の古い話（これを答えたら不正解）
    if c.get("nita"): g["nita_fid"] = c["nita"]["fid"]                                      # まぎらわしい別の出来事（これを答えたら不正解）
    if tobasu: g["tobashita"] = True
    ken = sorted([k for k in _toi_ken() if k.get("ban") != ban] + [g], key=lambda k: k["ban"])
    out = {"説明": "人が自分の言葉で作った試験の問い（問いを作る台＝置き場/画面/問いを作る.html で、声→字）。最終の評価に使う。調整には使わない。tobashita＝飛ばしたカード（一言は空）。fid＝正解にする思い出の id（帳面に無い事を聞く問いは null）。mae_fid＝言い直す前の古い話・nita_fid＝まぎらわしい別の出来事（どちらも、これを答えたら不正解）。", "件": ken}
    with open(TOI_HIKAE, "a", encoding="utf-8") as f: f.write(json.dumps(g, ensure_ascii=False) + "\n")
    tmp = TOI_SAKI + ".kakikake"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(out, f, ensure_ascii=False, indent=1)
    os.replace(tmp, TOI_SAKI)
    return {"ok": True, "kazu": len(ken)}

# ---- 村人をむかえる（写真 → 村人の絵 1枚）。写真は絵の型（Gemini）にだけ送る。見本はアオちゃんの写真4枚（作者が絵の型へ渡して良いと決めた物）----
MIHON = os.environ.get("KOE_MIHON") or os.path.join(KOKO, "絵", "見本")   # 写真→村人の絵の見本（うちの子の写真）を置く所。無ければ見本なし
MIHON_HAZUSU = {"アオちゃん_2.jpg"}     # 近くから撮った写真：2回とも毛にまだら模様が出た（14:00・14:01）。見本からは外す（引いて落とせば使える）
MUKAE_MATSU = float(os.environ.get("KOE_MUKAE_MATSU", "40"))     # これより遅ければ、画面は用意の絵に切り替える
MUKAE_SAIDAI = 15_000_000
MUKAE_NISE = os.environ.get("KOE_MUKAE_NISE", "")               # 試験用：ok／dame／osoi（絵の型を呼ばない）
def mihon_ichiran():
    try: return sorted(f for f in os.listdir(MIHON) if f.lower().endswith((".jpg", ".jpeg", ".png")) and not f.startswith(".") and f not in MIHON_HAZUSU)
    except Exception: return []
def mihon_moto(na):
    if na.isdigit() and int(na) < len(mihon_ichiran()): na = mihon_ichiran()[int(na)]
    if na not in mihon_ichiran(): raise ValueError("見本に無い")
    return open(os.path.join(MIHON, na), "rb").read()
def mihon_e(na):
    na = urllib.parse.unquote(na)
    if na not in mihon_ichiran(): return None
    from PIL import Image, ImageOps
    import io
    im = ImageOps.exif_transpose(Image.open(os.path.join(MIHON, na))).convert("RGB"); im.thumbnail((900, 900))
    b = io.BytesIO(); im.save(b, "JPEG", quality=85); return b.getvalue()
_tsukuru = None
def mukaeru(shashin):
    """→ {"ok":true,"e":"mukae_….png","byou":秒}／{"ok":false,"wake":…}。待つのは MUKAE_MATSU 秒まで（それより遅い物は、後ろで出来ても使わない）。"""
    global _tsukuru
    import threading
    kekka = {}; t0 = time.time()
    def hataraku():
        global _tsukuru
        try:
            if MUKAE_NISE == "dame": raise RuntimeError("失敗 HTTP 402: 試験用の断り")
            if MUKAE_NISE:
                time.sleep(MUKAE_MATSU + 3 if MUKAE_NISE == "osoi" else 1)
                import shutil; os.makedirs(os.path.join(KOKO, "絵", "mukae"), exist_ok=True)
                na = "mukae_%s.png" % time.strftime("%Y%m%d_%H%M%S"); shutil.copy(os.path.join(KOKO, "絵", "ao_tatsu.png"), os.path.join(KOKO, "絵", "mukae", na))
                kekka.update(e=na, byou=1.0); return
            if _tsukuru is None:
                import importlib.util
                sp = importlib.util.spec_from_file_location("shashin_kara", os.path.join(KOKO, "道具", "写真から村人.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); _tsukuru = m.tsukuru
            kekka.update(_tsukuru(shashin))
        except BaseException as x: kekka["ayamari"] = str(x)
    th = threading.Thread(target=hataraku, daemon=True); th.start(); th.join(MUKAE_MATSU)
    byou = round(time.time() - t0, 1)
    if th.is_alive():
        choumen(ok=False, mukae=True, byou=byou, wake="遅い"); return {"ok": False, "wake": "絵の型が遅い（%d秒）" % MUKAE_MATSU, "byou": byou}
    if "ayamari" in kekka:
        a = kekka["ayamari"]; k = re.search(r"HTTP (\d+)", a)
        wake = ("絵の型の残高が無い" if k and k.group(1) == "402" else "絵の型の断り（HTTP %s）" % k.group(1)) if k else "絵が作れなかった"
        choumen(ok=False, mukae=True, byou=byou, wake=wake); return {"ok": False, "wake": wake, "byou": byou}
    choumen(ok=True, mukae=True, byou=byou, kata_byou=kekka.get("byou"), nise=bool(MUKAE_NISE))
    return {"ok": True, "e": kekka["e"], "byou": byou}

# ---- 図鑑：1頭1つの小さいファイル（図鑑/<id>.json）。無ければ初めの形を返す。写真は 絵/zukan/ に縮めて置く（このMacの中だけで配る）----
ZUKAN_BA = os.environ.get("KOE_ZUKAN") or os.path.join(KOKO, "図鑑")
ZUKAN_JUN = ["ao", "tiger", "zebra"]
ZUKAN_HAJIME = {
    "ao":    {"id": "ao", "no": 1, "namae": "アオちゃん", "shurui": "ねこ", "e": "絵/ao_tatsu.png", "shashin": "絵/zukan/ao_shashin.jpg", "kita_hi": "2026-12-16", "tokuchou": "よくあくびをする"},
    "tiger": {"id": "tiger", "no": 2, "namae": "タイガー", "shurui": "トラ", "e": "絵/tiger_tatsu.png", "shashin": "絵/zukan/tiger_shashin.jpg", "kita_hi": "2026-12-16", "tokuchou": "やさしい、みんなのお姉さん"},
    "zebra": {"id": "zebra", "no": 3, "namae": "ゼブラ", "shurui": "シマウマ", "e": "絵/zebra_tatsu.png", "shashin": "絵/zukan/zebra_shashin.jpg", "kita_hi": "2026-12-16", "tokuchou": "ちょっといじわる。でも本当はみんなが好き"},
}
def zukan_yomu(i):
    d = dict(ZUKAN_HAJIME.get(i, {"id": i}))
    try: d.update(json.load(open(os.path.join(ZUKAN_BA, i + ".json"), encoding="utf-8")))
    except Exception: pass
    return d
def arubamu_yomu():                                  # 思い出アルバム：裏の 思い出.json を読むだけ（書かない・3頭とも同じ中身なので1頭ぶん）
    p = os.path.join(os.path.dirname(KOKO), "裏", "思い出.json")
    try:
        d = json.load(open(p, encoding="utf-8"))["murabito"]
        o = next(iter(d.values()))["omoide"]
    except Exception as e: return {"ok": False, "wake": "思い出を読めない：%s" % type(e).__name__}
    return {"ok": True, "ken": [{"fid": x.get("fid"), "hi": x.get("date", ""), "ji": x.get("text", ""), "tsuika": bool(x.get("tsuika"))} for x in o]}
def zukan_ichiran(): return [zukan_yomu(i) for i in ZUKAN_JUN]
def zukan_kaku(i, shashin, e, namae, shurui):
    """作れた時だけ書く（用意の絵に切り替えた時は前の図鑑を残す）。写真は縮めて 絵/zukan/ へ。"""
    if KAKANAI: return {**zukan_yomu(i), "kakanai": True}                  # 確かめ用：本物の図鑑は変えない
    from PIL import Image, ImageOps
    import io
    d = zukan_yomu(i); toki = time.strftime("%Y%m%d_%H%M%S")
    os.makedirs(ZUKAN_BA, exist_ok=True); os.makedirs(os.path.join(KOKO, "絵", "zukan"), exist_ok=True)
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(shashin))).convert("RGB"); im.thumbnail((600, 600))
    sna = "絵/zukan/%s_shashin_%s.jpg" % (i, toki); im.save(os.path.join(KOKO, sna), "JPEG", quality=85)
    d.update(e="絵/mukae/" + e, shashin=sna, namae=namae or d.get("namae"), shurui=shurui or d.get("shurui"), kita_hi=time.strftime("%Y-%m-%d"), tsukutta=time.strftime("%Y-%m-%d %H:%M:%S"))
    saki = os.path.join(ZUKAN_BA, i + ".json"); tmp = saki + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, saki)
    return d

SEIRI_MATSU = float(os.environ.get("KOE_SEIRI_MATSU", "150"))
def choumen(**k):
    try:
        with open(os.path.join(DOUGU, "声の帳面.jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps(dict(toki=time.strftime("%Y-%m-%d %H:%M:%S"), **k), ensure_ascii=False) + "\n")
    except Exception: pass

class Kakari(BaseHTTPRequestHandler):
    server_version = "KoeNoKakari"
    def log_message(self, *a): pass
    def _yurusu(self):
        o = self.headers.get("Origin")
        return o is None or o in YURUSU
    def _kaesu(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)): body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        o = self.headers.get("Origin")
        if o in YURUSU: self.send_header("Access-Control-Allow-Origin", o); self.send_header("Vary", "Origin")
        self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self):
        if not self._yurusu(): return self._kaesu(403, {"ok": False, "wake": "ここからは受け取らない"})
        self.send_response(204); self.send_header("Access-Control-Allow-Origin", self.headers.get("Origin") or "null")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS"); self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "600"); self.end_headers()
    def do_GET(self):
        p = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if p == "/genki": return self._kaesu(200, {"ok": True, "nise": bool(NISE), "kakanai": KAKANAI, "ura": URA})
        if p == "/ura":                              # 裏の係が動いているか（画面が聞く）
            try:
                with urllib.request.urlopen(URA + "/genki", timeout=2) as r: return self._kaesu(200, {"ok": True, "ura": json.load(r)})
            except Exception: return self._kaesu(200, {"ok": False})
        if p == "/toi": return self._kaesu(200, toi_yomu())
        if p == "/arubamu": return self._kaesu(200, arubamu_yomu())
        if p == "/zukan": return self._kaesu(200, {"ok": True, "ken": zukan_ichiran()})              # 図鑑：1頭1つのファイル（無い子は初めの形）
        if p == "/mukae/mihon": return self._kaesu(200, {"ok": True, "mihon": mihon_ichiran()})        # 村人をむかえる：見本の写真の一覧
        if p.startswith("/mukae/mihon/"):                                                          # 見本の写真（縮めた物）
            b = mihon_e(p.rsplit("/", 1)[1])
            return self._kaesu(200, b, "image/jpeg") if b else self._kaesu(404, {"ok": False, "wake": "無い"})      # 問いを作る台：カード30枚と、もう出来た問い
        if p == "/": self.send_response(302); self.send_header("Location", "/" + urllib.parse.quote("村.html")); self.end_headers(); return
        # 配るのは 村.html などの画面・しぐさの一言.json と 絵/ の中だけ（絵/元/ は配らない）
        michi = os.path.realpath(os.path.join(KOKO, p.lstrip("/"))); e = os.path.realpath(os.path.join(KOKO, "絵")); moto = os.path.join(e, "元")
        ok = michi in (os.path.realpath(os.path.join(KOKO, "村.html")), os.path.realpath(os.path.join(KOKO, "問いを作る.html")), os.path.realpath(os.path.join(KOKO, "村人をむかえる.html")), os.path.realpath(os.path.join(KOKO, "図鑑.html")), os.path.realpath(os.path.join(KOKO, "はじまり.html")), os.path.realpath(os.path.join(KOKO, "道具", "しぐさの一言.json")), os.path.realpath(os.path.join(KOKO, "道具", "道の表.json"))) or (michi.startswith(e + os.sep) and not (michi + os.sep).startswith(moto + os.sep))
        if not ok or not os.path.isfile(michi): return self._kaesu(404, {"ok": False, "wake": "無い"})
        self._kaesu(200, open(michi, "rb").read(), mimetypes.guess_type(michi)[0] or "application/octet-stream")
    def do_POST(self):
        michi = urllib.parse.urlsplit(self.path).path
        if michi not in ("/koe", "/hanasu", "/demukae", "/seiri", "/toi", "/mukae", "/sekenbanashi", "/hanasu_minna", "/fukei", "/omoidasu"): return self._kaesu(404, {"ok": False, "wake": "無い"})
        if not self._yurusu():
            try: self.rfile.read(min(int(self.headers.get("Content-Length") or 0), SAIDAI))   # 送り終わるまで受けてから断る（途中で切ると相手に断りが届かない）
            except Exception: pass
            return self._kaesu(403, {"ok": False, "wake": "ここからは受け取らない"})
        if michi == "/mukae":                        # 村人をむかえる：写真 → 絵の型で立ち姿1枚（遅い・断りは早めに返す＝画面は用意の絵に切り替える）
            n = int(self.headers.get("Content-Length") or 0)
            if n > MUKAE_SAIDAI: return self._kaesu(413, {"ok": False, "wake": "写真が大きすぎる"})
            try:
                d = json.loads(self.rfile.read(n)); namae = str(d.get("namae") or "")[:20]
                if d.get("mihon") is not None: shashin = mihon_moto(str(d["mihon"]))
                else: shashin = base64.b64decode(str(d["shashin"]).split(",", 1)[-1])
                if not shashin: raise ValueError("写真が無い")
            except Exception as x: return self._kaesu(400, {"ok": False, "wake": "写真が読めない（%s）" % type(x).__name__})
            r = mukaeru(shashin)
            if r.get("ok"):
                try: r["zukan"] = zukan_kaku("ao", shashin, r["e"], namae, str(d.get("shurui") or "")[:12])   # 入口で入るのはアオちゃん（頼み7）
                except Exception as x: r["zukan_ayamari"] = type(x).__name__
            else: r["zukan"] = zukan_yomu("ao")
            return self._kaesu(200, r)
        if michi == "/toi":                          # 問いを作る台：1枚ぶんの問いを書き留める
            n = int(self.headers.get("Content-Length") or 0)
            if n > 4000: return self._kaesu(400, {"ok": False, "wake": "長すぎる"})
            try: d = json.loads(self.rfile.read(n)); out = toi_kaku(int(d["ban"]), str(d.get("hitokoto") or ""), bool(d.get("tobasu")))
            except Exception as x: return self._kaesu(400, {"ok": False, "wake": "書けなかった（%s）" % type(x).__name__})
            return self._kaesu(200, out)
        if michi in ("/sekenbanashi", "/hanasu_minna"):   # 村人同士の世間話／「みんな」への一言。裏の返事をそろえて画面へ（言葉は帳面に書かない）
            n = int(self.headers.get("Content-Length") or 0)
            if n > 4000: return self._kaesu(400, {"ok": False, "wake": "長すぎる"})
            try: d = json.loads(self.rfile.read(n) or b"{}"); assert isinstance(d, dict)
            except Exception: return self._kaesu(400, {"ok": False, "wake": "形が違う"})
            if michi == "/sekenbanashi":
                f = d.get("futari") if isinstance(d.get("futari"), list) else []
                okuri = {"futari": [str(x)[:20] for x in f[:2]]}
                if d.get("fukei"): okuri["fukei"] = str(d["fukei"])[:20]
            else:
                okuri = {"hitokoto": str(d.get("hitokoto") or "")[:400]}
                if not okuri["hitokoto"].strip(): return self._kaesu(400, {"ok": False, "wake": "空"})
            t0 = time.time()
            try:
                req = urllib.request.Request(URA + michi, data=json.dumps(okuri, ensure_ascii=False).encode(), headers={"Content-Type": "application/json", "Origin": "http://127.0.0.1:%d" % PORT})
                with urllib.request.urlopen(req, timeout=URA_MATSU) as r: u = json.load(r)
                if not isinstance(u, dict) or u.get("error"): raise RuntimeError("断り")
                L = u.get("kaiwa" if michi == "/sekenbanashi" else "henji")
                gyou = [{"mura": str(x.get("mura") or "")[:20], "kotoba": str(x.get("kotoba") or "").strip()[:200], **({"byou": float(x.get("byou") or 0)} if michi == "/hanasu_minna" else {})}
                        for x in (L if isinstance(L, list) else []) if isinstance(x, dict) and str(x.get("kotoba") or "").strip()][:8]
                if not gyou: raise RuntimeError("中身なし")
                choumen(ok=True, ura=michi, byou=round(time.time() - t0, 2), kazu=len(gyou))
                return self._kaesu(200, {"ok": True, ("kaiwa" if michi == "/sekenbanashi" else "henji"): gyou})
            except Exception as x:
                wake = "裏の係が HTTP %d" % x.code if isinstance(x, urllib.error.HTTPError) else type(x).__name__
                choumen(ok=False, ura=michi, byou=round(time.time() - t0, 2), wake=wake)
                return self._kaesu(502, {"ok": False, "wake": wake})
        if michi in ("/demukae", "/seiri"):          # 出迎えの一言／帳面の整理（新しく覚えた事）。裏の返事の形のゆれは、ここでそろえて画面へ渡す
            n = int(self.headers.get("Content-Length") or 0)
            if n > 2000: return self._kaesu(400, {"ok": False, "wake": "長すぎる"})
            try: okuri = json.loads(self.rfile.read(n) or b"{}"); assert isinstance(okuri, dict)
            except Exception: okuri = {}
            t0 = time.time()
            try:
                okuri = {k: str(okuri[k])[:20] for k in ("mura", "kyou") if okuri.get(k)}       # 裏へ渡すのは村人の名前と日付だけ
                req = urllib.request.Request(URA + michi, data=json.dumps(okuri, ensure_ascii=False).encode(), headers={"Content-Type": "application/json", "Origin": "http://127.0.0.1:%d" % PORT})
                with urllib.request.urlopen(req, timeout=SEIRI_MATSU if michi == "/seiri" else URA_MATSU) as r: d = json.load(r)   # 整理は手元のAIだと40秒台かかる（12/16 実測43秒）
                if not isinstance(d, dict) or d.get("error"): raise RuntimeError("断り")
                out = sorou_demukae(d) if michi == "/demukae" else sorou_seiri(d)
                choumen(ok=True, ura=michi, byou=round(time.time() - t0, 2), kazu=len(out.get("atarashii", [])) if michi == "/seiri" else len(out.get("ji", "")))
                return self._kaesu(200, out)
            except Exception as x:
                wake = "裏の係が HTTP %d" % x.code if isinstance(x, urllib.error.HTTPError) else type(x).__name__
                choumen(ok=False, ura=michi, byou=round(time.time() - t0, 2), wake=wake)
                return self._kaesu(502, {"ok": False, "wake": wake})
        if michi == "/fukei":                        # 風景を替えるか、鍛えた小さいAIに聞く（書き込まない道 8784 だけ。本物の声の係には口が無い＝画面は言葉の一致のまま）
            if not KAKANAI: return self._kaesu(404, {"error": "この声の係には /fukei が無い"})
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 2 or n > 20000: return self._kaesu(400, {"error": "一言が長すぎるか、空"})
            try: okuri = {"hitokoto": str(json.loads(self.rfile.read(n))["hitokoto"])[:400]}
            except Exception: return self._kaesu(400, {"error": "形が違う"})
            try:
                req = urllib.request.Request(URA + "/fukei", data=json.dumps(okuri, ensure_ascii=False).encode(), headers={"Content-Type": "application/json", "Origin": "http://127.0.0.1:%d" % PORT})
                with urllib.request.urlopen(req, timeout=3) as r: kotae = json.load(r)
                return self._kaesu(200, {k: kotae.get(k) for k in ("id", "kotae", "dore", "byou")})
            except Exception as x:
                return self._kaesu(502, {"error": "裏の /fukei に届かない（%s）" % type(x).__name__})
        if michi == "/omoidasu":                     # 作者12/18『あ、思い出した』：1回目の後、大きいAIが選び直した日で2回目（無ければ henji なし）
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 2 or n > 20000: return self._kaesu(400, {"error": "空か長すぎ"})
            try:
                d = json.loads(self.rfile.read(n)); okuri = {"mura": str(d["mura"])[:20], "hitokoto": str(d["hitokoto"])[:400], "mae_fid": [str(x)[:40] for x in (d.get("mae_fid") or [])][:10]}
            except Exception: return self._kaesu(400, {"error": "形が違う"})
            try:
                req = urllib.request.Request(URA + "/omoidasu", data=json.dumps(okuri, ensure_ascii=False).encode(), headers={"Content-Type": "application/json", "Origin": "http://127.0.0.1:%d" % PORT})
                with urllib.request.urlopen(req, timeout=60) as r: kotae = json.load(r)
                return self._kaesu(200, {"henji": (str(kotae.get("henji") or "").strip() or None), "jikan": kotae.get("jikan"), "fid": [o.get("fid") for o in kotae.get("omoide") or []]})
            except Exception as x:
                return self._kaesu(200, {"henji": None, "wake": type(x).__name__})
        if michi == "/hanasu":                       # 一言を裏の係へ取り次ぐ（言葉は帳面に書かない）
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 2 or n > 20000: return self._kaesu(400, {"error": "一言が長すぎるか、空"})
            body = self.rfile.read(n); t0 = time.time()
            try:
                d = json.loads(body); okuri = {"mura": str(d["mura"])[:20], "hitokoto": str(d["hitokoto"])[:400]}
                if d.get("kyou"): okuri["kyou"] = str(d["kyou"])[:10]
            except Exception: return self._kaesu(400, {"error": "形が違う"})
            try:
                req = urllib.request.Request(URA + "/hanasu", data=json.dumps(okuri, ensure_ascii=False).encode(), headers={"Content-Type": "application/json", "Origin": "http://127.0.0.1:%d" % PORT})
                with urllib.request.urlopen(req, timeout=URA_MATSU) as r: kotae = json.load(r)
                henji = str(kotae.get("henji") or "").strip()
                if not henji: raise RuntimeError("返事が空")
                choumen(ok=True, ura=True, byou=round(time.time() - t0, 2), jisuu=len(henji))
                o0 = (kotae.get("omoide") or [{}])[0]          # 話すほど育つ記憶が指した日の思い出が1番なら、その字も渡す（画面が風景に使う）
                hash_omoide = str(o0.get("text") or "")[:200] if o0.get("date") and o0.get("date") in (kotae.get("hash_hi") or []) else ""
                return self._kaesu(200, {"henji": henji, "hash_omoide": hash_omoide})
            except Exception as x:
                wake = "裏の係が HTTP %d" % x.code if isinstance(x, urllib.error.HTTPError) else type(x).__name__
                choumen(ok=False, ura=True, byou=round(time.time() - t0, 2), wake=wake)
                return self._kaesu(502, {"error": "裏の係に届かない・返事が無い（%s）" % wake})
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 44 or n > SAIDAI: return self._kaesu(413, {"ok": False, "wake": "声が長すぎるか、空"})
        wav = self.rfile.read(n); t0 = time.time()
        try:
            moji = moji_ni_suru(wav)
            choumen(ok=True, nagasa=n, byou=round(time.time() - t0, 2), jisuu=len(moji), nise=bool(NISE))
            self._kaesu(200, {"ok": True, "moji": moji})
        except Exception as x:
            wake = str(x)[:200] if not isinstance(x, urllib.error.HTTPError) else "AmiVoice が HTTP %d" % x.code
            choumen(ok=False, nagasa=n, byou=round(time.time() - t0, 2), wake=wake)
            self._kaesu(502, {"ok": False, "wake": wake})

if __name__ == "__main__":
    s = ThreadingHTTPServer(("127.0.0.1", PORT), Kakari)
    print("声の係：http://127.0.0.1:%d/ で待っています%s" % (PORT, "（試験用：決まった字を返す）" if NISE else ""), flush=True)
    try: s.serve_forever()
    except KeyboardInterrupt: pass
