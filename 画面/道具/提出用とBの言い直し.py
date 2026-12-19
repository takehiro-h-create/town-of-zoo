# 12/17 13:40 作者「1、2直す」（GPTの最後の点検）。出来上がった動画の上で、字と声をその所だけ差し替える。
#   補佐の douga_mura.py・migaku.py は触らない（声は gemini_koe を呼ぶだけ）。録り直しはしない。前の版は残す。
#   1. 提出用_第5版_Sulafat_1217_1009：「14回鍛えて」→「19回鍛えて」（下の字幕・表の下の注・声）。正しい数＝結果.md 977行「この作品で19本」
#   2. 発表用B_技術_直し_Schedar_1217_1102：冒頭「さっきの『それは前の話だよ』を…」→「別の会話で、鍛える前と後を比べました。」（字幕・声）
#   場所は書き起こしと声の部品の照らし合わせ・字幕の替わり目の測りで出した（提出用 68.00〜74.33秒／B 0〜4.97秒）
import tempfile, os, sys, subprocess, time
from PIL import Image, ImageDraw, ImageFont
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
DOUGA = os.path.join(D, '..', '..', '動画'); DEKITA = os.path.join(DOUGA, '出来た物')
sys.path.insert(0, DOUGA); import gemini_koe
TMP = os.path.join(tempfile.gettempdir(), 'toz_iinaoshi'); os.makedirs(TMP, exist_ok=True)
F_JI = ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc', 25)   # 字幕と同じ（douga_mura の F_JI）
F_CHU = ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc', 18)  # 表の下の注に一番近かった字形（照らし合わせで選んだ）
BG = (22, 19, 14)

def jimaku(bun, ink_top=636):   # 下の字幕の行を、地の色で消して描き直す（白・中央・字の上端を元と同じ636に）
    im = Image.new('RGBA', (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 624, 1279, 672), fill=BG + (255,))
    bb = d.textbbox((0, 0), bun, font=F_JI); w = bb[2] - bb[0]
    d.text(((1280 - w) / 2 - bb[0], ink_top - bb[1]), bun, font=F_JI, fill=(255, 255, 255))
    p = os.path.join(TMP, 'ji_%d.png' % (abs(hash(bun)) % 100000)); im.save(p); return p

def chu_19(waku):   # 表の下の注「14回鍛えた。…」の「14」だけを「19」に（地の色で消して、同じ茶色で描く）
    a = np.array(Image.open(waku).convert('RGB')).astype(int)
    bg = tuple(int(x) for x in np.median(a[528:533, 418:450].reshape(-1, 3), axis=0))
    ink = tuple(int(x) for x in a[535:552, 424:444].reshape(-1, 3)[a[535:552, 424:444].sum(2).argmin()])
    im = Image.new('RGBA', (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((421, 532, 445, 555), fill=bg + (255,))
    bb = d.textbbox((0, 0), '19', font=F_CHU); d.text((424 - bb[0], 535 - bb[1]), '19', font=F_CHU, fill=ink)
    p = os.path.join(TMP, 'chu19.png'); im.save(p); return p

def nagasa(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)

def naosu(src, dst, overlays, koe_wav, koe_t, koe_db, kesu):
    # overlays＝[(絵, 始まり, 終わり)]・koe_wav を koe_t 秒に置く・kesu＝(始まり, 終わり) の元の音を消す（その間は声だけ）
    a = ['ffmpeg', '-v', 'error', '-y', '-i', src]
    for p, _, _ in overlays: a += ['-loop', '1', '-i', p]
    a += ['-i', koe_wav]
    f, last = [], '0:v'
    for i, (_, s, e) in enumerate(overlays):
        f.append("[%s][%d:v]overlay=0:0:shortest=1:enable='between(t,%.3f,%.3f)'[v%d]" % (last, i + 1, s, e, i)); last = 'v%d' % i
    n = len(overlays) + 1
    f.append("[0:a]volume=enable='between(t,%.3f,%.3f)':volume=0,aformat=sample_rates=44100:channel_layouts=mono[m]" % kesu)
    f.append("[%d:a]atempo=1.1,volume=%sdB,aformat=sample_rates=44100:channel_layouts=mono,adelay=%d[k]" % (n, koe_db, int(koe_t * 1000)))
    f.append("[m][k]amix=inputs=2:duration=first:normalize=0[a]")
    a += ['-filter_complex', ';'.join(f), '-map', '[%s]' % last, '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-r', '30', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '44100', '-ac', '1', dst]
    subprocess.run(a, check=True); print('できました:', dst, '%.1f秒' % nagasa(dst))

if __name__ == '__main__':
    st = time.strftime('%m%d_%H%M')
    # 1. 提出用
    src = os.path.join(DEKITA, '提出用_第5版_Sulafat_1217_1009.mp4')
    waku = os.path.join(TMP, 'waku70.png'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '70', '-i', src, '-frames:v', '1', waku], check=True)
    k1 = gemini_koe.tsukuru('Sulafat', '19回鍛えて、下がった回は、村に入れていません。')
    naosu(src, os.path.join(DEKITA, '提出用_第5版_Sulafat_%s.mp4' % st),
          [(chu_19(waku), 63.733, 74.333), (jimaku('19回鍛えて、下がった回は、村に入れていません。'), 68.0, 74.333)],
          k1, 68.04, -14.5, (68.0, 74.3))   # 大きさは前後の声に合わせた（-8.2だと6dB大きかった）
    # 2. 発表用B
    src = os.path.join(DEKITA, '発表用B_技術_直し_Schedar_1217_1102.mp4')
    k2 = gemini_koe.tsukuru('Schedar', '別の会話で、鍛える前と後を比べました。')
    naosu(src, os.path.join(DEKITA, '発表用B_技術_直し_Schedar_%s.mp4' % st),
          [(jimaku('別の会話で、鍛える前と後を比べました。'), 0.0, 4.967)], k2, 0.2, -8.2, (0.0, 4.88))   # 同上（-6だと2dB大きかった）
