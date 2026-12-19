# 村の画面から呼ぶ小さい係。このMacの中だけ（127.0.0.1）。起動: <venv>/bin/python kakari.py [モデルのフォルダ] [ポート]
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import fukei_ate
import re, sys, os, json, datetime, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import omoide, omoide_kw, omoide_fmt, kioku, aizu, sekenbanashi
MURA = ["タイガー", "ゼブラ", "アオちゃん"]
MODEL = sys.argv[1] if len(sys.argv) > 1 else basho.zunou("実験13", "鍛えたAI")   # 既定＝今の村の頭脳（実験13・README「動かし方」）。置き場は TOZ_MODEL_DIR で替えられる。12/16 12:5x 実験6に切り替え（頼み10。実験5に戻すには引数でフォルダを渡し KAKARI_SHIN=0 KAKARI_KWGYOU=0）したAI
SHIN = os.environ.get("KAKARI_SHIN", "1") == "1"   # 頼み6の思い出の書き方（実験6＝1。実験5には0）
KWGYOU = os.environ.get("KAKARI_KWGYOU", "1") == "1"   # 新しい書き方のとき、入力にキーワード行を入れる（実験6）
KEN = int(os.environ.get("KAKARI_K", "3"))    # 入力に足す思い出の件数（3 か 5）
IMI_MODEL = os.environ.get("KAKARI_IMI_MODEL", "Qwen/Qwen3.5-4B")
EMB = os.environ.get("KAKARI_EMB", "1") == "1"   # 12/16 頼み15で既定を1に（どの起こし方でもこの形）。戻す＝KAKARI_EMB=0 で起こす。頼み14：探す所に「意味で探す」(omoide_emb・e5-small)を使う。切り替えはここ1か所。0＝今まで(元のAIの意味で選ぶ部品)
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8780
LOCK = threading.Lock(); S = {}

def _ready():
    """モデル（返事のAIと、選ぶ部品の元のAI）を最初の1回だけ読む。LOCK の中で呼ぶ。"""
    if "m" in S: return
    from mlx_lm import load; S["m"], S["t"] = load(MODEL)
    if FUKEI: _fukei_gen()      # 風景当てのAIも最初に読んでおく（最初の一言で待たせない）
    # 選ぶ部品は「元のAI」（Qwen3.5-4B・鍛える前）で意味を測る。鍛えたAIで測ると数字が下がり「足さない」の閾値も合わなくなる（12/16測定）。
    # 元のAIは約8GBで追加。読めない時は旧い選び方（手がかりだけ）に落ちる。KAKARI_IMI=0 で最初から旧い方。
    S["imi"] = None; S["kw"] = omoide_kw.load()
    if os.environ.get("KAKARI_IMI", "1") == "1":
        try:
            os.environ.setdefault("HF_HUB_OFFLINE", "1")
            im, it = load(IMI_MODEL); S["imi"] = omoide.Imi(im, it, os.path.join(omoide.DATA, "思い出_埋め込み_元.npz"))
        except Exception as e: print("意味で選ぶ部品が使えない→手がかりだけで選ぶ:", str(e)[:100], flush=True)
    S["emb"] = None
    if EMB:
        try:
            import omoide_emb; S["emb"] = omoide_emb.Emb(os.path.join(omoide.DATA, "思い出_埋め込み_e5.npz"))
        except Exception as e: print("意味で探す(e5)が使えない→今までの探し方:", str(e)[:100], flush=True)
    kioku.ON_TSUIKA.append(_tsuika_shita)
    if S.get("imi"): kioku.LOCAL = _ask_local

def _ask_local(p):
    """Gemini が使えない時の整理役＝元のAI（Qwen3.5-4B・Mac内）。JSONを取り出せなければ None。"""
    from mlx_lm import generate
    with LOCK:
        im = S["imi"]; q = im.t.apply_chat_template([{"role": "user", "content": p}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
        a = generate(im.m, im.t, prompt=q, max_tokens=1500, verbose=False)
    i, j = a.find("{"), a.rfind("}")
    try: return json.loads(a[i:j + 1])
    except Exception: return None

def _tsuika_shita():
    """整理の係が思い出を足した後：意味で選ぶ部品の値を足し、キーワード表を読み直す。"""
    if S.get("imi"): S["imi"].refresh()
    if S.get("emb"): S["emb"].refresh()
    S["kw"] = omoide_kw.load()
    if os.environ.get("KAKARI_SEKEN_OMOIDE", "1") == "1" and kioku.SOTO:       # 今日足された思い出を、村人同士の世間話の台本にする（Geminiを別の糸で待つ・返事は止めない）
        try: import sekenbanashi_omoide; sekenbanashi_omoide.ushiro()
        except Exception as e: print("世間話の台本を作れなかった:", e, flush=True)

SAKKI = os.environ.get("KAKARI_SAKKI", "0") == "1"      # 実験13：直前の1往復を『さっき』行で入れる（既定は入れない）
_SAKKI = {}
def sakki_oboeru(mura, yui, henji, now=None):
    if SAKKI: _SAKKI[mura] = (time.time() if now is None else now, yui, henji)
SHIBORU = os.environ.get("KAKARI_SAKKI_SHIBORU", "0") == "1"      # さっき行を、続きの一言（短い聞き返し・前/今は/それ 等）の時だけ・2分に絞る
_KIKI = re.compile(r"^(え[っー]*|へえ*|ふーん|うそ|まじ|マジ|ほんと|本当|ホント|なんで|何で|なぜ|どうして|どういうこと|それで|で|それから|あと|つまり|たとえば|例えば|もっと|ほかには|他には|それだけ|なにそれ|何それ|だから|じゃあ|そうなの|そうなんだ|そうだっけ|そうかな)[にのでは]*[？?！!。…、ー〜]*$")
_TSUZUKI = re.compile(r"前|今は|それ|さっき|違う|ちがう|じゃなくて|そうじゃ|間違|まちが|そっち|あっち|どっち")
def _tsuzuki(t):
    t = (t or "").strip(); return bool(_KIKI.match(t)) or bool(_TSUZUKI.search(t))
def sakki_ireru(mura, pr, now=None, hitokoto=None, zettai=False):
    x = _SAKKI.get(mura) if SAKKI else None
    if SHIBORU and x and not _tsuzuki(hitokoto) and not zettai: return pr
    if not x or (time.time() if now is None else now) - x[0] > (120 if SHIBORU else 300) or "\n相手：" not in pr: return pr
    i = pr.rindex("\n相手："); return pr[:i] + "\nさっき：ユイ『%s』／%s『%s』" % (x[1], mura, x[2]) + pr[i:]

def hanasu(mura, hitokoto, kyou=None):
    kyou = kyou or datetime.date.today().isoformat()
    if mura not in MURA: raise ValueError("村人は %s のどれか" % "/".join(MURA))
    hitokoto = (hitokoto or "").strip()
    if not hitokoto or len(hitokoto) > 200: raise ValueError("一言は1〜200字")
    a0 = aizu.henji(mura, hitokoto)      # 頼み16：風景の合図（戻して・クリスマスにして 等）は思い出を探さず、決まった受け答え
    if a0: return {"henji": a0, "omoide": [], "aizu": True}
    with LOCK:
        _ready(); mem = _sagasu(mura, hitokoto, kyou); a = _iu(mura, hitokoto, kyou, mem)
        sakki_oboeru(mura, hitokoto, a)
    kioku.choumen_tasu(mura, hitokoto, a, kyou)      # 手元の帳面に足す（整理は /seiri で）
    import rensou; rensou.matsu(kyou, hitokoto)      # 12/18 話すほど育つ記憶：整理で思い出が足されたら、この一言をその日に結ぶ
    import rensou, omoide_emb; hh = sorted(d for d, v in rensou.ten(hitokoto).items() if v > omoide_emb.H_MIN)      # 12/18 連想ハッシュが指した日（画面が「思い出した日の風景」を出すのに使う）
    return {"henji": a, "omoide": [{"date": m["date"], "text": m["text"], "fid": m["fid"]} for m in mem], "hash_hi": hh}

OMOIDASHITA = {"タイガー": "あ、思い出したよ！", "ゼブラ": "…あ、思い出した。", "アオちゃん": "あ、思い出した。"}
def omoidasu_iu(mura, hitokoto, mae_fid=(), kyou=None):
    """作者12/18『11秒かかっても逆手に取る』：1回目の返事の後、大きいAIが日記から選び直した日が違えば『あ、思い出した』で2回目を言う。同じ・選べない時は henji なし。"""
    kyou = kyou or datetime.date.today().isoformat()
    if mura not in MURA or not (hitokoto or "").strip() or not S.get("emb"): return {"henji": None}
    import omoidasu, omoide_emb
    if not mae_fid: mae_fid = [x["fid"] for x in omoide_emb.erabu_emb(S["emb"], mura, hitokoto.strip(), kyou, k=KEN)]     # 1回目と同時に頼まれた時は、1回目が使う見込みの思い出を外す
    t0 = time.time(); x = None
    while time.time() - t0 < 30:      # 1回目の返事（さっき）が出るのを待つ（画面は1回目と同時に頼むので）
        x = _SAKKI.get(mura)
        if x and x[1] == hitokoto.strip() and x[0] >= t0 - 60: break
        time.sleep(0.2); x = None
    r = omoidasu.erabu(S["emb"], mura, hitokoto.strip(), kyou, mae_fid, mae_henji=x[2] if x else None)      # 大きいAIを待つ間はLOCKの外（他の村人は話せる）
    if not r: return {"henji": None}
    with LOCK:
        a = r.get("hitokoto")
        if not a or mazari(a, "") or len(a) > 60: a = _iu(mura, hitokoto.strip(), kyou, r["mem"], sakki_zettai=True)      # 大きいAIの一言が無い・英字/簡体字・長すぎる時だけ小さいAIで
        a = OMOIDASHITA[mura] + a      # 14:1x 直し：1回目に何と言ったか（さっき）を必ず入れる。入れないと同じ問いに一から答え直していた
        sakki_oboeru(mura, hitokoto.strip(), a)
    return {"henji": a, "omoide": [{"date": m["date"], "text": m["text"], "fid": m["fid"]} for m in r["mem"]], "jikan": r["jikan"]}

def _sagasu(mura, hitokoto, kyou):
    """思い出を選ぶ（LOCKの中で呼ぶ）。選び方は②'：意味で選ぶ部品（足さない判断つき）が先・足りない分をキーワード表で補う。"""
    ks = KEN * 2 if SHIN else KEN      # 新しい書き方は同じ出来事を1行にまとめるので、多めに選んでから KEN 行に絞る
    if S.get("emb"):
        import omoide_emb; R = omoide_emb.erabu_emb(S["emb"], mura, hitokoto, kyou, k=ks, gate=S["imi"])     # 頼み14：e5の近さ＋2文字の組の点で選び、足さない判断は元のAIで上位3件だけ
    else: R = omoide.erabu_imi(S["imi"], mura, hitokoto, kyou, k=ks) if S["imi"] else []
    if SHIN: return omoide_kw.erabu_shin(S["kw"], R, hitokoto, kyou, mura, k=KEN)
    return omoide_kw.erabu_2dash(S["kw"], R, hitokoto, kyou, k=ks)

KIMARI = {"タイガー": "うーん、うまく言えないな。でも大好きだよ。", "ゼブラ": "べ、別に…言わなくても分かるだろ。", "アオちゃん": "…うまく言えないでしょ。"}
TOMEGI_LOG = os.path.join(os.environ.get("KAKARI_DATA") or os.path.dirname(os.path.abspath(__file__)), "止め木の記録.jsonl")     # 写しで測る時は写しの側へ
_KAN = re.compile(r"[们这说时间对为么欢哦吗呢让话还过见觉爱谢应该而那吧啊呀很您咱啦嘛]")
def mazari(a, pr):
    """返事に英字（入力に元から無い語）か簡体字が混ざっているか。"""
    return bool(_KAN.search(a)) or any(w not in pr for w in re.findall(r"[A-Za-z]+", a))
def kiyomeru(mura, pr, gen):
    """止め木：gen(0)=いつもの言い方、gen(1)=言い直し。混ざれば1回だけ言い直し、まだ混ざれば決まった一言。働いた回は記録に残す。"""
    a = gen(0)
    if not mazari(a, pr): return a
    b = gen(1); c = b if not mazari(b, pr) else KIMARI.get(mura, "…")
    try:
        with open(TOMEGI_LOG, "a", encoding="utf-8") as f: f.write(json.dumps(dict(ts=datetime.datetime.now().isoformat(timespec="seconds"), mura=mura, mae=a, iinaoshi=b, dashita=c), ensure_ascii=False) + "\n")
    except OSError: pass
    return c

FUKEI = os.environ.get("KAKARI_FUKEI", "")      # 風景当ての鍛えたAI（線B4）のありか。空なら言葉の一致だけ
def _fukei_gen():
    if not FUKEI: return None
    if "fm" not in S:
        from mlx_lm import load; S["fm"], S["ft"] = load(FUKEI)
    from mlx_lm import generate
    def g(pr):
        p = S["ft"].apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
        return generate(S["fm"], S["ft"], prompt=p, max_tokens=8, verbose=False)
    return g

def _iu(mura, hitokoto, kyou, mem, sakki_zettai=False):
    """選んだ思い出を入れて、村人の口で1つ言う（LOCKの中で呼ぶ）。"""
    pr = omoide.nyuryoku(mura, hitokoto, kyou, mem=mem)
    if SHIN and KWGYOU: pr = omoide_kw.kw_gyou(pr, S["kw"], hitokoto, kyou)      # 実験6は鍛える行7と同じ『キーワード：』行つきで鍛えた
    pr = sakki_ireru(mura, pr, hitokoto=hitokoto, zettai=sakki_zettai)
    from mlx_lm import generate
    p = S["t"].apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
    def gen(k):
        kw = {}
        if k:
            from mlx_lm.sample_utils import make_sampler; kw["sampler"] = make_sampler(temp=0.7)     # 言い直しは少し揺らす（同じ言い方を繰り返さないため）
        return omoide_fmt.kakko_otosu(generate(S["m"], S["t"], prompt=p, max_tokens=120, verbose=False, **kw).strip())
    return kiyomeru(mura, pr, gen)      # 思い出の行の添え書きのかっこが声に出たら落とす

def hanasu_minna(hitokoto, kyou=None):
    """頼み17：みんなに話しかける。同じ一言・同じ思い出（3行）を3頭へ渡し、1つずつ言わせる。帳面には1行（mura=みんな）。"""
    kyou = kyou or datetime.date.today().isoformat(); hitokoto = (hitokoto or "").strip()
    if not hitokoto or len(hitokoto) > 200: raise ValueError("一言は1〜200字")
    t0 = time.time(); out = []
    if all(aizu.henji(m, hitokoto) for m in MURA):
        return {"henji": [dict(mura=m, kotoba=aizu.henji(m, hitokoto), byou=0) for m in MURA], "omoide": [], "aizu": True}
    with LOCK:
        _ready(); mem = _sagasu(MURA[0], hitokoto, kyou)
        for m in MURA:
            out.append(dict(mura=m, kotoba=_iu(m, hitokoto, kyou, mem), byou=round(time.time() - t0, 2)))
    kioku.choumen_tasu("みんな", hitokoto, " / ".join(o["mura"] + "：" + o["kotoba"] for o in out), kyou)
    return {"henji": out, "omoide": [{"date": m["date"], "text": m["text"]} for m in mem]}

def demukae_kyou(kyou):
    """出迎えの『今日』。録画の写しの係だけ KAKARI_DEMUKAE_ZURASU=日数 で、kyou が無い時に今日＋その日数にする（本物は0＝今日のまま）。"""
    return kyou or (datetime.date.today() + datetime.timedelta(days=int(os.environ.get("KAKARI_DEMUKAE_ZURASU", "0") or 0))).isoformat()
def demukae(mura, kyou=None):
    """ユイが村に来た時の出迎えの一言。入力の形は鍛える行の『ユイが村に来た』と同じ。"""
    kyou = demukae_kyou(kyou)
    if not mura: mura = MURA[S.setdefault("demukae_n", 0) % len(MURA)]; S["demukae_n"] += 1     # 頼み16：村人の名が無い時は順番に（返事には必ず mura を入れる）
    if mura not in MURA: raise ValueError("村人は %s のどれか" % "/".join(MURA))
    with LOCK:
        _ready()
        sel = kioku.demukae_erabu(mura, kyou); mem = sel["mem"]
        if SHIN and mem:
            import omoide_fmt; mem = omoide_fmt.line_list(mem, mura, kyou)
        pr = kioku.demukae_nyuryoku(mura, kyou, mem)
        from mlx_lm import generate
        p = S["t"].apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
        a = omoide_fmt.kakko_otosu(generate(S["m"], S["t"], prompt=p, max_tokens=120, verbose=False).strip())      # 思い出の行の添え書きのかっこが声に出たら落とす
    return {"mura": mura, "henji": a, "omoide": [{"date": m["date"], "text": m["text"]} for m in mem], "moto": sel["moto"]}

def modosu():
    """発表の練習のたびに、整理で足された思い出・帳面・出迎えの印を、控えを取ってから初めの状態へ戻す。"""
    with LOCK:
        r = kioku.modosu(); __import__('rensou').modosu(); omoide.reload(); omoide_kw.reload_memory(); omoide_fmt.reload()
        if "m" in S: _tsuika_shita()
    return r

def seiri(kyou=None):
    """帳面の未整理の会話を大きいAIで整理し、思い出に足す。足した行を返す（画面の『覚えた事』用）。"""
    kyou = kyou or datetime.date.today().isoformat()
    with LOCK: _ready()
    try: r = kioku.seiri(kyou, lock=LOCK)
    except RuntimeError as e: raise ValueError(str(e))
    import rensou; r["hash_manabi"] = rensou.seiri_ato(r.get("tsuika"))      # 12/18 話すほど育つ記憶を育てる
    return r

def _ok_origin(o): return o == "null" or o.startswith(("http://127.0.0.1", "http://localhost"))

class Hd(BaseHTTPRequestHandler):
    def _cors(self):
        o = self.headers.get("Origin", "")
        if _ok_origin(o): self.send_header("Access-Control-Allow-Origin", o)
    def _send(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8"); self._cors()
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_OPTIONS(self):
        self.send_response(204); self._cors()
        self.send_header("Access-Control-Allow-Methods", "POST, GET"); self.send_header("Access-Control-Allow-Headers", "Content-Type"); self.end_headers()
    def do_GET(self):
        if self.path == "/genki": return self._send(200, {"ok": True, "murabito": MURA, "model_yomikomi_zumi": "m" in S, "sagashikata": ("意味で探す(e5-small)＋足さない判断" if S.get("emb") else "元のAIの意味で選ぶ部品") if "m" in S else ("意味で探す(e5-small)の予定" if EMB else "元のAIの意味で選ぶ部品の予定"), "model": os.path.basename(os.path.dirname(MODEL))})
        self._send(404, {"error": "そんな口は無い"})
    def do_POST(self):
        if self.path in ("/hanasu", "/hanasu_minna", "/demukae"):     # 頼み18：本物の係が話した時刻を印に（測りの係はこれを見て待つ）
            try: kioku.KAKANAI or open(os.path.join(H, "係が話した時刻.txt"), "w").write(str(time.time()))
            except OSError: pass
        if self.path not in ("/hanasu", "/hanasu_minna", "/seiri", "/demukae", "/modosu", "/sekenbanashi", "/fukei", "/omoidasu"): return self._send(404, {"error": "そんな口は無い"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > 4000: raise ValueError("大きすぎる")
            d = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            if self.path == "/fukei": return self._send(200, fukei_ate.ateru(d.get("hitokoto") or "", gen=_fukei_gen(), lock=LOCK))     # 風景当て（鍛えた小さいAI・だめなら言葉の一致）
            if self.path == "/sekenbanashi": return self._send(200, sekenbanashi.erabu(d.get("futari"), d.get("fukei"), kyou=d.get("kyou") or datetime.date.today().isoformat()))     # AIを待たない（LOCKの外）
            if self.path == "/omoidasu": return self._send(200, omoidasu_iu(d.get("mura"), d.get("hitokoto"), d.get("mae_fid") or (), d.get("kyou")))
            if self.path == "/hanasu_minna": return self._send(200, hanasu_minna(d.get("hitokoto"), d.get("kyou")))
            if kioku.KAKANAI and self.path in ("/modosu", "/seiri"): return self._send(200, {"kakanai": True, "tsuika": [], "note": "書き込まない係なので整理も戻しもしない"})
            if self.path == "/modosu": return self._send(200, modosu())
            if self.path == "/seiri": return self._send(200, seiri(d.get("kyou")))
            if self.path == "/demukae": return self._send(200, demukae(d.get("mura"), d.get("kyou")))
            self._send(200, hanasu(d.get("mura"), d.get("hitokoto"), d.get("kyou")))
        except ValueError as e: self._send(400, {"error": str(e)})
        except Exception as e: self._send(500, {"error": "係の中で失敗: %s" % str(e)[:100]})
    def log_message(self, *a): pass

if __name__ == "__main__":
    print("起動 127.0.0.1:%d（最初の返事はモデルを読むので少し待つ）" % PORT, flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Hd).serve_forever()
