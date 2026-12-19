# -*- coding: utf-8 -*-
"""発表用A 作り直し（12/17）のつなぎ。画面の役。補佐の migaku.py を読み込んで使うだけ（書き換えない）。
  python3 発表A_続きをつなぐ.py hA3_時刻.mp4 hA4_時刻.mp4 返事の秒 出迎えの秒 札の秒
並び：TZ 7秒 → 写真→村人→図鑑 8秒 → 1日目 10秒 → 次の日 15秒 → クリスマス 18秒（合わせて58秒前後）
声は Sulafat（取り置きがあれば送らない）。会話は読み直さない：村人の言葉は吹き出しの字で見せる。
"""
import tempfile, os, sys, subprocess, time
D = os.path.dirname(os.path.abspath(__file__))
DOUGA = os.path.join(os.path.dirname(os.path.dirname(D)), '動画')
sys.path.insert(0, DOUGA)
import migaku as mg
mg.TMP = os.path.join(tempfile.gettempdir(), 'toz_migaku_hA')
DEKITA = os.path.join(DOUGA, '出来た物'); K = mg.K
TZ = os.path.join(DEKITA, '発表用A_TZつき_ユイのある日_Sulafat_1217_1036.mp4')
S = dict(gemini='Sulafat', hayasa=1.1, koe_db=-8.2)
E3_JI = '聞いて！今日ね、レン君と一緒に帰ってきたんだ！'   # 12/17 12:47 作者「〇〇君と一緒に帰ってきた」に差し替え（前＝'今日ね、数学のテストが返ってきたんだ。70点だった'）   # 大きな字は1行に入る長さ（呼びかけの「アオちゃん、」だけ省く）
E3_YUI = os.environ.get('E3_KOTOBA', 'アオちゃん、今日ね、数学のテストが返ってきたんだ。70点だった')

def bamen(e3, e4, e3y, e4y, e3f):
    # e3y・e4y＝録りの中で、アオちゃんの返事（出迎え）が出た秒。そこから寄る
    return {
     'hA2写真': dict(S, src='v2_211517_fudanashi.mp4', zenmen=True, kiri=[(0.5, 5.2, 1)],   # 写真→イラストのカードまで（図鑑は下の録り直しに替えた）
        koe=[(0.1, '写真1枚から、うちの子がイラストの村人に。')],
        oto=[('pon.wav', 2.05, 0.5, None)]),
     # 図鑑：アオちゃんのカードが一番右（12/17 作者「カードが一番右にあればいいのにね」・図鑑.html の並びを替えて8784で録り直し）→ 右へ抜け出す → 村の右の端から入る
     'hA2図鑑': dict(S, src='hA2z_122310.mp4', zenmen=True, kiri=[(0.3, 5.15, 1)],
        koe=[(0.1, '図鑑にカードが出来て、村へ送り出します。')]),
     # 1日目（10秒）：飼い猫に話しかけるように、ユイが今日の小さな事を言う → アオちゃんの返事 → 「覚えた事」の札＝アルバムに1枚増える
     #   e3y＝返事が出た秒・e3f＝札が出た秒（録りの中）
     # 図鑑から村へ：同じ録りの続き（v3a_211517）で、アオちゃんが村の端から歩いて入る所をゆっくり見せる（12/17 作者「もう少し長く」・吹き出しが出る前で切る）
     'hA2b村へ': dict(S, src='hA2d_121545.mp4', zenmen=True, kiri=[(1.0, 10.5, 1)],   # 12/17 12:2x もっと長く：右の端から村の中ほどを横切って歩く録り（8784・等速・出迎えなし）   # 前の録りは歩く所が1秒しかなかったので、8784で録り直した物（等速・出迎えなし）
        koe=[], oto=[('kaze_tori.wav', 0.0, 0.5, (8.5, 9.5))]),
     'hA3一日目': dict(S, src=e3, zenmen=True, kiri=[(e3y - 4.8, e3y + 5.9, 1)],
        yori=[(4.6, 5.3, 7.3, 7.8, (0, 110, 620)), (e3f - e3y + 4.9, e3f - e3y + 5.5, 30, 31, (0, 0, 560))], waku=(0, 0, 560),
        koe=[(e3f - e3y + 3.8, '話した事が、思い出になって残ります。')],
        ookiji=[(0.0, 1.6, '題', 'ある日。'), (0.9, 4.6, 'ユイ', E3_JI)],
        oto=[('kaze_tori.wav', 0.0, 0.6, (9.7, 10.7)), ('pon.wav', e3f - e3y + 4.8, 0.35, None)]),
     # 次の日（15秒）：ユイは何も言わない。村を開くと、アオちゃんから先に話の続き
     'hA4次の日': dict(S, src=e4, zenmen=True, kiri=[(0, 0.1, 1 / 30), (0, e4y + 2.5, 1)],   # 12/17 12:2x 止めを短く：字が出きって（録りの約2.0秒）から1.5秒で次へ   # 出迎えの間だけ少しゆっくり（読める長さ）
        yori=[(4.2, 4.9, 6.0, 6.5, (0, 90, 600))],
        koe=[(0.5, 'ユイは、まだ何も言っていません。')],
        ookiji=[(0.0, 2.8, '題', '次の日。')],
        oto=[('kaze_tori.wav', 0.0, 0.6, (5.8, 6.5)), ('suzu_chime.wav', e4y + 3.0, 0.2, None)]),
     'hAクリスマス': dict(S, src='d1_220531.mp4', zenmen=True, kiri=[(22.3, 26.0, 1), (26.0, 31.0, 0.8), (31.0, 35.5, 1)],   # 頭の前の吹き出し（抹茶ラテ）が残る所は切る
        yori=[(10.1, 10.9, 30, 31, (0, 250, 580))], waku=(0, 150, 580),
        koe=[(3.9, 'クリスマスの言葉に反応して、村がクリスマスに。')], ookiji=[(0.0, 1.5, '題', '12月25日。'), (0.5, 3.4, 'ユイ', '今年のクリスマスは、アオちゃんと一緒だね'), (3.9, 5.8, '題', 'クリスマスの言葉に反応して、'), (5.8, 7.9, '題', '村がクリスマスに。')],   # 1行に入らないので2つに分けて、声に合わせて出す／   # 切り替わりの訳を見せる（12/17 作者）
        oto=[('kaze_tori.wav', 0.0, 0.6, (3.2, 4.2)), ('suzu_chime.wav', 4.2, 0.4, None), ('suzu_shan.wav', 5.4, 0.26, None),
             ('suzu_shan.wav', 7.0, 0.2, None), ('suzu_shan.wav', 8.6, 0.16, None)]),
    }

def tz_ji(bun):                  # TZの下の方に重ねる字（1280x720の透明な絵）
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(mg.FONT, 44); im = Image.new('RGBA', (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = d.textlength(bun, font=f)
    d.rounded_rectangle((640 - w / 2 - 34, 462, 640 + w / 2 + 34, 548), 26, fill=(255, 250, 240, 235), outline=(91, 63, 42, 255), width=4)
    d.text((640 - w / 2, 480), bun, font=f, fill=(91, 63, 42))
    p = os.path.join(mg.TMP + '_tzji_%d.png' % (abs(hash(bun)) % 10000)); im.save(p); return p

def main():
    e3, e4 = sys.argv[1], sys.argv[2]; e3y, e4y, e3f = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    erabi = sys.argv[6].split(',') if len(sys.argv) > 6 else None
    mg.BAMEN.update(bamen(e3, e4, e3y, e4y, e3f))
    for na in ['hA2写真', 'hA2図鑑', 'hA2b村へ', 'hA3一日目', 'hA4次の日', 'hAクリスマス']:
        if not erabi or na in erabi: mg.tsukuru(na)
    tmp = mg.TMP + '_tz.mp4'
    # 頭のTZに、2026の訳を字で重ねる（12/17 作者「最初に2026の説明が欲しい」）。終わりの絵を1秒止めて読む間を作る
    j1, j2 = tz_ji('T＝アルファベットの20番目　Z＝26番目'), tz_ji('Town of Zoo の頭文字 T・Z ＝ 2026')
    import gemini_koe   # 字に合わせて読む声（12/17 作者「最初声も入れて」）
    j3 = tz_ji('うちの子との思い出が、会話になる。')   # 12/17 12:52 作者「GPTの『うちの子との思い出が、会話になる。』最初に入れて」
    v3 = gemini_koe.tsukuru('Sulafat', 'うちの子との思い出が、会話になる。')
    v1, v2 = gemini_koe.tsukuru('Sulafat', 'Tはアルファベットの20番目、Zは26番目。'), gemini_koe.tsukuru('Sulafat', 'タウン・オブ・ズー、にせんにじゅうろく。')   # 書き起こしで英語読み（Zu・トゥエンティ）だったので読みで送る
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', TZ, '-loop', '1', '-i', j1, '-loop', '1', '-i', j2, '-i', v1, '-i', v2, '-loop', '1', '-i', j3, '-i', v3, '-filter_complex',
                    "[0:v]trim=0:7.0,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=5.3[b];[b][1:v]overlay=0:0:enable='between(t,2.9,7.1)'[c];[c][2:v]overlay=0:0:enable='between(t,7.2,9.6)'[d];[d][5:v]overlay=0:0:enable='between(t,9.6,12.3)',format=yuv420p[v];"
                    "[0:a]atrim=0:7.0,asetpts=PTS-STARTPTS,afade=t=out:st=6.0:d=1.0,apad=pad_dur=5.3,aformat=sample_rates=44100:channel_layouts=mono[m];"
                    "[3:a]atempo=1.1,volume=-8.2dB,aformat=sample_rates=44100:channel_layouts=mono,adelay=2850[k1];[4:a]atempo=1.1,volume=-8.2dB,aformat=sample_rates=44100:channel_layouts=mono,adelay=7200[k2];[6:a]atempo=1.1,volume=-8.2dB,aformat=sample_rates=44100:channel_layouts=mono,adelay=9700[k3];"
                    "[m][k1][k2][k3]amix=inputs=4:duration=first:normalize=0[a]",
                    '-map', '[v]', '-map', '[a]', '-t', '12.3', '-c:v', 'libx264', '-crf', '18', '-r', '30', '-c:a', 'aac', '-ar', '44100', '-ac', '1', tmp], check=True)
    if not os.path.exists(os.path.join(K, 'migaku_hA5携帯.mp4')): subprocess.run([sys.executable, os.path.join(D, '発表A_携帯から.py')], check=True)
    parts = [tmp] + [os.path.join(K, 'migaku_%s.mp4' % na) for na in ['hA2写真', 'hA2図鑑', 'hA2b村へ', 'hA3一日目', 'hA4次の日', 'hA5携帯', 'hAクリスマス']]   # 携帯から（12/17 作者の携帯の画面写真）
    fc = ''.join('[%d:v]fps=30,format=yuv420p,setsar=1[v%d];[%d:a]aformat=sample_rates=44100:channel_layouts=mono[a%d];' % (i, i, i, i) for i in range(len(parts)))
    fc += ''.join('[v%d][a%d]' % (i, i) for i in range(len(parts))) + 'concat=n=%d:v=1:a=1[v][a]' % len(parts)
    out = os.path.join(DEKITA, '発表用A_続きを聞く_Sulafat_%s.mp4' % time.strftime('%m%d_%H%M'))
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for p in parts: cmd += ['-i', p]
    subprocess.run(cmd + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '160k', out], check=True)
    L = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
    print('できました:', out, '%.1f秒' % L)

if __name__ == '__main__':
    main()
