import shutil
#!/usr/bin/env python3
"""村の画面と絵の試験（画面の役・2026-12-16）。 使い方: python3 試験/試験_村.py
絵＝大きさ・透過・足元の位置／画面＝部品がある・外の物を引かない・風景と話しかけが効く（本物の Chrome を頭なしで開く）。"""
import os, re, sys, subprocess, tempfile, urllib.parse, time
from PIL import Image
import numpy as np

KOKO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = os.path.join(KOKO, "絵"); HTML = os.path.join(KOKO, "村.html")
MOTO_POSE = ["tatsu", "shippo", "aruku1", "aruku2", "aruku3", "aruku4", "suwaru", "hanasu", "kashige",
             "yorokobu", "haneru", "nobi", "kezukuroi", "neru", "furimuku"]
KIMONO = ["", "__mafura"]          # 着る物（無し／マフラー）。足したらここへ
MURABITO = ["ao", "tiger", "zebra"]
POSE = [m + "_" + p + k for m in MURABITO for k in KIMONO for p in MOTO_POSE]
OOKISA, ASHIMOTO = 512, 480
ochita = []; tootta = 0
def miru(na, ok, wake=""):
    global tootta
    if ok: tootta += 1
    else: ochita.append(na + ("：" + str(wake) if wake else ""))

# 1. ポーズの絵
for p in POSE:
    m = os.path.join(E, p + ".png")
    if not os.path.exists(m): miru(p + " がある", False); continue
    im = Image.open(m); a = np.array(im.convert("RGBA")).astype(int)
    miru(p + " は512×512で透過つき", im.size == (OOKISA, OOKISA) and im.mode == "RGBA", (im.size, im.mode))
    miru(p + " の四隅が透けている", all(a[y, x, 3] == 0 for y in (0, -1) for x in (0, -1)))
    gyou = np.where((a[:, :, 3] > 128).any(axis=1))[0]
    miru(p + " の足元が%d" % ASHIMOTO, len(gyou) > 0 and abs(int(gyou.max()) + 1 - ASHIMOTO) <= 2, gyou.max() + 1 if len(gyou) else "絵が空")
    nokori = ((a[:, :, 3] > 20) & (a[:, :, 0] - a[:, :, 1] > 45) & (a[:, :, 2] - a[:, :, 1] > 45) & (abs(a[:, :, 0] - a[:, :, 2]) < 90)).sum()   # 明るいのも暗いのも（マゼンタ寄りの色）
    miru(p + " に抜き残しの色が無い", nokori == 0, "%d点" % nokori)
    miru(p + " の体が見える（半分以上消えていない）", (a[:, :, 3] > 200).sum() > 20000, (a[:, :, 3] > 200).sum())
# 2. 風景
for f in ["fukei_hare_a.jpg", "fukei_xmas_a.jpg"]:
    miru(f + " がある", os.path.exists(os.path.join(E, f)))
# 2b. 絵の一覧（キーワード → 絵）。道具が書く
import json
ICHI = os.path.join(E, "一覧.js"); ichiran = {}
if not os.path.exists(ICHI): miru("絵/一覧.js がある", False)
else:
    s = open(ICHI, encoding="utf-8").read()
    try: ichiran = json.loads(s[s.index("{"):s.rindex("}") + 1])["fukei"]
    except Exception as x: miru("一覧.js が読める", False, x)
    for k in ["クリスマス", "誕生日", "花見"]:
        miru("一覧に「%s」" % k, any(k in v.get("kotoba", []) for v in ichiran.values()))
    for i, v in ichiran.items():
        miru("一覧の %s の絵がある" % i, os.path.exists(os.path.join(KOKO, v.get("e", "?"))), v.get("e"))
# 2c. 絵をそろえる係：「見るだけ」は絵の型を1回も呼ばない
KIROKU = os.path.join(E, "元", "呼んだ記録.jsonl")
mae_n = len(open(KIROKU, encoding="utf-8").readlines()) if os.path.exists(KIROKU) else 0
r = subprocess.run([sys.executable, os.path.join(KOKO, "道具", "絵をそろえる係.py"), "--miru-dake"], capture_output=True, text=True, timeout=60)
miru("係が動く（見るだけ）", r.returncode == 0 and "作る物" in r.stdout, (r.stdout + r.stderr)[-200:])
miru("見るだけでは絵の型を呼ばない", (len(open(KIROKU, encoding="utf-8").readlines()) if os.path.exists(KIROKU) else 0) == mae_n)
# 3. 画面の中身
if not os.path.exists(HTML):
    miru("村.html がある", False)
else:
    t = open(HTML, encoding="utf-8").read()
    miru("風景イと切り替えボタンは外した", "fukei-xmas-i" not in t and "クリスマス イ" not in t and 'id="erabu" class="fukei' not in t)
    for i in ["mura", "murabito-tachi", "fukidashi-tachi", "mic", "kotoba", "hanasu-btn", "yuki", "ooji"]:
        miru('部品 id="%s"' % i, 'id="%s"' % i in t)
    miru("大きな字の文", "2026 メリークリスマス" in t)
    miru("変換の確定Enterで送らない", "isComposing" in t)
    soto = [u for u in re.findall(r'(?:src|href)\s*=\s*["\'](https?://[^"\']+)', t)] + re.findall(r'url\((https?://[^)]+)\)', t)
    miru("外の物を引かない", not soto, soto[:3])
    for r in set(re.findall(r'絵/[A-Za-z0-9_]+\.(?:png|jpg)', t)):
        miru(r + " が置いてある", os.path.exists(os.path.join(KOKO, r)))
    for p in MOTO_POSE: miru("画面が " + p + " を使う", '"' + p + '"' in t)
    # 4. 本物の Chrome で開く
    CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    def dom(hash_, matsu=0):
        with tempfile.TemporaryDirectory() as d:
            u = "file://" + urllib.parse.quote(HTML) + "#" + urllib.parse.quote((hash_ + "&" if hash_ else "") + "ura=nashi", safe="=&")   # ここの試験は裏へ聞かない
            r = subprocess.run([CH, "--headless=new", "--disable-gpu", "--no-first-run", "--user-data-dir=" + d] + (["--virtual-time-budget=%d" % matsu] if matsu else []) + ["--dump-dom", u],
                               capture_output=True, text=True, timeout=90)
            return r.stdout
    def zokusei(d, na):
        m = re.search(r'<[^>]*id="mura"[^>]*>', d); m2 = re.search(na + r'="([^"]*)"', m.group(0)) if m else None
        return m2.group(1) if m2 else None
    d = dom("")
    miru("開くと晴れの風景", zokusei(d, "data-fukei") == "hare", zokusei(d, "data-fukei"))
    miru("アオちゃんの絵が全部読めた", len(re.findall(r'<img[^>]*src="絵/ao_[a-z0-9]+\.png"', d)) == len(MOTO_POSE) + 1, len(re.findall(r'<img[^>]*src="絵/ao_[a-z0-9]+\.png"', d)))
    miru("晴れでは何も着ない", zokusei(d, "data-kimono") == "", zokusei(d, "data-kimono"))
    miru("開いて赤い誤りが無い", zokusei(d, "data-ayamari") == "0", zokusei(d, "data-ayamari"))
    miru("一覧を読めた", zokusei(d, "data-ichiran") not in (None, "0"), zokusei(d, "data-ichiran"))
    d = dom("fukei=xmas")
    miru("クリスマスに切り替わる", zokusei(d, "data-fukei") == "xmas", zokusei(d, "data-fukei"))
    miru("クリスマスで大きな字が出る", zokusei(d, "data-ooji") == "1", zokusei(d, "data-ooji"))
    miru("クリスマスではマフラー", zokusei(d, "data-kimono") == "mafura", zokusei(d, "data-kimono"))
    miru("マフラーの絵を出している", bool(re.search(r'<img[^>]*data-k="mafura"[^>]*class="deru"|<img[^>]*class="deru"[^>]*data-k="mafura"', d)))
    d = dom("iu=こんにちは")
    m = re.search(r'class="fukidashi[^"]*"[^>]*>(.*?)</div>', d, re.S)
    miru("話しかけると吹き出しに返事", bool(m and re.sub(r"<[^>]+>", "", m.group(1)).strip()), m.group(1)[:60] if m else None)
    miru("話しかけると話す様子", zokusei(d, "data-joutai") == "hanasu", zokusei(d, "data-joutai"))
    d = dom("kiku=1")
    miru("聞いている時は首をかしげる", zokusei(d, "data-joutai") == "kiku" and zokusei(d, "data-pose") == "kashige", (zokusei(d, "data-joutai"), zokusei(d, "data-pose")))
    d = dom("iu=今年のクリスマスは、アオちゃんと一緒だね")
    miru("「クリスマス」で風景が変わる", zokusei(d, "data-fukei") == "xmas", zokusei(d, "data-fukei"))
    def id_of(k): return next((i for i, v in ichiran.items() if k in v.get("kotoba", [])), "?")
    d = dom("iu=来週は誕生日なんだ")
    miru("「誕生日」でその絵が出る", zokusei(d, "data-fukei") == id_of("誕生日"), zokusei(d, "data-fukei"))
    _ch = os.path.join(KOKO, "..", "裏", "会話帳面.jsonl"); _n0 = sum(1 for _ in open(_ch, encoding="utf-8")) if os.path.exists(_ch) else 0
    d = dom("iu=みんなでお花見に行きたいね")
    time.sleep(1.5); _n1 = sum(1 for _ in open(_ch, encoding="utf-8")) if os.path.exists(_ch) else 0
    miru("ura=nashi の「みんな、…」は本物の裏へ聞かない（裏の帳面が増えない）", _n1 == _n0, (_n0, _n1))
    miru("言いかえ「お花見」でも花見の絵が出る", zokusei(d, "data-fukei") == id_of("花見"), zokusei(d, "data-fukei"))
    d = dom("fukei=xmas&iu=戻して")
    miru("「戻して」で晴れに戻る", zokusei(d, "data-fukei") == "hare", zokusei(d, "data-fukei"))
    miru("戻すとマフラーを外す", zokusei(d, "data-kimono") == "", zokusei(d, "data-kimono"))
    # 4b. 吹き出しの重なりを数える（体・大きな字・舞台の端。3行の返事・喜んで跳ねる所から話し終わるまで）
    spec = __import__("importlib.util").util.spec_from_file_location("hako", os.path.join(KOKO, "道具", "箱を測る.py")); hm = __import__("importlib.util").util.module_from_spec(spec); spec.loader.exec_module(hm)
    mh = re.search(r"^  var HAKO = (\{.*?\});", t, re.M)
    miru("体の箱が絵と合っている", bool(mh) and json.loads(mh.group(1)) == {m: hm.hakaru(m) for m in MURABITO}, "道具/箱を測る.py を流す")
    NAGAI = "わあ、雪だ！ メリークリスマス。マフラーもあったかいにゃ。今年もいっしょにケーキを食べて、ツリーの下でおひるねしようね。"
    for f, xs in (("xmas", (0.06, 0.3, 0.5, 0.94)), ("hare", (0.06, 0.5, 0.94))):
        for xx in xs:
            d = dom("koma=timer&fukei=%s&x=%s&iu=今年のクリスマスは、アオちゃんと一緒だね&henji=%s" % (f, xx, NAGAI), 7000)
            mita, kasa = zokusei(d, "data-fuki-mita"), zokusei(d, "data-kasanari")
            miru("吹き出しが重ならない（%s・位置%s）" % (f, xx), (mita or "0").isdigit() and int(mita) > 60 and kasa == "0", "見た%s回・重なり%s回" % (mita, kasa))
    # 4c. 別の動きの最中に話しかけられた時（晴れ→クリスマスの切り替わりの1コマ。確かめ役の指摘）
    for ug in ("shippo", "nobi", "neru", "furimuku", "aruku"):
        for xx in (0.2, 0.8):
            d = dom("koma=timer&ugoki=%s&x=%s&iu=今年のクリスマスは、アオちゃんと一緒だね&henji=%s" % (ug, xx, NAGAI), 5000)
            mita, kasa = zokusei(d, "data-fuki-mita"), zokusei(d, "data-kasanari")
            miru("切り替わりでも重ならない（%sの最中・位置%s）" % (ug, xx), (mita or "0").isdigit() and int(mita) > 60 and kasa == "0", "見た%s回・重なり%s回" % (mita, kasa))

# 5. 声の係と、押して声で話す所（AmiVoice は呼ばない。試験用の決まった字を返させる）
import time, urllib.request, urllib.error, wave, struct, math, signal
PORT = 8799; MOTO_URL = "http://127.0.0.1:%d" % PORT
def toru(michi, data=None, headers=None, method=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(MOTO_URL + michi, data=data, headers=headers or {}, method=method), timeout=10) as r: return r.status, r.read()
    except urllib.error.HTTPError as x: return x.code, x.read()
    except Exception as x: return 0, str(x).encode()
KAKARI = os.path.join(KOKO, "道具", "声の係.py")
if not os.path.exists(KAKARI): miru("道具/声の係.py がある", False)
else:
    ks = open(KAKARI, encoding="utf-8").read()
    miru("係は このMacの中だけで待つ", '("127.0.0.1", PORT)' in ks)
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "koe.wav")           # にせの声：Macの読み上げ（ただの音だとマイクの雑音消しで消える）＋後ろに3秒の無音
        koe0 = os.path.join(td, "koe0.wav")
        subprocess.run(["/usr/bin/say", "-o", koe0, "--data-format=LEI16@48000", "今年のクリスマスは、アオちゃんと一緒だね"], check=True)
        with wave.open(koe0, "rb") as r0, wave.open(wav, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
            w.writeframes(b"\0" * 48000 + r0.readframes(r0.getnframes()) + b"\0" * (48000 * 2 * 3))
        # にせの裏の係（4秒考えてから返す）。本物の裏の係・小さいAIは呼ばない
        import threading, http.server
        URA_PORT = 8793; todoita = []; seiri_kai = []; demukae_kita = []; seken_kita = []; minna_kita = []
        class NiseUra(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def _k(self, body):
                b = json.dumps(body, ensure_ascii=False).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            def do_GET(self): self._k({"ok": True})
            def do_POST(self):
                okuri = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path == "/demukae": demukae_kita.append(okuri); return self._k({"henji": "おかえり。待ってたよ。", "omoide": [], "moto": "nashi"})   # 形は本物の裏と同じ
                if self.path == "/sekenbanashi":
                    seken_kita.append(okuri); f = okuri.get("futari") or ["?", "?"]
                    return self._k({"futari": f, "fukei": okuri.get("fukei"), "kaiwa": [{"mura": f[i % 2], "kotoba": "にせの世間話%d" % (i + 1)} for i in range(4)], "tsukurikata": "台本"})
                if self.path == "/hanasu_minna":
                    minna_kita.append(okuri); return self._k({"henji": [{"mura": n, "kotoba": n + "のにせの返事", "byou": 0.7 * i} for i, n in enumerate(["タイガー", "ゼブラ", "アオちゃん"])]})
                if self.path == "/seiri":
                    seiri_kai.append(1)
                    return self._k({"tsuika": [{"fid": "f900", "date": "2026-12-16", "text": "いちごが好きだと聞いた", "keywords": ["いちご"], "e": ""}] if len(seiri_kai) == 1 else [], "skip": {}, "yomiyuki": 1})
                todoita.append(okuri); time.sleep(4); self._k({"henji": "にせの裏の返事だよ。", "omoide": []})
        nise_ura = http.server.ThreadingHTTPServer(("127.0.0.1", URA_PORT), NiseUra); threading.Thread(target=nise_ura.serve_forever, daemon=True).start()
        toi_ba = tempfile.mkdtemp(); TOI_SAKI = os.path.join(toi_ba, "人の問い_試験.json")      # 試験は本物の 裏/人の問い_1216.json に書かない
        k = subprocess.Popen([sys.executable, KAKARI], env=dict(os.environ, KOE_PORT=str(PORT), KOE_NISE="今年のクリスマスは一緒だね", KOE_URA="http://127.0.0.1:%d" % URA_PORT, KOE_URA_MATSU="8", KOE_TOI_SAKI=TOI_SAKI, KOE_TOI_HIKAE=TOI_SAKI + ".hikae"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(40):
                if toru("/genki")[0] == 200: break
                time.sleep(0.1)
            miru("係が起きる", toru("/genki")[0] == 200)
            miru("係が村の画面を配る", toru("/" + urllib.parse.quote("村.html"))[0] == 200)
            miru("係が絵を配る", toru("/" + urllib.parse.quote("絵/ao_tatsu.png"))[0] == 200)
            miru("絵/元/ は配らない", toru("/" + urllib.parse.quote("絵/元/呼んだ記録.jsonl"))[0] == 404)
            miru("道具や上のフォルダは配らない", toru("/" + urllib.parse.quote("道具/声の係.py"))[0] == 404 and toru("/..%2F..%2F" + urllib.parse.quote("役の一覧.md"))[0] == 404)
            c, b = toru("/koe", open(wav, "rb").read(), {"Content-Type": "audio/wav"})
            miru("声を渡すと字が返る", c == 200 and json.loads(b).get("moji") == "今年のクリスマスは一緒だね", (c, b[:80]))
            miru("よその画面からの声は受け取らない", toru("/koe", open(wav, "rb").read(), {"Content-Type": "audio/wav", "Origin": "https://yoso.example"})[0] == 403)
            if os.path.exists(HTML):
                t = open(HTML, encoding="utf-8").read()
                miru("画面に鍵の名前や鍵を埋めていない", "arepita" not in t and "security " not in t and not re.search(r"[A-Fa-f0-9]{32,}", t))
                miru('部品 id="kotoba"（予備の欄）が残っている', 'id="kotoba"' in t)
                def dom2(hash_, matsu=1500, shiki=None, page="村.html"):               # 本当の時間で待つ（マイク・係とのやりとりがあるので）
                    d = tempfile.mkdtemp()                              # 片づけは、Chrome がまだ書いていてもこけないようにする
                    try:
                        u = MOTO_URL + "/" + urllib.parse.quote(page) + "#" + urllib.parse.quote(hash_, safe="=&")
                        r = subprocess.run(["/opt/homebrew/bin/node", os.path.join(KOKO, "試験", "chrome_matsu.mjs"), u, str(matsu), wav, d] + ([shiki] if shiki else []), capture_output=True, text=True, timeout=90)
                        return r.stdout
                    finally: shutil.rmtree(d, ignore_errors=True)
                d = dom2("kaishi=1")
                miru("係から開いても動く（赤い誤り0・一覧が読める）", zokusei(d, "data-ayamari") == "0" and zokusei(d, "data-ichiran") not in (None, "0"), (zokusei(d, "data-ayamari"), zokusei(d, "data-ichiran")))
                miru("村人が押せる（押せる見た目の印）", bool(re.search(r'class="murabito[^"]*"[^>]*role="button"|role="button"[^>]*class="murabito', d)))
                # ---- アプリの顔（頼み8の1）----
                miru("題に（骨組み）が無い・作品名は1か所", "骨組み" not in t and t.count('var SAKUHIN = "Town of Zoo"') == 1)
                miru("作る側の説明の字（予備・小さいAI）は表に出さない（？の中だけ）", "予備" not in t and (t.count("小さいAI") == 0 or t.index("小さいAI") > t.index('id="hatena"')))
                d = dom2("", 4000)
                miru("合図なしで開くと始まりの映像（はじまり.html・Town of Zoo）へ", "Town of Zoo" in d and 'href="村.html#hairu=1"' in d and "村人をむかえる.html" in d and "図鑑.html" in d and 'id="ran"' not in d)
                d = dom2("hairu=1", 7000)
                miru("出迎えの子は、まず気づいてきょろきょろしてから来る（6の1）", zokusei(d, "data-demukae-kyoro") == "ao" and "function (t2)" in t and "ほかの2頭も、来た子のほうを向く" in t)
                miru("映像の「村へ行く」（#hairu=1）で村に入り、出迎えが来る・古い始まりの1枚は無い", zokusei(d, "data-demukae") == "ao" and zokusei(d, "data-ayamari") == "0" and 'id="hajimari"' not in d, (zokusei(d, "data-demukae"),))
                miru("窓の余りに、ぼかした村の絵を敷く", bool(re.search(r'id="haikei"[^>]*src="絵/fukei_hare_a.jpg"|src="絵/fukei_hare_a.jpg"[^>]*id="haikei"', d)))
                c, b = toru("/" + urllib.parse.quote("図鑑.html"))
                miru("図鑑の「村へ行く」も映像を飛ばして村へ", 'href="村.html#hairu=1"' in b.decode())
                miru("入口（村を開く.command）は映像から・練習の初めからは村で空にしてから映像へ", "%E3%81%AF%E3%81%98%E3%81%BE%E3%82%8A.html" in open(os.path.join(KOKO, "村を開く.command"), encoding="utf-8").read() and 'MURA_PAGE="%E6%9D%91.html" MURA_HASH="#hajime=1"' in open(os.path.join(KOKO, "村を開く（練習の初めから）.command"), encoding="utf-8").read())
                d = dom2("kaishi=1&demukae=nashi", 3000, 'MURA.osu("tiger");setTimeout(function(){MURA.osu("tiger");var e=document.getElementById("kotoba");e.value="やあ";document.getElementById("hanasu-btn").click()},600)')
                miru("押した村人が文字の相手になる（タイガー）", zokusei(d, "data-aite") == "tiger" and 'placeholder="タイガーに話す…"' in d, (zokusei(d, "data-aite"),))
                miru("打った言葉の札は上の真ん中（下の名札に重ならない）・覚えた事の札とも離れる", "#kikoeta { position:absolute; left:50%; top:1.4cqw;" in t and "max-width:38%" in t and "max-width:29%" in t)
                miru("打った言葉が少しの間 画面に出る", bool(re.search(r'<div id="kikoeta" class="deru">「やあ」</div>', d)))
                d = dom2("kaishi=1&demukae=nashi&fukei=xmas", 6000, 'MURA.iu("ねえねえ","ao")')
                miru("クリスマスで、アオちゃんの吹き出しがほかの村人にかからない", zokusei(d, "data-fuki-hoka") == "0" and zokusei(d, "data-kasanari") == "0", (zokusei(d, "data-fuki-hoka"), zokusei(d, "data-kasanari-wake")))
                # ---- 呼ぶと寄る・なでなで・あくび（3〜5）----
                SG = json.load(open(os.path.join(KOKO, "道具", "しぐさの一言.json"), encoding="utf-8"))
                def fuki_dare(d, i):
                    m = re.search(r'id="fukidashi-' + i + r'"[^>]*>(.*?)</div>', d, re.S); return re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else None
                c, b = toru("/" + urllib.parse.quote("道具/しぐさの一言.json"))
                miru("係がしぐさの一言を配る（道具/のほかの物は配らない）", c == 200 and json.loads(b)["tiger"]["yobu"] and toru("/" + urllib.parse.quote("道具/声の係.py"))[0] == 404, c)
                d = dom2("kaishi=1&demukae=nashi", 9000, 'setTimeout(function(){MURA.iu("タイガー！","ao")},800)')
                miru("名前だけ呼ぶと、その子がきょろきょろして寄って来て一言（裏へは聞かない）", zokusei(d, "data-yobareta") == "tiger" and zokusei(d, "data-yotta") == "tiger" and fuki_dare(d, "tiger") in SG["tiger"]["yobu"] and zokusei(d, "data-henji-kazu") == "0", (zokusei(d, "data-yotta"), fuki_dare(d, "tiger"), zokusei(d, "data-henji-kazu")))
                # 8 見えない道を通って奥へ／7 奥で寝る・触ると起きる（統括12/16：奥にいる時も 呼ぶ・なでる・起こす・風景 が崩れない）
                def sugata(d, i):
                    m = re.search(r'<div[^>]*id="' + i + r'"[^>]*>', d); s = m.group(0) if m else ""
                    g = lambda k: (re.search(k + r':\s*([0-9.]+)', s) or [None, None])[1]
                    return {"h": float(g("height") or 0), "z": g("z-index"), "pose": (re.search(r'data-pose="([^"]*)"', s) or [None, ""])[1]}
                c, b = toru("/" + urllib.parse.quote("道具/道の表.json"))
                miru("係が道の表を配る", c == 200 and "hare" in json.loads(b)["fukei"], c)
                d = dom2("kaishi=1&demukae=nashi&oku=tiger&okuneru=60000", 2500)
                sg = sugata(d, "tiger")
                miru("奥へ行く子は後ろ姿で歩き出す・道の表を読んだ", zokusei(d, "data-michi") == "11" and zokusei(d, "data-oku") == "tiger" and sg["pose"] in ("aruku_oku", "aruku1", "aruku2", "aruku3", "aruku4"), (zokusei(d, "data-michi"), zokusei(d, "data-oku"), sg))
                d = dom2("kaishi=1&demukae=nashi&okudeneru=tiger", 2500)
                sg = sugata(d, "tiger")
                miru("奥に着くと寝る・小さく・手前の子の後ろ", zokusei(d, "data-oku-neru") == "tiger" and sg["pose"] == "neru" and 0 < sg["h"] < 40.3 * 0.8 and sg["z"] == "1" and zokusei(d, "data-ayamari") == "0", (zokusei(d, "data-oku-neru"), sg))
                d = dom2("kaishi=1&demukae=nashi&okudeneru=tiger", 3500, 'setTimeout(function(){MURA.osu("tiger")},1500)')
                miru("奥で寝ている子を押すと起きて一言（マイクは始めない）", zokusei(d, "data-okosu") == "1" and fuki_dare(d, "tiger") in SG["tiger"]["okosu"] and zokusei(d, "data-mic") in ("", None), (zokusei(d, "data-okosu"), fuki_dare(d, "tiger"), zokusei(d, "data-mic")))
                d = dom2("kaishi=1&demukae=nashi&oku=tiger&okuneru=60000", 17000, 'setTimeout(function(){MURA.iu("タイガー","ao")},4000)')
                sg = sugata(d, "tiger")
                miru("奥へ行く途中で呼ぶと、来た道を急いで手前へ戻って寄って来る", zokusei(d, "data-oku-yobareta") == "tiger" and zokusei(d, "data-yotta") == "tiger" and zokusei(d, "data-oku") == "" and abs(sg["h"] - 40.3) < 0.2 and fuki_dare(d, "tiger") in SG["tiger"]["yobu"], (zokusei(d, "data-oku-yobareta"), zokusei(d, "data-yotta"), zokusei(d, "data-oku"), sg))
                d = dom2("kaishi=1&demukae=nashi&oku=tiger&okuneru=60000", 22000, 'setTimeout(function(){MURA.naderu("tiger")},13000)')
                sg = sugata(d, "tiger")
                miru("奥でなでると喜び、そのあと手前へ戻る", int(zokusei(d, "data-nade-kazu") or 0) >= 1 and int(zokusei(d, "data-oku-modori") or 0) >= 1, (zokusei(d, "data-nade-kazu"), zokusei(d, "data-oku-modori"), sg))
                d = dom2("kaishi=1&demukae=nashi&oku=tiger&okuneru=60000", 13000, 'setTimeout(function(){MURA.fukei("xmas")},5000)')
                miru("奥にいる間に風景が変わると、来た道で手前へ戻る", int(zokusei(d, "data-oku-modori") or 0) >= 1 and zokusei(d, "data-oku") == "", (zokusei(d, "data-oku-modori"), zokusei(d, "data-oku")))
                d = dom2("kaishi=1&demukae=nashi&okudeneru=tiger", 3500, 'setTimeout(function(){var r=document.querySelector(".oku-atari[data-mura=tiger]").getBoundingClientRect();var e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);document.getElementById("mura").dataset.okuOsu=(e&&e.className)||"";e&&e.click()},1500)')
                miru("奥の子は手前の子に隠れていても押せる（体の箱だけ前に札・枠の透明な所では押さない）", zokusei(d, "data-oku-osu") == "oku-atari" and zokusei(d, "data-okosu") == "1" and ".murabito .atari { position:absolute; pointer-events:auto; }" in t and "pointer-events:none;" in t, (zokusei(d, "data-oku-osu"), zokusei(d, "data-okosu")))
                d = dom2("kaishi=1&demukae=nashi&okudeneru=ao", 2500)
                sg = sugata(d, "ao")
                miru("確かめ用の口 okudeneru=ao：開いた時から一番奥で寝ている（小さく・後ろ）", zokusei(d, "data-oku-neru") == "ao" and sg["pose"] == "neru" and 0 < sg["h"] < 31 * 0.5 and sg["z"] == "1", (zokusei(d, "data-oku-neru"), sg))
                d = dom2("kaishi=1&demukae=nashi&okudeneru=ao", 18000, 'setTimeout(function(){MURA.iu("アオちゃーん","tiger")},2000)')
                sg = sugata(d, "ao")
                miru("奥で寝ているアオちゃんを「アオちゃーん」と呼ぶ→起きて道を手前へ歩いて来て一言（A）", zokusei(d, "data-oku-yobareta") == "ao" and zokusei(d, "data-yotta") == "ao" and zokusei(d, "data-oku") == "" and abs(sg["h"] - 31) < 0.2 and fuki_dare(d, "ao") in SG["ao"]["yobu"], (zokusei(d, "data-oku-yobareta"), zokusei(d, "data-yotta"), sg, fuki_dare(d, "ao")))
                d = dom2("kaishi=1&demukae=nashi", 3000, 'setTimeout(function(){MURA.sekenIma();MURA.akubiIma("ao")},500)')
                miru("確かめ用の口：MURA.sekenIma()で世間話が今始まる・MURA.akubiIma()であくび", zokusei(d, "data-seken") not in (None, "") and int(zokusei(d, "data-akubi") or 0) >= 1, (zokusei(d, "data-seken"), zokusei(d, "data-akubi")))
                d = dom2("kaishi=1&demukae=nashi&oku=ao&okuneru=60000", 2500)
                miru("アオちゃん・ゼブラも奥へ行ける（どの子も道の表で）", zokusei(d, "data-oku") == "ao", zokusei(d, "data-oku"))
                miru("奥にいる子は世間話に誘わない・寄る場所の計算に入れない・試しの合図では勝手に奥へ行かない", "function hima(q) { return !q.michi &&" in t and "!q.michi && Math.abs(q.x - saki)" in t and "var tameshiNoOku = tameshi && !aizu.hairu" in t)
                # クリスマスの切り替え（作者12/16 17:30〜31：背景がじんわり消えて3頭が残る→大きな2026→風景が灯る→字が上へ→喜ぶ→返事）
                d = dom2("kaishi=1&demukae=nashi", 3200, 'setTimeout(function(){MURA.fukei("xmas")},300)')
                miru("切り替えの途中：背景が消えて、大きな 2026（はじまりと同じ字）が真ん中に", zokusei(d, "data-shiki") == "toshi" and re.search(r'<div id="shiki"[^>]*class="toshi"[^>]*>\s*<span class="toshi">2026</span>', d) is not None and "Arial Rounded MT Bold" in t and "#ffd98a" in t, zokusei(d, "data-shiki"))
                d = dom2("kaishi=1&demukae=nashi", 12000, 'setTimeout(function(){MURA.iu("今日はクリスマスだね","ao")},300)')
                miru("切り替えの後：字は上の普段の場所（金色のまま）・マフラー・返事は字が収まってから出る", zokusei(d, "data-ooji") == "1" and re.search(r'<div id="ooji"[^>]*class="shiki-ato"', d) is not None and zokusei(d, "data-kimono") == "mafura" and zokusei(d, "data-shiki") is None and int(zokusei(d, "data-henji-matta") or 0) > 0 and len(fuki_dare(d, "ao") or "") > 3 and zokusei(d, "data-kasanari") == "0", (zokusei(d, "data-ooji"), zokusei(d, "data-shiki"), zokusei(d, "data-henji-matta"), fuki_dare(d, "ao"), zokusei(d, "data-kasanari")))
                d = dom2("fukei=xmas", 1500)
                miru("開いた時の合図 fukei=xmas は演出なしで、すぐクリスマス", zokusei(d, "data-fukei") == "xmas" and zokusei(d, "data-ooji") == "1" and zokusei(d, "data-shiki-kai") is None, (zokusei(d, "data-ooji"), zokusei(d, "data-shiki-kai")))
                # 9 思い出アルバム（裏の思い出を声の係が読むだけ・新しい日が上・きょうの行に「新しい」・数を上に・思い出の絵）
                import urllib.request as _u
                ab = json.load(_u.urlopen("http://127.0.0.1:8781/arubamu", timeout=5))
                miru("声の係の /arubamu が裏の思い出を読める（読むだけ）", ab.get("ok") and len(ab.get("ken", [])) >= 400, len(ab.get("ken", [])))
                d = dom2("hairu=1&arubamu=1&demukae=nashi", 3500)
                hibi = re.findall(r'<div class="hi"><b>([^<]+)</b>', d)
                miru("アルバムが開いて、数が上に・日ごとに新しい日が上・思い出の絵が出る", zokusei(d, "data-arubamu-hiraku") == "1" and int(zokusei(d, "data-arubamu") or 0) >= 400 and re.search(r'id="arubamu-kazu">\d+<', d) is not None and len(hibi) > 10 and hibi[-1] == "9月1日" and d.count('<img src="絵/omoide_e') >= 3, (zokusei(d, "data-arubamu"), hibi[:2], hibi[-1:] , d.count('<img src="絵/omoide_e')))
                shin = int(zokusei(d, "data-arubamu-shin") or 0)
                miru("きょうの行に「新しい」の印（数が合う）", d.count('<li class="atarashii">') == shin, (shin, d.count('<li class="atarashii">')))
                d = dom2("hairu=1&arubamu=1&demukae=nashi", 4000, 'setTimeout(function(){MURA.oboetaTameshi([{ji:"裏に無いはずの試しの行",mura:"アオちゃん",hi:"2026-12-16"}])},3000)')
                miru("裏の思い出に無い行（ブラウザに残った写し）はアルバムに出ない", "裏に無いはずの試しの行" not in d and zokusei(d, "data-arubamu-hiraku") == "1", "裏に無いはずの試しの行" in d)
                # いつも1頭は奥（作者17:40）・猫の道（補佐の道の表 版4）・奥の子が見える（統括18:02）
                d = dom2("hairu=1&demukae=nashi", 2500)
                miru("村に入った時から1頭は奥（手前は2頭）", zokusei(d, "data-hitori") in ("ao", "tiger", "zebra") and zokusei(d, "data-temae") == "2" and d.count("murabito oku-ni") == 1, (zokusei(d, "data-hitori"), zokusei(d, "data-temae"), d.count("murabito oku-ni")))
                d = dom2("kaishi=1&demukae=nashi&okudeneru=ao", 2500)
                miru("アオちゃんは猫の寝場所で寝る（晴れは井戸の屋根 nk8）・白いふち取りの印", zokusei(d, "data-oku-saki") == "nk8" and re.search(r'class="murabito oku-ni"[^>]*id="ao"|id="ao"[^>]*class="murabito oku-ni"', d) is not None, (zokusei(d, "data-oku-saki"),))
                d = dom2("kaishi=1&demukae=nashi&okudeneru=tiger", 2500)
                miru("タイガーは猫の点へ行かない", (zokusei(d, "data-oku-saki") or "nk").startswith("nk") is False, zokusei(d, "data-oku-saki"))
                d = dom2("kaishi=1&demukae=nashi", 16000, 'setTimeout(function(){MURA.okuIku("ao",60000,"nk8")},500)')
                miru("猫の道では柵・屋根へ飛び乗る", int(zokusei(d, "data-tobu-kai") or 0) >= 1, zokusei(d, "data-tobu-kai"))
                d = dom2("hairu=1&demukae=nashi&hitori=1&okudeneru=ao", 24000, 'var a=0;setTimeout(function(){MURA.iu("アオちゃーん","tiger")},2500);setInterval(function(){var f=document.getElementById("fukidashi-ao"),m=document.getElementById("mura");if(m.dataset.yotta==="ao"&&f.classList.contains("deru")&&f.textContent.length>3){a=a||performance.now();m.dataset.fukiNagasa=String(Math.round(performance.now()-a));}},100)')
                miru("奥から呼んだ子が手前へ来ると、手前は2頭のまま（いれば別の1頭が奥）", zokusei(d, "data-oku-yobareta") == "ao" and zokusei(d, "data-temae") == "2" and not re.search(r'class="murabito oku-ni"[^>]*id="ao"', d), (zokusei(d, "data-oku-yobareta"), zokusei(d, "data-temae"), zokusei(d, "data-hitori")))
                miru("呼ばれて来た後の一言の吹き出しは2.5秒より長く出ている", int(zokusei(d, "data-fuki-nagasa") or 0) >= 2500, zokusei(d, "data-fuki-nagasa"))
                d = dom2("kaishi=1&demukae=nashi", 1700, 'setTimeout(function(){MURA.akubiIma("tiger")},800);setTimeout(function(){MURA.sekenIma()},1000)')
                miru("ほかの動き（真ん中の子のあくび）の最中でも MURA.sekenIma() で世間話が始まる", bool(zokusei(d, "data-seken")), zokusei(d, "data-seken"))
                mt = open(os.path.join(KOKO, "村.html"), encoding="utf-8").read()
                miru("3頭そろって良いのは「みんな」と祝う時だけ（その後1頭が奥へ）", "hitoriOku.isshoMade = now + 25000" in mt and "hitoriOku.isshoMade = performance.now() + 6000" in mt)
                # 押す→振り向いて「なでる」「話す」（統括12/16：初めての人が押していきなりマイクの窓に出会わない）
                CL = 'function osuAtari(id){var r=document.querySelector("#"+id+" .atari").getBoundingClientRect();var e=document.elementFromPoint(r.left+r.width/2,r.top+r.height*0.6);e&&e.click();}'
                d = dom2("kaishi=1&demukae=nashi", 1600, CL + 'setTimeout(function(){osuAtari("tiger")},1000)')
                miru("村人を押すと「なでる」「話す」が出て、マイクはまだ始まらない", zokusei(d, "data-erabu") == "tiger" and 'id="erabu" role="group" aria-label="どうする？" class="deru"' in d.replace('class="deru" ', '') or (zokusei(d, "data-erabu") == "tiger" and re.search(r'id="erabu"[^>]*class="deru"|class="deru"[^>]*id="erabu"', d) is not None and zokusei(d, "data-mic") in (None, "")), (zokusei(d, "data-erabu"), zokusei(d, "data-mic")))
                miru("押した時、マイクは始まらない", zokusei(d, "data-mic") in (None, "") and zokusei(d, "data-erabu") == "tiger", zokusei(d, "data-mic"))
                d = dom2("kaishi=1&demukae=nashi", 4800, CL + 'setTimeout(function(){osuAtari("tiger")},1000)')
                miru("3秒さわらなければ静かに消える（村人は動き出す）", zokusei(d, "data-erabu") is None and zokusei(d, "data-erabu-kieta") == "1", (zokusei(d, "data-erabu"), zokusei(d, "data-erabu-kieta")))
                d = dom2("kaishi=1&demukae=nashi", 2200, CL + 'setTimeout(function(){MURA.erabu("ao")},800);setTimeout(function(){document.querySelector("#erabu .nade").click()},1300)')
                miru("「なでる」を選ぶとなでる（♥と一言）", zokusei(d, "data-nade") == "ao" and int(zokusei(d, "data-nade-kazu") or 0) >= 1, (zokusei(d, "data-nade"), zokusei(d, "data-nade-kazu")))
                d = dom2("kaishi=1&demukae=nashi", 2200, CL + 'setTimeout(function(){MURA.erabu("ao")},800);setTimeout(function(){document.querySelector("#erabu .hanasu").click()},1300)')
                miru("「話す」を選んだ時だけマイク（聞く形になる）", zokusei(d, "data-aite") == "ao" and zokusei(d, "data-mic") not in (None, ""), (zokusei(d, "data-aite"), zokusei(d, "data-mic")))
                mt = open(os.path.join(KOKO, "村.html"), encoding="utf-8").read()
                miru("録画用の口 MURA.osu・naderu・iu はそのまま（押す口はマイクへ直に）", "MURA.osu = function (id) { var m = MURABITO.filter(function (q) { return q.id === id; })[0]; if (m) osu(m); };" in mt and "MURA.naderu = function" in mt)
                # 吹き出しどうしが重ならない（統括12/16：みんなが一度に返す時「会った」が隠れた）
                FK = ('window.FK={mita:0,kasa:0};setInterval(function(){var f=[].slice.call(document.querySelectorAll(".fukidashi.deru")).filter(function(e){return e.offsetWidth&&getComputedStyle(e).opacity>0.5});'
                      'if(f.length<2)return;FK.mita++;for(var i=0;i<f.length;i++)for(var j=i+1;j<f.length;j++){var a=f[i].getBoundingClientRect(),b=f[j].getBoundingClientRect();'
                      'if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>2&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>2)FK.kasa++}'
                      'document.getElementById("mura").setAttribute("data-fk",FK.mita+"/"+FK.kasa)},100);')
                for kotoba in ("アオちゃん、今年のクリスマスは一緒だね",):     # 「みんな、…」は裏が要る（ura=nashiでは1頭ずつ）＝ 8784 の Safari で確かめた
                    d = dom2("kaishi=1&demukae=nashi&ura=nashi&hitori=nashi", 11000, FK + 'setTimeout(function(){MURA.iu(%s,"ao")},800)' % json.dumps(kotoba, ensure_ascii=False))
                    fk = (zokusei(d, "data-fk") or "0/0").split("/")
                    miru("2つ以上の吹き出しが同時に出ても重ならない（%s）" % kotoba[:8], int(fk[0]) > 5 and fk[1] == "0", fk)
                # 風景をAIが当てる（書き込まない道だけ）：口が id を返す／null を返す／返らない
                AIF = 'MURA.aiFukei(true);'
                d = dom2("kaishi=1&demukae=nashi&ura=nashi", 2500, AIF + 'MURA.fukeiNoToi=function(){return Promise.resolve({id:"xmas",kotae:"クリスマス",dore:"AI",byou:0.2})};setTimeout(function(){MURA.iu("サンタさん来るかな","ao")},500)')
                miru("AIの口が xmas と答えると、言葉が無くてもクリスマスに替わる", zokusei(d, "data-fukei") == "xmas" and zokusei(d, "data-fukei-dore") == "AI", (zokusei(d, "data-fukei"), zokusei(d, "data-fukei-dore")))
                d = dom2("kaishi=1&demukae=nashi&ura=nashi", 2500, AIF + 'MURA.fukeiNoToi=function(){return Promise.resolve({id:null,kotae:"替えない",dore:"AI",byou:0.2})};setTimeout(function(){MURA.iu("クリスマスのことはもう忘れた","ao")},500)')
                miru("AIの口が null と答えると、言葉があっても替えない", zokusei(d, "data-fukei") in (None, "", "hare") and zokusei(d, "data-fukei-id") == "" and zokusei(d, "data-fukei-kai") == "1", (zokusei(d, "data-fukei"), zokusei(d, "data-fukei-id")))
                d = dom2("kaishi=1&demukae=nashi&ura=nashi", 3000, AIF + 'MURA.fukeiNoToi=function(){return new Promise(function(){})};setTimeout(function(){MURA.iu("今年のクリスマスは一緒だね","ao")},500)')
                miru("AIの口が1秒で返らない時は、画面の言葉の一致で替える", zokusei(d, "data-fukei") == "xmas" and zokusei(d, "data-fukei-dore") == "画面の言葉の一致", (zokusei(d, "data-fukei"), zokusei(d, "data-fukei-dore")))
                d = dom2("kaishi=1&demukae=nashi&ura=nashi", 2500, 'setTimeout(function(){MURA.iu("サンタさん来るかな","ao")},500)')
                miru("AIを使わない村（本物の道）は今の言葉の一致のまま", zokusei(d, "data-fukei-ai") in (None, "") and zokusei(d, "data-fukei-kai") is None and zokusei(d, "data-fukei") == "xmas", (zokusei(d, "data-fukei-ai"), zokusei(d, "data-fukei")))
                # 確かめ12/16の直し：さわった子は止まる・欄の相手は人が選んだ子・ユイとして入る1行
                d = dom2("kaishi=1&demukae=nashi&ura=nashi", 3200, 'setTimeout(function(){var q=MURA.murabito[2];q.x=0.5;q.saki=0.9;q.muki=1;q.joutai="aruku";MURA.erabu(q.id);window.X0=q.x;setTimeout(function(){document.getElementById("mura").setAttribute("data-ugoita",String(Math.abs(q.x-X0)>0.002))},1500)},800)')
                miru("押した（札を出した）歩いている子は、その場で止まる", zokusei(d, "data-ugoita") == "false", zokusei(d, "data-ugoita"))
                d = dom2("kaishi=1&demukae=nashi&ura=nashi", 2600, 'setTimeout(function(){MURA.erabu("tiger")},500);setTimeout(function(){MURA.iu("ゼブラ、こんにちは")},900)')
                miru("名前で呼んで話した子が、欄の相手になる", zokusei(d, "data-eranda") == "zebra" and 'placeholder="ゼブラに話す…"' in d, zokusei(d, "data-eranda"))
                d = dom2("kaishi=1&demukae=nashi&ura=nashi", 3000, 'setTimeout(function(){MURA.erabu("tiger")},500);setTimeout(function(){MURA.sekenIma()},1200)')
                miru("村人が自分から話しても、欄の相手は人が選んだ子のまま", zokusei(d, "data-eranda") == "tiger" and 'placeholder="タイガーに話す…"' in d, (zokusei(d, "data-eranda"), re.findall(r'placeholder="([^"]+)"', d)[:1]))
                miru("村の左上に「この村は、中学生のユイの箱庭です。…ユイになって村に入ってください。」", "この村は、中学生のユイの箱庭です。" in d and "今日は、ユイになって村に入ってください。" in d)
                miru("？の中に「ユイの思い出から、話してみよう」と話の種5つ・村が変わる言葉", "ユイの思い出から、話してみよう" in d and len(re.findall(r"<li>", d.split('<div class="tane">')[-1].split("</ul>")[0])) == 5 and "村が変わる言葉" in d)
                # 最初の10秒の手引き（つまずき1）
                d = dom2("kaishi=1&demukae=nashi&tebiki=1", 4200)
                miru("入って3秒、吹き出しが無ければ手引きが出る（短い2行）", zokusei(d, "data-tebiki") == "deta" and "名前</b>を呼んでみよう" in d, zokusei(d, "data-tebiki"))
                d = dom2("kaishi=1&demukae=nashi&tebiki=1", 12000)
                miru("手引きは8秒で消える", zokusei(d, "data-tebiki") == "owari", zokusei(d, "data-tebiki"))
                d = dom2("kaishi=1&demukae=nashi&tebiki=1", 4600, CL + 'setTimeout(function(){osuAtari("ao")},3800)')
                miru("さわったら手引きは消える", zokusei(d, "data-tebiki") == "kieta", zokusei(d, "data-tebiki"))
                d = dom2("kaishi=1&demukae=nashi&tebiki=1", 5000, 'setTimeout(function(){MURA.naderu("tiger")},1000)')
                miru("先にさわっていたら手引きは出ない", zokusei(d, "data-tebiki") is None, zokusei(d, "data-tebiki"))
                # 図鑑への道・？5行・帳面はアルバムの中（つまずき3）
                d = dom2("kaishi=1&demukae=nashi", 1500)
                miru("右上に「どうぶつ図鑑」へのボタン", 'id="zukan-btn" href="図鑑.html"' in d)
                miru("？は5行（話す・呼ぶ・なでる・アルバム・図鑑）", len(re.findall(r'<div id="hatena"[^>]*>(.*?)</div>', d, re.S)[0].split("<p>")) - 1 == 5 and all(("<b>" + k + "</b>") in d for k in ("話す", "呼ぶ", "なでる", "アルバム", "図鑑")))
                d = dom2("kaishi=1&demukae=nashi&ura=nashi&arubamu=1", 2600, 'setTimeout(function(){MURA.iu("きょうはいい天気だね","ao")},1200)')
                miru("話した直後にアルバムの上の段「きょう話した事」に出る（整理の前）", 'class="kyou"' in d and "きょうはいい天気だね" in d and zokusei(d, "data-mada") == "1", (zokusei(d, "data-mada"), 'class="kyou"' in d))
                # B 図鑑のカードから抜け出して村へ
                d = dom2("", 2500, page="図鑑.html")
                miru("図鑑のカードごとに「村へ行く」", d.count('class="iku"') == 3, d.count('class="iku"'))
                zk = open(os.path.join(KOKO, "図鑑.html"), encoding="utf-8").read()
                miru("カードが光って絵が抜け出し、村.html#kara=その子 へ（新しく迎えた絵も渡す）", "hikaru" in zk and "nukeru" in zk and "#hairu=1&kara=" in zk and "kara_e=" in zk)
                d = dom2("hairu=1&kara=zebra&hashi=migi", 1200)
                miru("図鑑から来た子は村の端の外から歩いて入って来る", zokusei(d, "data-kara") == "zebra" and re.search(r'id="zebra"[^>]*data-joutai="aruku"', d) is not None, zokusei(d, "data-kara"))
                d = dom2("hairu=1&kara=zebra&hashi=migi", 12000)
                miru("着いたら、その子が出迎えの一言（裏の /demukae）", zokusei(d, "data-kara-tsuita") == "zebra" and zokusei(d, "data-demukae") == "zebra", (zokusei(d, "data-kara-tsuita"), zokusei(d, "data-demukae")))
                # 伸ばした呼び方・ひらがな・声の字起こしで出そうな形（統括12/16：「アオちゃーん」で寄らなかった）
                YOBI = [["アオちゃーん","ao",True],["アオちゃ〜ん","ao",True],["アオー","ao",True],["タイガーー","tiger",True],["ゼブラー","zebra",True],["あおちゃーん","ao",True],["アオちゃああん","ao",True],["青ちゃん","ao",True],["タイガー、おいで","tiger",True],["おーい、タイガー","tiger",True],["ねえ、アオちゃん","ao",True],["ぜぶらー","zebra",True],["アオちゃんおいで","ao",True],["アオちゃんこっちおいで","ao",True],["アオちゃん","ao",True],["ゼブラ","zebra",True],
                        ["アオちゃんと遊んだよ",None,None],["アオちゃーんと遊んだ",None,None],["タイガーって強いね",None,None],["ゼブラ、元気？","zebra",False],["アオちゃーん、元気？","ao",False],["青い空だね",None,None],["こんにちは",None,None]]
                js = re.search(r"  function hitoNoNa\(m\).*?(?=  function yoru\(m\))", t, re.S).group(0)
                r = subprocess.run(["/opt/homebrew/bin/node", "-e", 'var MURABITO=[{id:"ao",namae:"アオちゃん"},{id:"tiger",namae:"タイガー"},{id:"zebra",namae:"ゼブラ"}];' + js + ';process.stdout.write(JSON.stringify(' + json.dumps([y[0] for y in YOBI], ensure_ascii=False) + '.map(function(k){var r=yobikake(k);return r?[r.m.id,r.dake]:null})))'], capture_output=True, text=True)
                kekka = json.loads(r.stdout or "[]")
                zure = [y[0] for y, k in zip(YOBI, kekka) if (k is None and y[1] is not None) or (k is not None and (y[1] is None or k != [y[1], y[2]]))]
                miru("呼びかけ：伸ばす音・ひらがな・漢字（青）でも名前と見る／「アオちゃんと…」は呼びかけにしない（声の字起こしの形も・23の言い方）", len(kekka) == len(YOBI) and not zure, zure or r.stderr[:200])
                d = dom2("kaishi=1&demukae=nashi", 9000, 'setTimeout(function(){MURA.iu("アオちゃーん","tiger")},800)')
                miru("「アオちゃーん」でアオちゃんが寄って来て一言（裏へは聞かない）", zokusei(d, "data-yotta") == "ao" and fuki_dare(d, "ao") in SG["ao"]["yobu"] and zokusei(d, "data-henji-kazu") == "0", (zokusei(d, "data-yotta"), fuki_dare(d, "ao"), zokusei(d, "data-henji-kazu")))
                d = dom2("kaishi=1&demukae=nashi", 2500, 'MURA.iu("ゼブラー、おいで","ao")')
                miru("「ゼブラー、おいで」も呼ぶ（寄って来る途中）", zokusei(d, "data-yobareta") == "zebra" and zokusei(d, "data-aite") == "zebra", zokusei(d, "data-yobareta"))
                d = dom2("kaishi=1&demukae=nashi", 7000, 'MURA.iu("ゼブラ、元気？","ao")')
                miru("「ゼブラ、元気？」はゼブラが答える（寄らずに裏へ）", zokusei(d, "data-aite") == "zebra" and zokusei(d, "data-yobareta") is None and zokusei(d, "data-henji-kazu") == "1", (zokusei(d, "data-aite"), zokusei(d, "data-henji-kazu")))
                d = dom2("kaishi=1&demukae=nashi", 3000, 'MURA.iu("アオちゃんと遊んだよ","tiger")')
                miru("「アオちゃんと…」は呼びかけにしない（タイガーが答える）", zokusei(d, "data-aite") == "tiger" and zokusei(d, "data-yobareta") is None, zokusei(d, "data-aite"))
                NADE = ('setTimeout(function(){var e=document.getElementById("tiger"),r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height*0.55;'
                        'function f(t,xx){e.dispatchEvent(new PointerEvent(t,{bubbles:true,clientX:xx,clientY:y,pointerId:1,button:0,buttons:t==="pointerup"?0:1,isPrimary:true}))}'
                        'f("pointerdown",x);[30,-30,30,-30,30].forEach(function(d){f("pointermove",x+d)});f("pointerup",x);e.dispatchEvent(new MouseEvent("click",{bubbles:true,clientX:x,clientY:y}))},800)')
                d = dom2("kaishi=1&demukae=nashi", 1900, NADE)
                miru("押したままこするとなでられる（タイガー：一言とハート）", zokusei(d, "data-nade") == "tiger" and fuki_dare(d, "tiger") in SG["tiger"]["naderu"] and 'class="haato"' in d, (zokusei(d, "data-nade"), fuki_dare(d, "tiger")))
                miru("なでた後の指離しは話しかけにしない・帳面へも裏へも行かない", zokusei(d, "data-aite") != "tiger" and zokusei(d, "data-henji-kazu") == "0" and re.search(r'id="tiger"[^>]*data-joutai="nade"', d) is not None, (zokusei(d, "data-aite"), zokusei(d, "data-henji-kazu")))
                d = dom2("kaishi=1&demukae=nashi", 2000, NADE.replace("[30,-30,30,-30,30]", "[]"))
                miru("こすらずに押すと、振り向いて「なでる」「話す」を出す（たまたま寝ていたら今まで通り起きて一言）", zokusei(d, "data-aite") == "tiger" and (zokusei(d, "data-erabu") == "tiger" or zokusei(d, "data-okosu") == "1") and zokusei(d, "data-nade") is None, zokusei(d, "data-aite"))
                d = dom2("kaishi=1&demukae=nashi&ugoki=akubi", 1300)
                miru("アオちゃんのあくび（座る→口を開ける）", zokusei(d, "data-pose") == "akubi" and zokusei(d, "data-akubi") == "1" and 'src="絵/ao_akubi.png"' in d, (zokusei(d, "data-pose"), zokusei(d, "data-akubi")))
                miru("あくびはアオちゃんだけ・ほかのしぐさより多め", 'MATE_HOKA = { ao: [["akubi", 3,' in t and "tiger_akubi" not in d and "zebra_akubi" not in d)
                # ---- 村人同士の世間話（6）----
                c, b = toru("/sekenbanashi", json.dumps({"futari": ["タイガー", "ゼブラ"], "fukei": "hare", "yokei": 1}).encode(), {"Content-Type": "application/json"})
                miru("係が世間話を取り次ぎ、形をそろえる（名前と風景だけ渡す）", c == 200 and json.loads(b)["kaiwa"][0] == {"mura": "タイガー", "kotoba": "にせの世間話1"} and seken_kita[-1] == {"futari": ["タイガー", "ゼブラ"], "fukei": "hare"}, (c, b[:100]))
                c, b = toru("/hanasu_minna", json.dumps({"hitokoto": "みんな、おはよう"}).encode(), {"Content-Type": "application/json"})
                miru("係が「みんな」への一言を取り次ぐ（3頭の返事と間）", c == 200 and [x["mura"] for x in json.loads(b)["henji"]] == ["タイガー", "ゼブラ", "アオちゃん"] and minna_kita[-1] == {"hitokoto": "みんな、おはよう"}, (c, b[:100]))
                miru("よその画面からの世間話は取り次がない", toru("/sekenbanashi", b"{}", {"Content-Type": "application/json", "Origin": "https://yoso.example"})[0] == 403)
                del todoita[:]
                d = dom2("kaishi=1&demukae=nashi&seken=600", 13000)
                ss = re.findall(r'id="fukidashi-(ao|tiger|zebra)"[^>]*>(.*?)</div>', d, re.S)
                miru("しばらく静かだと、2頭が近づいて世間話をする（台本の順に・帳面へは行かない）", zokusei(d, "data-seken-gyou") not in (None, "", "0") and any("にせの世間話" in re.sub(r"<[^>]+>", "", s) for _, s in ss) and not todoita, (zokusei(d, "data-seken"), zokusei(d, "data-seken-gyou"), len(todoita)))
                d = dom2("kaishi=1&demukae=nashi&seken=600", 9000, 'setTimeout(function(){MURA.iu("こんにちは","ao")},5200)')
                deru_ji = [re.sub(r"<[^>]+>", "", s) for s in re.findall(r'class="fukidashi deru[^"]*"[^>]*>(.*?)</div>', d, re.S)]
                miru("ユイが話すと世間話はすぐやめて、話しかけた子が答える", zokusei(d, "data-seken") == "" and zokusei(d, "data-aite") == "ao" and not any("にせの世間話" in s for s in deru_ji), (zokusei(d, "data-seken"), zokusei(d, "data-aite"), deru_ji))
                # ---- 風景が変わったら一緒に喜ぶ・みんなへ話す ----
                d = dom2("kaishi=1&demukae=nashi", 9500, 'MURA.iu("クリスマスだね","ao")')
                miru("風景が変わると、ほかの2頭も跳ねて1頭ずつ風景の一言（アオちゃんは返事を考える）", zokusei(d, "data-iwai") == "xmas" and zokusei(d, "data-iwai-ji") == "2" and fuki_dare(d, "tiger") in SG["tiger"]["fukei_xmas"] and fuki_dare(d, "zebra") in SG["zebra"]["fukei_xmas"], (zokusei(d, "data-iwai"), zokusei(d, "data-iwai-ji"), fuki_dare(d, "tiger"), fuki_dare(d, "zebra")))
                d = dom2("kaishi=1&demukae=nashi&fukei=xmas", 3000, 'MURA.iu("クリスマスだね","ao")')
                miru("同じ風景のままなら、ほかの子は騒がない", zokusei(d, "data-iwai") is None, zokusei(d, "data-iwai"))
                del minna_kita[:]
                d = dom2("kaishi=1&demukae=nashi", 8500, 'MURA.iu("みんな、おはよう","tiger")')
                miru("「みんな、…」と話すと3頭が1頭ずつ順に答える（裏の /hanasu_minna・前の吹き出しは閉じる）", zokusei(d, "data-minna") == "3" and all((fuki_dare(d, i) or "").startswith(n + "のにせの返事") for i, n in (("ao", "アオちゃん"), ("tiger", "タイガー"), ("zebra", "ゼブラ"))) and minna_kita and minna_kita[-1] == {"hitokoto": "みんな、おはよう"}, (zokusei(d, "data-minna"), [fuki_dare(d, i) for i in ("ao", "tiger", "zebra")]))
                d = dom2("osu=ao&mouichido=3000", 13500)        # 押す → 3秒聞く → もう一度押して送る
                miru("村人を押すと相手に決まる", zokusei(d, "data-aite") == "ao", zokusei(d, "data-aite"))
                miru("声が字になって届く", zokusei(d, "data-kikoeta") == "今年のクリスマスは一緒だね", (zokusei(d, "data-kikoeta"), zokusei(d, "data-mic"), zokusei(d, "data-mic-wake")))
                miru("声の言葉で風景が変わる", zokusei(d, "data-fukei") == "xmas", zokusei(d, "data-fukei"))
                m = re.search(r'class="fukidashi[^"]*"[^>]*>(.*?)</div>', d, re.S)
                miru("声に返事の吹き出し", bool(m and len(re.sub(r"<[^>]+>", "", m.group(1)).strip()) > 3), m.group(1)[:60] if m else None)
                # 3頭（アオちゃん・タイガー・ゼブラ）
                d = dom2("ura=nashi")
                for mid in MURABITO: miru("村人 %s がいて押せる" % mid, bool(re.search(r'class="murabito[^"]*" id="%s" role="button"' % mid, d)))
                d = dom2("ura=nashi", 3500, 'MURA.osu("ao");setTimeout(function(){MURA.osu("tiger")},1500)')
                miru("押す相手を切り替えられる（アオちゃん→タイガー）", zokusei(d, "data-aite") == "tiger" and len(re.findall(r'class="murabito aite"', d)) == 1, (zokusei(d, "data-aite"), len(re.findall(r'class="murabito aite"', d))))
                d = dom2("ura=nashi&mawasu=1500&shiki=nashi", 14000)
                mita, kasa = zokusei(d, "data-fuki-mita"), zokusei(d, "data-kasanari")
                miru("3頭が順に話しても吹き出しが重ならない", (mita or "0").isdigit() and int(mita) > 300 and kasa == "0", "見た%s回・重なり%s回 %s" % (mita, kasa, zokusei(d, "data-kasanari-wake")))
                # 裏の係とつなぐ（声の係が取り次ぐ）
                def fuki_no_ji(d):
                    m = re.search(r'class="fukidashi[^"]*"[^>]*>(.*?)</div>', d, re.S); return re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else None
                c, b = toru("/hanasu", json.dumps({"mura": "アオちゃん", "hitokoto": "こんにちは"}).encode(), {"Content-Type": "application/json"})
                miru("係が一言を裏へ取り次ぐ", c == 200 and json.loads(b).get("henji") == "にせの裏の返事だよ。" and todoita and todoita[-1] == {"mura": "アオちゃん", "hitokoto": "こんにちは"}, (c, b[:80], todoita[-1:]))
                miru("よその画面からの一言は取り次がない", toru("/hanasu", b'{"mura":"a","hitokoto":"b"}', {"Content-Type": "application/json", "Origin": "https://yoso.example"})[0] == 403)
                miru("裏が動いているかを聞ける", json.loads(toru("/ura")[1]).get("ok") is True)
                d = dom2("iu=こんにちは", 1300)
                miru("裏の返事を待つ間は「考え中」", zokusei(d, "data-joutai") == "kangaeru" and 'class="ten"' in d, (zokusei(d, "data-joutai"), fuki_no_ji(d)))
                d = dom2("iu=こんにちは", 7500)
                miru("裏の返事が吹き出しに出る", "にせの裏の返事だよ" in (fuki_no_ji(d) or "") and zokusei(d, "data-ura") == "1", (fuki_no_ji(d), zokusei(d, "data-ura")))
                miru("つながった時は「（仮の返事）」と出ない", "仮の返事" not in (fuki_no_ji(d) or "仮の返事"))
                miru("画面は裏の口を直に呼ばない", "8780" not in t)
                d = dom2("kaishi=1", 6500, 'MURA.iu("こんにちは","zebra")')
                miru("話しかけた村人の名前が裏へ届く", bool(todoita) and todoita[-1].get("mura") == "ゼブラ", todoita[-1:])
                # 問いを作る台（頼み5）
                TP = "問いを作る.html"; cards = json.load(open(os.path.join(KOKO, "問いのカード.json"), encoding="utf-8"))["件"]
                import collections
                miru("カードは30枚（選ぶ15・1つだけ10・帳面に無い5）", collections.Counter(c["shurui"] for c in cards) == {"erabu": 15, "hitotsu": 10, "nai": 5} and [c["ban"] for c in cards] == list(range(1, 31)))
                miru("村人は10枚ずつ", collections.Counter(c["mura"] for c in cards) == {"アオちゃん": 10, "タイガー": 10, "ゼブラ": 10})
                fids = [c["fid"] for c in cards if c["fid"]]
                miru("同じ思い出を2回使っていない・選ぶカードには似た話が付く", len(set(fids)) == 25 and all((c.get("kata") == "a" and c.get("mae")) or (c.get("kata") == "i" and c.get("nita", {}).get("setsumei")) for c in cards if c["shurui"] == "erabu"))
                ura_omoide = os.path.join(KOKO, "..", "裏", "思い出.json")
                if os.path.exists(ura_omoide):
                    OM = {m["fid"]: m["text"] for m in json.load(open(ura_omoide, encoding="utf-8"))["murabito"]["タイガー"]["omoide"]}
                    miru("カードの元の文は裏の思い出（作り物のユイの話）と同じ", all(OM.get(c["fid"]) == c["moto_bun"] for c in cards if c["fid"]))
                    OD = {m["fid"]: m["date"] for m in json.load(open(ura_omoide, encoding="utf-8"))["murabito"]["タイガー"]["omoide"]}
                    miru("言い直した事のカードは、新しい方が正解になっている", all(OD[c["fid"]] > OD[c["mae"]["fid"]] and c["bun"] == OM[c["fid"]] for c in cards if c.get("kata") == "a") and sum(1 for c in cards if c.get("kata") == "a") == 3)
                    miru("食い違いのある期末テストの話はカードにしていない", not ({"f224", "f225", "f226", "f233", "f234"} & {x for c in cards for x in (c["fid"], c.get("nita", {}).get("fid"), c.get("mae", {}).get("fid"))}))
                tp = open(os.path.join(KOKO, TP), encoding="utf-8").read()
                miru("台の画面に鍵や裏の口を埋めていない・字化けよけがある", "arepita" not in tp and "8780" not in tp and '<meta charset="utf-8">' in tp)
                c, b = toru("/toi"); miru("係がカード30枚を渡す", c == 200 and len(json.loads(b)["cards"]) == 30 and json.loads(b)["kotae"] == [])
                miru("よその画面からの問いは書き留めない", toru("/toi", json.dumps({"ban": 1, "hitokoto": "x"}).encode(), {"Content-Type": "application/json", "Origin": "https://yoso.example"})[0] == 403 and not os.path.exists(TOI_SAKI))
                def bzoku(d, na):
                    m = re.search(r"<body[^>]*>", d); m2 = re.search(na + r'="([^"]*)"', m.group(0)) if m else None; return m2.group(1) if m2 else None
                d = dom2("", 2500, 'window.__takasa=0', page=TP)
                miru("似た話の札に、見分け方が書いてある", cards[0]["nita"]["setsumei"] in d and "いつ・どこで・だれと" in d)
                miru("台を開くと1枚目のカードと村人の絵が出る", bzoku(d, "data-ban") == "1" and bzoku(d, "data-joutai") == "machi" and "1枚目／30" in d and cards[0]["bun"] in d and "ao_suwaru.png" in d and bzoku(d, "data-ayamari") == "0", (bzoku(d, "data-ban"), bzoku(d, "data-joutai")))
                d = dom2("jidou=1", 62000, page=TP)
                ken = json.load(open(TOI_SAKI, encoding="utf-8"))["件"] if os.path.exists(TOI_SAKI) else []
                miru("にせのマイクで30枚を通すと「おつかれさまでした」", bzoku(d, "data-joutai") == "owari" and bzoku(d, "data-dekita") == "30" and bzoku(d, "data-ayamari") == "0", (bzoku(d, "data-joutai"), bzoku(d, "data-ban"), bzoku(d, "data-dekita"), len(ken)))
                miru("30問が書き留められている（番号・村人・一言・元の思い出・種類・時刻）", len(ken) == 30 and all(k["ban"] == c["ban"] and k["mura"] == c["mura"] and k["fid"] == c["fid"] and k["shurui"] == c["shurui"] and k.get("kata") == c.get("kata") and k.get("mae_fid") == c.get("mae", {}).get("fid") and k.get("nita_fid") == c.get("nita", {}).get("fid") and k["hitokoto"] == "今年のクリスマスは一緒だね" and re.match(r"\d{4}-\d\d-\d\dT", k["toki"]) for k, c in zip(ken, cards)), ken[:1])
                def nokosu(n): json.dump({"件": ken[:n]}, open(TOI_SAKI, "w", encoding="utf-8"), ensure_ascii=False)
                nokosu(12); d = dom2("", 2500, page=TP)
                miru("途中でやめても続きから（12枚済み→13枚目）", bzoku(d, "data-ban") == "13" and "13枚目／30" in d, bzoku(d, "data-ban"))
                nokosu(29); d = dom2("", 4000, 'var e=document.getElementById("kotoba");e.value="手で直した一言";e.dispatchEvent(new Event("input"));document.getElementById("yoi").click()', page=TP)
                k30 = json.load(open(TOI_SAKI, encoding="utf-8"))["件"]
                miru("字を手で直して「これで良い」→ 直した字が残る", len(k30) == 30 and k30[-1]["hitokoto"] == "手で直した一言" and bzoku(d, "data-joutai") == "owari", k30[-1:])
                nokosu(29); d = dom2("", 4000, 'document.getElementById("tobasu").click()', page=TP)
                k30 = json.load(open(TOI_SAKI, encoding="utf-8"))["件"]
                miru("飛ばしたカードは印つきで残り、終わりの画面に枚数が出る", k30[-1].get("tobashita") is True and k30[-1]["hitokoto"] == "" and "飛ばしたカード 1枚" in d and bzoku(d, "data-dekita") == "29", k30[-1:])
                miru("書くたびの控えが残る", sum(1 for _ in open(TOI_SAKI + ".hikae", encoding="utf-8")) == 32)
                shutil.rmtree(toi_ba, ignore_errors=True)
                # 出迎え・覚えた事・行列（頼み4）
                c, b = toru("/demukae", json.dumps({"mura": "タイガー", "yokei": "x"}).encode(), {"Content-Type": "application/json"})
                miru("係が出迎えを取り次ぎ、形をそろえる", c == 200 and json.loads(b) == {"ok": True, "mura": "", "ji": "おかえり。待ってたよ。", "moto": "nashi"} and demukae_kita[-1] == {"mura": "タイガー"}, (c, b[:120], demukae_kita[-1:]))
                miru("よその画面からの出迎え・整理は取り次がない", toru("/seiri", b"{}", {"Content-Type": "application/json", "Origin": "https://yoso.example"})[0] == 403)
                d = dom2("kaishi=1", 6000)
                miru("開くと村人が1頭寄って来て出迎えの一言を言う", zokusei(d, "data-demukae") == "ao" and "おかえり。待ってたよ。" in (fuki_no_ji(d) or "") and demukae_kita[-1] == {"mura": "アオちゃん"}, (zokusei(d, "data-demukae"), fuki_no_ji(d), demukae_kita[-1:]))
                miru("出迎えの吹き出しも重ならない", zokusei(d, "data-kasanari") == "0", zokusei(d, "data-kasanari-wake"))
                d = dom2("kaishi=1", 9500, 'setTimeout(function(){MURA.iu("こんにちは","ao")},2500)')
                miru("出迎えの後も、ふつうに話しかけて返事が出る", zokusei(d, "data-henji-kazu") == "1" and "にせの裏の返事だよ" in (fuki_no_ji(d) or ""), (zokusei(d, "data-henji-kazu"), fuki_no_ji(d)))
                del seiri_kai[:]
                d = dom2("demukae=nashi", 8500, 'MURA.iu("いちごが好き","ao")')
                fuda = re.search(r'class="fuda[^"]*">(.*?)</div>', d, re.S)
                miru("話した後に「覚えた事」の札が出る", bool(fuda) and "アオちゃんが覚えた事" in fuda.group(1) and "いちごが好きだと聞いた" in fuda.group(1) and zokusei(d, "data-atarashii") == "1", (fuda and fuda.group(1), zokusei(d, "data-atarashii"), len(seiri_kai)))
                miru("帳面のボタンに覚えた数が出る", bool(re.search(r'id="choumen-kazu">1<', d)) and zokusei(d, "data-oboeta") == "1")
                del seiri_kai[:]
                d = dom2("demukae=nashi", 9500, 'MURA.iu("いちごが好き","ao");setTimeout(function(){document.getElementById("choumen-btn").click()},7800)')
                li = re.search(r'<li[^>]*>(.*?)</li>', d.split('<div class="tane">')[0] + d.split('<div class="tane">')[-1].split("</div>", 1)[-1], re.S)   # ？の中の話の種は除く
                miru("帳面を開くと日付・村人・一言が読める", bool(re.search(r'<div id="choumen"[^>]*class="deru"', d)) and bool(li) and "12月16日" in li.group(1) and "アオちゃん" in li.group(1) and "いちごが好きだと聞いた" in li.group(1), (li and li.group(1)))
                d = dom2("demukae=nashi", 2500, 'document.getElementById("choumen-btn").click()')
                miru("何も覚えていない時の帳面は案内の字", "まだ何も書かれていません" in d)
                d = dom2("mawasu=3000&shiki=nashi", 22000)
                hk, kw, ms = (int(zokusei(d, x) or 0) for x in ("data-henji-kazu", "data-kotowari", "data-matta-saidai"))
                miru("3秒おきに続けて話しても返事が行列にならない", hk >= 3 and kw >= 2 and 0 < ms < 6500 and zokusei(d, "data-ayamari") == "0", "返事%d回・待ってと断った%d回・一番長い待ち%dミリ秒" % (hk, kw, ms))
                d = dom2("demukae=nashi", 2500, 'MURA.iu("こんにちは","ao");setTimeout(function(){MURA.iu("ねえねえ","tiger")},1200)')
                miru("待っている間の一言は「ちょっと待って」", zokusei(d, "data-kotowari") == "1" and zokusei(d, "data-mic") == "matsu" and zokusei(d, "data-aite") == "ao", (zokusei(d, "data-kotowari"), zokusei(d, "data-mic"), zokusei(d, "data-aite")))
                nise_ura.shutdown(); nise_ura.server_close()
                miru("裏が止まっていると係は断りを返す", toru("/hanasu", json.dumps({"mura": "アオちゃん", "hitokoto": "こんにちは"}).encode(), {"Content-Type": "application/json"})[0] == 502)
                d = dom2("kaishi=1", 4000)
                miru("裏が止まっていると出迎えなしで普通に始まる", zokusei(d, "data-demukae") == "" and zokusei(d, "data-ayamari") == "0" and len(re.findall(r'class="murabito', d)) == 3, (zokusei(d, "data-demukae"), zokusei(d, "data-ayamari")))
                d = dom2("iu=こんにちは", 2500)
                miru("裏が止まっていても画面は止まらない（仮の返事に落ちる）", "こんにちは" in (fuki_no_ji(d) or "") and zokusei(d, "data-ura") == "0" and zokusei(d, "data-ayamari") == "0", (fuki_no_ji(d), zokusei(d, "data-ura")))
        finally:
            k.send_signal(signal.SIGTERM); k.wait(timeout=5)

# ---- 村人をむかえる（頼み7）：写真 → 村人の絵 → 村へ。絵の型は呼ばない（にせ：作れた／断り／遅い）----
MUKAE_HTML = os.path.join(KOKO, "村人をむかえる.html")
miru("村人をむかえる.html がある", os.path.exists(MUKAE_HTML))
if os.path.exists(MUKAE_HTML):
    mt = open(MUKAE_HTML, encoding="utf-8").read()
    miru("むかえる画面に鍵を埋めていない", "gemini-api" not in mt and "security " not in mt and not re.search(r"[A-Za-z0-9_-]{35,}", mt))
    miru("用意の絵は今あるアオちゃんの絵", 'YOUI = "絵/ao_tatsu.png"' in mt and os.path.exists(os.path.join(KOKO, "絵", "ao_tatsu.png")))
    ZUKAN_SHIKEN = tempfile.mkdtemp(); zukan_e_mae = set(os.listdir(os.path.join(KOKO, "絵", "zukan")))   # 試験は本物の 図鑑/ に書かない
    import socket; _s = socket.socket(); _s.bind(("127.0.0.1", 0)); MP = _s.getsockname()[1]; _s.close()   # 空いている番号をその場で選ぶ（ほかの役の試しとぶつからない）
    MUKAE_BA = os.path.join(KOKO, "絵", "mukae"); mae_no = set(os.listdir(MUKAE_BA)) if os.path.isdir(MUKAE_BA) else set()
    def mukae_dom(nise, hash_, matsu, page="村人をむかえる.html", shiki=None):
        d = tempfile.mkdtemp()
        try:
            u = "http://127.0.0.1:%d/%s#%s" % (MP, urllib.parse.quote(page), urllib.parse.quote(hash_, safe="=&"))
            r = subprocess.run(["/opt/homebrew/bin/node", os.path.join(KOKO, "試験", "chrome_matsu.mjs"), u, str(matsu), "-", d] + ([shiki] if shiki else []), capture_output=True, text=True, timeout=90)
            return r.stdout
        finally: shutil.rmtree(d, ignore_errors=True)
    for nise in ("ok", "dame", "osoi"):
        zukan_mae = open(os.path.join(ZUKAN_SHIKEN, "ao.json"), "rb").read() if os.path.exists(os.path.join(ZUKAN_SHIKEN, "ao.json")) else b""
        kk = subprocess.Popen([sys.executable, KAKARI], env=dict(os.environ, KOE_PORT=str(MP), KOE_URA="http://127.0.0.1:8794", KOE_MUKAE_NISE=nise, KOE_MUKAE_MATSU="3", KOE_ZUKAN=ZUKAN_SHIKEN), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(40):
                try: urllib.request.urlopen("http://127.0.0.1:%d/genki" % MP, timeout=1); break
                except Exception: time.sleep(0.1)
            if nise == "ok":
                mh = json.loads(urllib.request.urlopen("http://127.0.0.1:%d/mukae/mihon" % MP, timeout=5).read())
                miru("見本の写真の一覧が出る（アオちゃんの写真・外した物は出ない）", mh.get("ok") and len(mh["mihon"]) >= 1 and all(m.startswith("アオちゃん") for m in mh["mihon"]) and "アオちゃん_2.jpg" not in mh["mihon"], mh)
                try: c = urllib.request.urlopen("http://127.0.0.1:%d/mukae/mihon/..%%2F..%%2Fx.jpg" % MP, timeout=5).status
                except urllib.error.HTTPError as x: c = x.code
                miru("見本の外の写真は配らない", c == 404, c)
                try: c = urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:%d/mukae" % MP, data=b'{"mihon":0}', headers={"Content-Type": "application/json", "Origin": "https://yoso.example"}), timeout=5).status
                except urllib.error.HTTPError as x: c = x.code
                miru("よその画面からの写真は受け取らない", c == 403, c)
            d = mukae_dom(nise, "mihon=0&jidou=1", 7000 if nise == "osoi" else 4500)
            def mz(d, na):                  # むかえる画面の印は body に付いている
                m = re.search(r"<body[^>]*>", d); m2 = re.search(na + r'="([^"]*)"', m.group(0)) if m else None
                return m2.group(1) if m2 else None
            j, e, s = mz(d, "data-joutai"), mz(d, "data-e"), re.search(r'<div id="sumi">(.*?)</div>', d, re.S)
            if nise == "ok":
                miru("作れた時：絵が出て「村へ行く」になる", j == "dekita" and bool(re.match(r"mukae_[0-9_]+\.png$", e or "")) and mz(d, "data-ayamari") == "0", (j, e))
                d2 = mukae_dom(nise, "mukae=%s&namae=アオちゃん&shirase=1" % e, 9000, "村.html")
                miru("村へ行くと、作った絵のアオちゃんが来る（立つ絵が入れ替わる）", zokusei(d2, "data-mukae") == e and ('src="絵/mukae/%s"' % e) in d2 and zokusei(d2, "data-ayamari") == "0", zokusei(d2, "data-mukae"))
                miru("来たアオちゃんが「はじめまして」と言う", "はじめまして！アオちゃんだよ" in d2)
                miru("作れた時は隅の知らせを出さない", bool(re.search(r'<div id="mukae-sumi"></div>', d2)))
                miru("作れた時：図鑑のカードになる（名前・種類・来た日・とくちょう・元の写真）", bool(re.search(r'id="c-namae">アオちゃん<', d)) and bool(re.search(r'id="c-shurui">ねこ<', d)) and "2026年" in d and "よくあくびをする" in d and bool(re.search(r'id="c-shashin"[^>]*src="[^"]+"', d)))
                zk = json.load(open(os.path.join(ZUKAN_SHIKEN, "ao.json"), encoding="utf-8")) if os.path.exists(os.path.join(ZUKAN_SHIKEN, "ao.json")) else {}
                miru("作れた時：図鑑のファイル（1頭1つ）に残る", zk.get("e") == "絵/mukae/" + str(e) and zk.get("namae") == "アオちゃん" and zk.get("shurui") == "ねこ" and zk.get("kita_hi") and os.path.exists(os.path.join(KOKO, zk.get("shashin", "x"))), zk)
                zd = mukae_dom(nise, "", 3000, "図鑑.html")
                miru("図鑑の一覧に3頭が並ぶ（作ったアオちゃんの絵が出る）", zd.count('class="kaado"') == 3 and ('src="絵/mukae/%s"' % e) in zd and "タイガー" in zd and "シマウマ" in zd and mz(zd, "data-ayamari") == "0", zd.count('class="kaado"'))
                miru("村の3頭は3頭のまま", len(re.findall(r'class="murabito[^"]*" id="(ao|tiger|zebra)"', d2)) == 3)
            else:
                miru("%s時：用意の絵に切り替わり「村へ行く」になる" % ("断りの" if nise == "dame" else "遅い"), j == "kari" and 'src="絵/ao_tatsu.png"' in d and mz(d, "data-ayamari") == "0", (j, d.count("ao_tatsu")))
                miru("%s時：隅に小さく正直に出す" % ("断りの" if nise == "dame" else "遅い"), bool(s) and "前に作ったアオちゃんの絵" in s.group(1) and ("残高" in s.group(1) or "断り" in s.group(1) or "遅い" in s.group(1)), s.group(1) if s else None)
                zf = os.path.join(ZUKAN_SHIKEN, "ao.json")
                miru("%s時：図鑑のファイルは書かない（前の図鑑のまま）" % nise, (open(zf, "rb").read() if os.path.exists(zf) else b"") == zukan_mae, nise)
                if nise == "dame":
                    d2 = mukae_dom(nise, "mukae=kari&namae=アオちゃん", 6000, "村.html")
                    miru("用意の絵で村へ来た時も、村の隅に正直に出す", "前に作った絵で来ています" in d2 and zokusei(d2, "data-mukae") == "kari" and zokusei(d2, "data-ayamari") == "0")
        finally:
            kk.send_signal(signal.SIGTERM); kk.wait(timeout=5)
    for f in set(os.listdir(os.path.join(KOKO, "絵", "zukan"))) - zukan_e_mae:      # 試験で増えた図鑑の写真を片づける
        try: os.remove(os.path.join(KOKO, "絵", "zukan", f))
        except OSError: pass
    shutil.rmtree(ZUKAN_SHIKEN, ignore_errors=True)
    ao = open(os.path.join(KOKO, "絵", "ao_tatsu.png"), "rb").read()
    for e in (set(os.listdir(MUKAE_BA)) if os.path.isdir(MUKAE_BA) else set()) - mae_no:   # 試験で増えたにせの絵（中身がアオちゃんの絵の写しの物）だけ片づける
        f = os.path.join(MUKAE_BA, e)
        if open(f, "rb").read() == ao: os.remove(f)

print("通った %d／落ちた %d" % (tootta, len(ochita)))
for o in ochita: print("  ✗", o)
sys.exit(1 if ochita else 0)
