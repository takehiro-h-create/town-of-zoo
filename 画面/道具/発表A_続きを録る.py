# -*- coding: utf-8 -*-
"""発表用A 作り直し（12/17 統括・作者「あなたの情報だけに詳しい友達みたいな感覚」）の録り。画面の役。
補佐の douga_mura.py を読み込んで使うだけ（書き換えない）。録る村は 録画用の声の係（8785）→ 裏の録画用の写しの係。
  python3 発表A_続きを録る.py e3,e4      … 1日目（ユイが小さな出来事を話す）と、次の日（出迎えで続きを聞かれる）
かけらは 置き場/動画/出来た物/かけら/ に e3_時刻.mp4・e4_時刻.mp4（帯つき・声なし）。つなぎは 発表A_続きをつなぐ.py。
"""
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__))
DOUGA = os.path.join(os.path.dirname(os.path.dirname(D)), '動画')
sys.path.insert(0, DOUGA)
import douga_mura as dm

PORT = os.environ.get('ROKU_PORT', '8785')
dm.MURA = 'http://127.0.0.1:%s/' % PORT
url = dm.url
MATSU_AO, FUKI = dm.MATSU_AO, dm.FUKI
HANASU = os.environ.get('E3_KOTOBA', 'アオちゃん、今日ね、数学のテストが返ってきたんだ。70点だった')
SEIRI = ("window.__s = ''; fetch('/seiri', {method:'POST', headers:{'Content-Type':'application/json'}, body:'{}'})"
         ".then(function(r){return r.text()}).then(function(t){window.__s = t || 'kara'}).catch(function(e){window.__s = 'err ' + e}); 'ok'")

BAMEN = [
    # 1日目：ユイが今日の小さな出来事を話す（出迎えは出さない）
    dict(ban='hA3', hiraku=url('村.html', '#kaishi=1&demukae=nashi'), machi=2.0, koe='', saitei=14.0,
         ugoki=[(0.05, 'KIROKU', "window.__a0 = document.getElementById('fukidashi-ao').textContent; " + FUKI),
                (0.3, "MURA.aiFukei(false)"),   # 12/17 レン君の話でAIの風景が「合格おめでとう」「卒業」に替わってしまう（12月なのに）。この場面は風景を替えない（返事はそのまま本物）
                (1.0, "D.utsu(document.getElementById('kotoba'), %s, true, 70)" % json.dumps(HANASU)),
                (4.6, "D.oshu(document.getElementById('hanasu-btn'))"),
                (5.8, 'MATSU', MATSU_AO + " && document.getElementById('fukidashi-ao').textContent !== window.__a0", 60),
                (5.85, 'KIROKU', FUKI),
                (9.0, 'MATSU', "!!document.querySelector('#fuda-tachi .fuda')", 170),   # 画面が自分で整理を頼み、「覚えた事」の札が出るまで（待ちは録らない）
                (9.05, 'KIROKU', "document.getElementById('fuda-tachi').textContent")]),
    # 図鑑から村へ：カードの「村へ行く」で開く形のまま、アオちゃんが左の端から歩いて入る（出迎えの一言は出さない）。12/17 作者「もう少し長く」
    dict(ban='hA2c', hiraku=url('村.html', '#hairu=1&kara=ao&hashi=hidari&demukae=nashi'), machi=0.2, koe='', saitei=7.0,
         ugoki=[(6.9, 'KIROKU', "document.getElementById('mura').dataset.kara + '｜' + (document.getElementById('fukidashi-ao')||{}).textContent")]),
    # 同じ形で、右の端から入る（村の中を横切って歩く所が長い）。12/17 作者「歩いていく所をもっと長く」
    dict(ban='hA2d', hiraku=url('村.html', '#hairu=1&kara=ao&hashi=migi&demukae=nashi'), machi=0.2, koe='', saitei=13.0,
         ugoki=[(12.9, 'KIROKU', "(document.getElementById('mura').dataset.karaTsuita || 'mada') + '｜' + (document.getElementById('fukidashi-ao')||{}).textContent")]),
    # 図鑑：アオちゃんのカードが一番右（12/17 図鑑.html の並びを替えた）。カードを光らせ「村へ行く」→ 右へ抜け出す（村では右の端から入る＝hA2d）
    dict(ban='hA2z', hiraku=url('図鑑.html'), machi=1.0, koe='', saitei=5.2,
         ugoki=[(0.3, "D.waku(document.getElementById('kaado-ao'))"),
                (2.4, "D.oshu(document.querySelector('#kaado-ao .iku'))"),
                (5.1, 'KIROKU', "document.body.dataset.dete + '｜' + [].map.call(document.querySelectorAll('#narabi .kaado'), function (k) { return k.id; }).join(',')")]),
    # 次の日：ユイは何も言わない。村を開くと、アオちゃんが出迎えで続きを聞く
    dict(ban='hA4', mae_ls={'mura_demukae': '0'}, hiraku=url('村.html', '#hairu=1'), machi=0.3, koe='', saitei=13.0,
         ugoki=[(0.6, 'MATSU', MATSU_AO, 60),
                (0.65, 'KIROKU', FUKI)]),
]

if __name__ == '__main__':
    erabi = sys.argv[1] if len(sys.argv) > 1 else 'hA3,hA4'
    dm.BAMEN5.extend(BAMEN)
    sys.argv = [sys.argv[0], '--dai', '5', '--fuda-nashi', '--bamen', erabi, '--na', '試し_発表A_続き_かけら.mp4']
    dm.main()
