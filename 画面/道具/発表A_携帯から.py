# 発表用A「携帯からでも。」の場面（12/17 統括の頼み）：作者の携帯の画面写真2枚を、携帯の枠のまま順に見せる。声なし・字は一言だけ
# 写真の中の、作者の他のタブ（上から2段目）はぼかす・下の段（アプリの列）は切る。時刻とURL欄は残す
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
DOUGA = os.path.join(os.path.dirname(os.path.dirname(D)), '動画'); sys.path.insert(0, DOUGA)
import migaku as mg
SHASHIN = [os.path.join(DOUGA, '携帯から_1217', f) for f in ('携帯_1119_雨が降り出した.jpg', '携帯_1120_テレビの裏.jpg')]
OUT = os.path.join(DOUGA, '出来た物', 'かけら', 'migaku_hA5携帯.mp4')
NAGASA, KAWARI, FPS = 7.8, 4.0, 30            # 全体4.4秒・2.1秒で2枚目へ（0.4秒で重ねて替える・12/17 60秒に収める）

def keitai(p):
    im = Image.open(p).convert('RGB'); W, H = im.size
    tab = im.crop((0, 66, W, 128)).filter(ImageFilter.GaussianBlur(14)); im.paste(tab, (0, 66))   # 他のタブはぼかす
    im = im.crop((0, 0, W, 1036))                                                                 # 下のアプリの列は切る
    h = 516; w = round(im.width * h / im.height); im = im.resize((w, h), Image.LANCZOS)
    b = 16; waku = Image.new('RGBA', (w + 2 * b, h + 2 * b), (0, 0, 0, 0)); d = ImageDraw.Draw(waku)
    d.rounded_rectangle((0, 0, w + 2 * b - 1, h + 2 * b - 1), 34, fill=(28, 28, 32, 255))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=255)
    waku.paste(im, (b, b), m); return waku

def main():
    haikei = Image.open(SHASHIN[0]).convert('RGB').crop((0, 220, 1473, 1036)).resize((1280, 720)).filter(ImageFilter.GaussianBlur(22))
    haikei = Image.blend(haikei, Image.new('RGB', (1280, 720), (30, 26, 22)), 0.45)
    ji = mg.ookiji_e('題', '携帯からでも。')
    yui, ao = mg.ookiji_e('ユイ', 'アオちゃん、雨が降り出しちゃったよ。'), mg.ookiji_e('アオちゃん', 'テレビの裏へ逃げ込んだ時と同じだね。')   # 画面の字は小さいので大きな字でも（12/17 作者）
    k = [keitai(p) for p in SHASHIN]
    tmp = os.path.join(mg.TMP if hasattr(mg, 'TMP') else '/tmp', 'hA5'); os.makedirs(tmp, exist_ok=True)
    n = int(NAGASA * FPS)
    for i in range(n):
        t = i / FPS; s = 1.0 + 0.025 * t / NAGASA                        # ほんの少しずつ寄る
        fr = haikei.copy().convert('RGBA')
        def oku(img, a):
            w, h = round(img.width * s), round(img.height * s); im2 = img.resize((w, h), Image.LANCZOS)
            if a < 1: im2.putalpha(im2.getchannel('A').point(lambda v: int(v * a)))
            fr.alpha_composite(im2, ((1280 - w) // 2, 160 + (516 + 32 - h) // 2))
        a2 = min(1, max(0, (t - KAWARI) / 0.4))
        if a2 < 1: oku(k[0], 1.0)
        if a2 > 0: oku(k[1], a2)
        fr.alpha_composite(ji)
        if 1.0 <= t < 4.0: fr.alpha_composite(yui)
        if 4.4 <= t < NAGASA: fr.alpha_composite(ao)
        fr.convert('RGB').save(os.path.join(tmp, '%04d.png' % i))
    import gemini_koe                               # 声：やり取りを読む（Sulafat・1.1倍・-8.2dB）
    # 話しかけは呼びかける調子（「！」で作った声）・アオちゃんの返事は少し間をあけ、落ち着いた調子で作った声の台詞だけ切り出した物（12/17 作者）
    KOE = [(0.2, gemini_koe.tsukuru('Sulafat', '携帯からでも。')), (1.1, gemini_koe.tsukuru('Sulafat', 'アオちゃん！　雨が降り出しちゃったよ。')), (4.7, os.path.join(D, '音', '携帯_アオの返事.wav'))]
    ins = ['-f', 'lavfi', '-t', str(NAGASA), '-i', 'anullsrc=r=44100:cl=mono', '-i', os.path.join(D, '音', '雨_降り始め.wav')]   # 降り始めの弱い雨（自作の音・音/雨の音を作る.py）
    fc = '[2:a]atrim=0:%s,volume=0.55,afade=t=in:d=0.3,afade=t=out:st=%s:d=0.8,aformat=sample_rates=44100:channel_layouts=mono[k];' % (NAGASA, NAGASA - 0.8)
    for i, (ts, wav) in enumerate(KOE):
        ins += ['-i', wav]
        fc += '[%d:a]atempo=1.1,volume=-8.2dB,aformat=sample_rates=44100:channel_layouts=mono,adelay=%d[k%d];' % (3 + i, int(ts * 1000), i)
    fc += '[1:a][k]' + ''.join('[k%d]' % i for i in range(len(KOE))) + 'amix=inputs=%d:duration=first:normalize=0[a]' % (2 + len(KOE))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png')] + ins +
                   ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '44100', '-ac', '1', '-t', str(NAGASA), OUT], check=True)
    print('できました:', OUT)

if __name__ == '__main__':
    main()
