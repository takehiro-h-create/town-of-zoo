# 「見る村」をリポジトリの docs/ に作る。サーバー・頭脳なしの静的ページ（GitHub Pages）。
#   元の 画面/ は読むだけ。docs の中だけ書く。返事は本物の頭脳が実際に返した記録だけ（録画の写し_1217 の帳面・録画の時の字の記録）。
import os, json, shutil, re
from PIL import Image
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))  # リポジトリの一番上
SRC = os.path.join(G, '画面'); DOCS = os.path.join(G, 'docs')
HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.isdir(DOCS): shutil.rmtree(DOCS)          # docs は毎回この道具だけが作る
os.makedirs(os.path.join(DOCS, '道具'))

# 1. 絵：使う物だけ、携帯で重くない大きさに（立ち姿 512→256・パレット化／風景 →1024幅）
ZUKAN = json.load(open(os.path.join(SRC, '図鑑', 'ao.json'), encoding='utf-8'))
iru_mukae, iru_shashin = os.path.basename(ZUKAN['e']), os.path.basename(ZUKAN['shashin'])
def chiisaku(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True); im = Image.open(src)
    if src.lower().endswith('.png'):
        im = im.convert('RGBA'); im.thumbnail((256, 256), Image.LANCZOS)
        im.quantize(colors=256, method=Image.Quantize.FASTOCTREE).save(dst, optimize=True)
    else:
        im = im.convert('RGB'); im.thumbnail((1024, 1024), Image.LANCZOS); im.save(dst, 'JPEG', quality=78, optimize=True, progressive=True)
for f in os.listdir(os.path.join(SRC, '絵')):
    p = os.path.join(SRC, '絵', f)
    if os.path.isfile(p) and f.lower().endswith(('.png', '.jpg')): chiisaku(p, os.path.join(DOCS, '絵', f))
shutil.copy(os.path.join(SRC, '絵', '一覧.js'), os.path.join(DOCS, '絵', '一覧.js'))
chiisaku(os.path.join(SRC, '絵', 'mukae', iru_mukae), os.path.join(DOCS, '絵', 'mukae', iru_mukae))
for f in [iru_shashin, 'tiger_shashin.jpg', 'zebra_shashin.jpg']: chiisaku(os.path.join(SRC, '絵', 'zukan', f), os.path.join(DOCS, '絵', 'zukan', f))
for f in ['道の表.json', 'しぐさの一言.json', '風景の表.json']: shutil.copy(os.path.join(SRC, '道具', f), os.path.join(DOCS, '道具', f))

# 2. 図鑑（声の係の /zukan と同じ中身）・アルバム（提出用の 裏/思い出.json＝作り物のユイの思い出）
HAJIME = {"ao": {"id": "ao", "no": 1, "namae": "アオちゃん", "shurui": "ねこ", "e": "絵/ao_tatsu.png", "shashin": "絵/zukan/ao_shashin.jpg", "kita_hi": "2026-12-16", "tokuchou": "よくあくびをする"},
          "tiger": {"id": "tiger", "no": 2, "namae": "タイガー", "shurui": "トラ", "e": "絵/tiger_tatsu.png", "shashin": "絵/zukan/tiger_shashin.jpg", "kita_hi": "2026-12-16", "tokuchou": "やさしい、みんなのお姉さん"},
          "zebra": {"id": "zebra", "no": 3, "namae": "ゼブラ", "shurui": "シマウマ", "e": "絵/zebra_tatsu.png", "shashin": "絵/zukan/zebra_shashin.jpg", "kita_hi": "2026-12-16", "tokuchou": "ちょっといじわる。でも本当はみんなが好き"}}
import importlib.util
sp = importlib.util.spec_from_file_location('koe', os.path.join(SRC, '道具', '声の係.py'))
src_koe = open(os.path.join(SRC, '道具', '声の係.py'), encoding='utf-8').read()
m = re.search(r'ZUKAN_HAJIME\s*=\s*(\{.*?\n\})', src_koe, re.S)          # 元の初めの形をそのまま使う（字を写し直さない）
if m: HAJIME = eval(m.group(1))
ken = []
for i in ['ao', 'tiger', 'zebra']:
    d = dict(HAJIME[i])
    if i == 'ao': d.update({k: ZUKAN[k] for k in ['e', 'shashin', 'namae', 'shurui', 'kita_hi', 'tokuchou'] if k in ZUKAN})
    ken.append(d)
om = json.load(open(os.path.join(G, '裏', '思い出.json'), encoding='utf-8'))['murabito']; om = next(iter(om.values()))['omoide']
arubamu = [{"fid": x.get("fid"), "hi": x.get("date", ""), "ji": x.get("text", ""), "tsuika": bool(x.get("tsuika"))} for x in om]

# 3. 返事の記録（本物の頭脳の出力だけ）。kiroku.json は ここで選んだ行を 元の記録から引いて作る（字を手で写さない）
SHI = os.environ.get('TOZ_KIROKU_DIR', '録画の写し')  # 録画用の写しの係の帳面の置き場（公開版には入れていない）
KAKERA = os.environ.get('TOZ_KAKERA_DIR', 'かけら')  # 録画の時の吹き出しの記録の置き場（公開版には入れていない）
import glob
choumen = {}
for d in sorted(glob.glob(os.path.join(SHI, '戻す前の控え_*'))) + [SHI]:
    p = os.path.join(d, '会話帳面.jsonl')
    if os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            try: r = json.loads(l); choumen[(r['mura'], r['hitokoto'])] = r
            except Exception: pass
ji_d1 = json.load(open(os.path.join(KAKERA, '字_220531.json'), encoding='utf-8'))['d1']   # 12/16 22:05 の録画（本物の頭脳）の吹き出しの字
def d1(n, mae=''):
    s = ji_d1[n]; s = s.split('｜', 1)[1] if '｜' in s else s; s = s.split(' ／ ')[0]
    assert s.startswith('ao：'); return s[3:]
TOI = [   # (村人, ユイの一言, 返事の出どころ)
    ('アオちゃん', 'アオちゃん、好きな飲み物はホットココアなんだ', ('d1', 1)),
    ('アオちゃん', 'それは前の話だよ、今は抹茶ラテだよ', ('d1', 2)),
    ('アオちゃん', '今年のクリスマスは、アオちゃんと一緒だね', ('d1', 3)),
    ('アオちゃん', 'アオちゃん、聞いて！今日ね、レン君と一緒に帰ってきたんだ！', 'choumen'),
    ('アオちゃん', 'アオちゃん雨が降り出しちゃったよ。', 'choumen'),
    ('アオちゃん', 'アオちゃん、聞いてよ。今日、部活に楽譜を忘れて、先輩に借りたんだ', 'choumen'),
    ('タイガー', '今日は寒いね', 'choumen'),
]
kiroku = []
for mura, toi, de in TOI:
    if de == 'choumen':
        r = choumen[(mura, toi)]; kiroku.append({"mura": mura, "toi": toi, "henji": r['henji'], "toki": r['ts'][:16].replace('T', ' '), "doko": "録画用の写しの帳面"})
    else:
        kiroku.append({"mura": mura, "toi": toi, "henji": d1(de[1]), "toki": "2026-12-16 22:05", "doko": "録画の時の吹き出しの記録"})
# 12/19「奇跡の日」：話すほど育つ記憶（連想ハッシュ）。12/18 に一度だけ教えた呼び名を、12/19 の本物の村で聞いた時の帳面の行と、その時1番に来た思い出の行（作り物のユイの思い出）
KI_DIR = os.environ.get('TOZ_KISEKI_DIR', '村の帳面')   # 村の帳面と思い出の置き場（公開版には入れていない）
KI_CHOU = os.path.join(KI_DIR, '会話帳面.jsonl'); KI_OMOI = os.path.join(KI_DIR, '思い出.json')
ki = [json.loads(l) for l in open(KI_CHOU, encoding='utf-8') if '"2026-12-19T11:26:49.281-アオちゃん"' in l][0]
ki_o = [x for x in json.load(open(KI_OMOI, encoding='utf-8'))['murabito']['アオちゃん']['omoide'] if x.get('kotae') == '奇跡の日'][0]
assert ki['hitokoto'] == 'ねえ、奇跡の日って何の日だっけ？' and ki_o['date'] == '2026-12-18'
kiroku.append({"mura": "アオちゃん", "toi": ki['hitokoto'], "henji": ki['henji'], "toki": ki['ts'][:16].replace('T', ' '), "doko": "返事＝本物の村の帳面（前の日に一度だけ教えた呼び名）・雪に替わる材料＝その時1番に来た思い出の行",
               "hash_omoide": ki_o['text'], "sodatsu": True})
demukae = {"アオちゃん": {"ji": d1(0), "toki": "2026-12-16 22:05", "doko": "録画の時の吹き出しの記録"}}
# 「ある日の会話→次の日の出迎え」：発表用Aと同じ回（12/17 13:01）の本物の対だけ。3つの記録が食い違えば作らずに止める
T_DIR = os.path.join(SHI, '戻す前の控え_20261217_130156')
t_ch = json.loads(open(os.path.join(T_DIR, '会話帳面.jsonl'), encoding='utf-8').readline())                  # 話した事と、その時の返事
t_se = json.loads(open(os.path.join(T_DIR, '整理_AIの答え.jsonl'), encoding='utf-8').readline())             # 思い出に整理した答え
t_ji = json.load(open(os.path.join(KAKERA, '字_130105.json'), encoding='utf-8'))                             # 同じ回の画面の吹き出し（hA3=その日・hA4=次の日）
t_oboe = t_se['答え']['jijitsu'][0]['text']
assert t_ji['hA3'][1] == 'ao：' + t_ch['henji'], '返事が吹き出しと食い違う'
assert t_ji['hA3'][2] == 'アオちゃんが覚えた事' + t_oboe, '覚えた事が吹き出しと食い違う'
assert t_ji['hA4'][0].startswith('ao：')
tsuzuki = {"mura": t_ch['mura'], "toi": t_ch['hitokoto'], "henji": t_ch['henji'], "hi": t_se['答え']['jijitsu'][0]['hi'], "oboeta": t_oboe,
           "demukae": t_ji['hA4'][0][3:], "toki": t_ch['ts'][:16].replace('T', ' '),
           "doko": "録画用の写しの帳面（戻す前の控え_20261217_130156/会話帳面.jsonl 1行目）＋整理の答え（同じ控えの 整理_AIの答え.jsonl 1行目）＋その回の吹き出しの記録（字_130105.json）"}
for k in kiroku:
    if k['toi'] == tsuzuki['toi']: k.update(henji=tsuzuki['henji'], toki=tsuzuki['toki'], doko='録画用の写しの帳面')   # 同じ言葉は、この回の返事にそろえる
json.dump({"zukan": ken, "arubamu": arubamu, "kiroku": kiroku, "demukae": demukae, "tsuzuki": tsuzuki}, open(os.path.join(DOCS, 'kiroku.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(DOCS, 'kiroku.js'), 'w', encoding='utf-8').write('window.MIRU_KIROKU = ' + json.dumps({"zukan": ken, "arubamu": arubamu, "kiroku": kiroku, "demukae": demukae, "tsuzuki": tsuzuki}, ensure_ascii=False) + ';\n')

# 4. 頁：村・図鑑は元のままに、頭に「見る村」の差し込み（miru.js）を1行足すだけ
for na in ['村.html', '図鑑.html']:
    t = open(os.path.join(SRC, na), encoding='utf-8').read()
    t = t.replace('<head>', '<head>\n<script src="kiroku.js"></script><script src="miru.js"></script>', 1)
    t = t.replace('href="はじまり.html"', 'href="index.html"').replace('location.replace("はじまり.html")', 'location.replace("index.html")')   # 始まりの映像は公開版に無い→入口へ（12/19 Codex A01）
    assert 'href="はじまり.html"' not in t and 'location.replace("はじまり.html")' not in t
    assert 'miru.js' in t
    open(os.path.join(DOCS, na), 'w', encoding='utf-8').write(t)
shutil.copy(os.path.join(G, 'README_絵', 'tsukau_hodo_sodatsu.png'), os.path.join(DOCS, '絵', 'tsukau_hodo_sodatsu.png'))   # 奇跡の日の再生の後に出す図（README と同じ）
for f in ['miru.js', 'index.html']: shutil.copy(os.path.join(HERE, f), os.path.join(DOCS, f))
open(os.path.join(DOCS, '.nojekyll'), 'w').close()
tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(DOCS) for f in fs)
print('できました', DOCS, '%.1fMB' % (tot / 1e6), '返事の記録', len(kiroku), '件')
for k in kiroku: print(' ', k['mura'], '｜', k['toi'], '→', k['henji'])
print('続き：', tsuzuki['toi'], '→', tsuzuki['henji'], '／覚えた事', tsuzuki['oboeta'], '／次の日', tsuzuki['demukae'])
