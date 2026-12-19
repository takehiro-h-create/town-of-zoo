#!/usr/bin/env python3
"""携帯の受け口（12/18 作者「QRで入れる形にして」）。
村人をむかえる画面に出るQRを携帯で読むと、携帯の写真をこのMacへ送れる。
・会社のWi-Fiに見せるのは、この受け口（写真を1枚受けるだけ）だけ。村の画面(8781)・声の係(8780)は今まで通りこのMacの中だけ。
・QRには起動のたびに変わる合言葉が入っている。合言葉の無い送りは断る。1枚 15MB まで。
・届いた写真は 絵/元/むかえ/携帯_◯.jpg に置き、このMacの中から（127.0.0.1）だけ取り出せる。
  python3 道具/携帯の受け口.py        （8790番で待つ）
"""
import os, sys, io, json, time, secrets, socket, base64, subprocess
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

KOKO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OKIBA = os.path.join(KOKO, "絵", "元", "むかえ")
BAN = 8790
_AF = os.path.join(OKIBA, ".aikotoba")     # 合言葉は今日のあいだ同じ（受け口を立て直しても、出ているQRがそのまま使える）
try: AIKOTOBA = open(_AF).read().strip() if time.strftime("%Y%m%d", time.localtime(os.path.getmtime(_AF))) == time.strftime("%Y%m%d") else ""
except OSError: AIKOTOBA = ""
if not AIKOTOBA:
    AIKOTOBA = secrets.token_urlsafe(9); os.makedirs(OKIBA, exist_ok=True); open(_AF, "w").write(AIKOTOBA)
SAIDAI = 15 * 1024 * 1024
saigo = {"ban": 0, "michi": ""}           # 最後に届いた写真。番号＝届いた時刻(ミリ秒)＝受け口を立て直しても前より小さくならない（12/18 立て直しで番号が0に戻り、届いた写真が画面に出なかった）
def _saigo_wo_yomu():
    try:
        fs = sorted(f for f in os.listdir(OKIBA) if f.startswith("携帯_") and f.endswith(".jpg"))
        if fs: m = os.path.join(OKIBA, fs[-1]); saigo.update(ban=int(os.path.getmtime(m) * 1000), michi=m)
    except OSError: pass
_saigo_wo_yomu()


def jibun_no_ip():
    for i in ("en0", "en1"):
        try:
            a = subprocess.run(["/usr/sbin/ipconfig", "getifaddr", i], capture_output=True, text=True, timeout=3).stdout.strip()
            if a: return a
        except Exception: pass
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try: s.connect(("192.168.0.1", 1)); return s.getsockname()[0]
    finally: s.close()


def url():
    return "http://%s:%d/?k=%s" % (jibun_no_ip(), BAN, AIKOTOBA)


def qr_svg(s):
    import qrcode, qrcode.image.svg
    b = io.BytesIO(); qrcode.make(s, image_factory=qrcode.image.svg.SvgPathFillImage, box_size=12, border=2).save(b); return b.getvalue()


KEITAI = """<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>うちの子を村へ</title><style>
body{margin:0;font-family:-apple-system,'Hiragino Sans',sans-serif;background:#2a2e48;color:#fff;text-align:center;padding:24px 16px}
h1{font-size:24px;margin:8px 0 18px}
label{display:block;margin-bottom:14px;background:#e2574c;color:#fff;font-size:24px;font-weight:800;padding:22px 0;border-radius:16px;box-shadow:0 5px 0 #a8372e}
#mi{max-width:100%;max-height:45vh;border-radius:12px;margin-top:18px;display:none}
label.ni{background:#3d8bd9;box-shadow:0 5px 0 #2a5f96} .kotsu{font-size:15px;color:#cfd3e8;line-height:1.6;margin:4px 0} #ji{font-size:20px;margin-top:18px;line-height:1.6}
</style></head><body>
<h1>🐾 うちの子を村へ</h1>
<label>📷 写真を選ぶ<input class="f" type="file" accept="image/*" hidden></label>
<label class="ni">📸 いま撮る<input class="f" type="file" accept="image/*" capture="environment" hidden></label>
<p class="kotsu">写真が見つからない時：LINEやアルバムのアプリで写真を開き「保存」してから選んでね。<br>その子が近くにいれば「いま撮る」でOK。</p>
<img id="mi" alt=""><div id="ji">犬や猫の写真を1枚えらんでね。<br>えらぶと、すぐ村の画面へ届きます。</div>
<script>
var K=new URLSearchParams(location.search).get("k")||"";
document.querySelectorAll(".f").forEach(function(x){x.addEventListener("change",function(){
  var f=this.files[0]; if(!f) return; var ji=document.getElementById("ji"), mi=document.getElementById("mi");
  var u=URL.createObjectURL(f), im=new Image();
  im.onload=function(){ var r=Math.min(1,1600/Math.max(im.width,im.height)), c=document.createElement("canvas");
    c.width=Math.round(im.width*r); c.height=Math.round(im.height*r); c.getContext("2d").drawImage(im,0,0,c.width,c.height);
    mi.src=u; mi.style.display="block"; ji.textContent="送っています…";
    c.toBlob(function(b){ fetch("/okuru?k="+encodeURIComponent(K),{method:"POST",headers:{"Content-Type":"image/jpeg"},body:b})
      .then(function(r){ ji.innerHTML = r.ok ? "✅ 届きました！<br>村の画面を見てね。" : "届きませんでした。村の画面のQRを、もう一度読んでね。"; })
      .catch(function(){ ji.textContent="届きませんでした。会社のWi-Fiにつながっているか見てね。"; }); },"image/jpeg",0.9); };
  im.onerror=function(){ ji.textContent="この写真は読めませんでした。ほかの写真をえらんでね。"; };
  im.src=u; });});
</script></body></html>"""


class Uke(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def uchi(self):                         # このMacの中からの頼みか
        return self.client_address[0] in ("127.0.0.1", "::1")

    def kaesu(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, str): body = body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if self.uchi(): self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1:8781")
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path == "/" and q.get("k", [""])[0] == AIKOTOBA: return self.kaesu(200, KEITAI, "text/html; charset=utf-8")
        if self.uchi():
            if u.path == "/qr": return self.kaesu(200, qr_svg(url()), "image/svg+xml")
            if u.path == "/todoita":         # ?ban=前に受けた番号 → 新しい写真があれば中身を返す
                mae = int((q.get("ban", ["0"])[0] or "0"))
                if saigo["ban"] > mae and os.path.exists(saigo["michi"]):
                    d = base64.b64encode(open(saigo["michi"], "rb").read()).decode()
                    return self.kaesu(200, json.dumps({"ban": saigo["ban"], "shashin": "data:image/jpeg;base64," + d}))
                return self.kaesu(200, json.dumps({"ban": saigo["ban"]}))
        return self.kaesu(404, "{}")

    def do_POST(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path != "/okuru" or q.get("k", [""])[0] != AIKOTOBA: return self.kaesu(403, "{}")
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > SAIDAI: return self.kaesu(413, "{}")
        b = self.rfile.read(n)
        try:
            from PIL import Image
            im = Image.open(io.BytesIO(b)); im.verify()
        except Exception: return self.kaesu(400, "{}")
        os.makedirs(OKIBA, exist_ok=True)
        michi = os.path.join(OKIBA, "携帯_%s.jpg" % time.strftime("%Y%m%d_%H%M%S"))
        open(michi, "wb").write(b)
        saigo["ban"] = max(saigo["ban"] + 1, int(time.time() * 1000)); saigo["michi"] = michi
        return self.kaesu(200, json.dumps({"ok": True}))

    def do_OPTIONS(self):
        self.send_response(204); self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1:8781"); self.end_headers()


if __name__ == "__main__":
    print("携帯の受け口", url(), flush=True)
    ThreadingHTTPServer(("0.0.0.0", BAN), Uke).serve_forever()
