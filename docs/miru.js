// 見る村（公開版）：サーバーも頭脳も無い静的ページで、村と図鑑をそのまま動かすための差し込み。
// ・返事は、Mac の頭脳が実際に返した記録（kiroku.js）を再生するだけ。新しい返事は作らない・外へ通信しない。
// ・マイク・写真から村人を作る・AIの風景当て・帳面の整理は、この版では使わない（Mac の中で動く物）。
(function () {
  "use strict";
  var K = window.MIRU_KIROKU || { zukan: [], arubamu: [], kiroku: [], demukae: {} };
  var OSHIRASE = "（この公開版は、Macの頭脳が実際に返した記録を再生するだけです。下の「話しかける」から選んでね）";
  window.MIRU = true;
  var tsuzukiChuu = false, matsuSeiri = false, tsugiNoHi = false;
  try { tsugiNoHi = sessionStorage.getItem("miru_tsugi") === "1"; sessionStorage.removeItem("miru_tsugi"); } catch (e) {}
  var tsugiMise = tsugiNoHi;
  var hajimeNiTsuzuki = /(^#|&)miru=tsuzuki(&|$)/.test(decodeURIComponent(location.hash));   // 入口の「次の日、覚えているか見る」から来た                          // 画面の札用（tsugiNoHi は出迎えの返事で使い切る）
  function doko(s) { var el = document.getElementById("miru-doko"); if (el) el.textContent = s; }
  function maku(oo, ko) {                                // 村の上に出す幕（「ある日」「次の日」）
    var m = document.getElementById("mura"); if (!m) return;
    var el = document.createElement("div"); el.className = "miru-maku"; el.innerHTML = "<b></b><small></small>";
    el.firstChild.textContent = oo; el.lastChild.textContent = ko || ""; m.appendChild(el);
    void el.offsetWidth; el.classList.add("deru");
    setTimeout(function () { el.classList.remove("deru"); setTimeout(function () { el.remove(); }, 600); }, 2200);
  }
  function soroe(s) { return String(s || "").replace(/[\s　、,。.!！?？…]/g, ""); }
  function kotae(obj, status) {
    return Promise.resolve(new Response(JSON.stringify(obj), { status: status || 200, headers: { "Content-Type": "application/json" } }));
  }
  function karada(init) { try { return JSON.parse((init && init.body) || "{}"); } catch (e) { return {}; } }
  var motoFetch = window.fetch.bind(window);
  window.fetch = function (url, init) {
    var u = String(url && url.url ? url.url : url), p;
    try { p = decodeURIComponent(new URL(u, location.href).pathname); } catch (e) { p = u; }
    var owari = p.replace(/\/+$/, "").split("/").pop();
    if (owari === "zukan") return kotae({ ok: true, ken: K.zukan });
    if (owari === "genki") return kotae({ ok: true, kakanai: false, miru: true });
    if (owari === "arubamu") return kotae({ ok: true, ken: K.arubamu });
    if (owari === "demukae") {
      var T = K.tsuzuki, na = karada(init).mura;
      if (T && tsugiNoHi && na === T.mura) { tsugiNoHi = false; doko("次の日の出迎え（再生）：" + T.toki + "の会話を整理した後に、出迎えが実際に返した一言"); return kotae({ ok: true, ji: T.demukae }); }
      var d = K.demukae[na];
      return d ? kotae({ ok: true, ji: d.ji }) : kotae({ ok: false });
    }
    if (owari === "hanasu") {
      var b = karada(init), s = soroe(b.hitokoto);
      var r = K.kiroku.filter(function (x) { return soroe(x.toi) === s && (!b.mura || x.mura === b.mura); })[0]
           || K.kiroku.filter(function (x) { return soroe(x.toi) === s; })[0];
      if (K.tsuzuki && tsuzukiChuu && soroe(K.tsuzuki.toi) === s) { matsuSeiri = true; doko("ある日の会話（再生）：" + K.tsuzuki.toki + "／録画用の写しの帳面"); return kotae({ henji: K.tsuzuki.henji }); }
      if (r) { kiroku(r); if (r.sodatsu) setTimeout(sodatsuZu, 9000); return kotae(r.hash_omoide ? { henji: r.henji, hash_omoide: r.hash_omoide } : { henji: r.henji }); }
      kiroku(null); return kotae({ henji: OSHIRASE });
    }
    if (owari === "seiri" && matsuSeiri) {          // 続きの再生の時だけ：その回に思い出へ整理した答え（本物）を返す
      matsuSeiri = false; var T2 = K.tsuzuki;
      doko("思い出に整理（再生）：アオちゃんが覚えた事＝その回の整理の答え");
      setTimeout(function () { maku("次の日", "アオちゃんは、きのうの話を覚えているかな？"); setTimeout(function () {
        try { sessionStorage.setItem("miru_tsugi", "1"); } catch (e) {}
        location.hash = "hairu=1&kara=ao&hashi=migi"; location.reload(); }, 2600); }, 7600);   // 開き直す＝次の日（同じ頁のままでは出迎えが出ない作り）
      return kotae({ ok: true, atarashii: [{ mura: T2.mura, hi: T2.hi, ji: T2.oboeta }] });
    }
    if (/^(seiri|fukei|koe|sekenbanashi|hanasu_minna|modosu|mukaeru|mukae|e)$/.test(owari) || /^https?:\/\/127\.0\.0\.1/.test(u))
      return Promise.reject(new Error("見る村では使わない口：" + owari));
    return motoFetch(url, init);
  };
  function kiroku(r) {                                   // いま再生した記録の出どころを、下の札に出す
    var el = document.getElementById("miru-doko"); if (!el) return;
    el.textContent = r ? "再生：" + r.toki + "／" + r.doko + "／" + r.mura + "の返事" : "記録に無い言葉です（新しい返事は作りません）";
  }
  function sodatsuZu() {                                // 12/19 相談12の続き（GPT）：実演の後に、比べた試験の図を分けて出す（実演＝本物の村の記録／図＝作り物の呼び名で測った試験）
    var el = document.getElementById("miru-doko"); if (!el || document.getElementById("miru-zu")) return;
    var w = document.createElement("div"); w.id = "miru-zu";
    w.innerHTML = '<b>比べた試験（作り物の呼び名・30日×4）</b>：呼び名を1回話すと、1位で思い出せる日が 31%→77%、3回で99%。<br><img src="絵/tsukau_hodo_sodatsu.png" alt="話すほど育つ記憶の試験の図">';
    el.parentNode.insertBefore(w, el.nextSibling);
  }
  // ---- 画面に足す物：いつも出ている帯・話しかける問いのボタン。マイク・村人をむかえるは隠す ----
  var CSS = [
    "#mic-btn,#mic,.mic,#mukae,#mukae-btn,a[href*='村人をむかえる']{display:none!important}",
    "#miru-obi{position:fixed;left:0;right:0;top:0;z-index:99;background:rgba(40,30,20,.92);color:#fff;font:600 12px/1.35 -apple-system,'Hiragino Sans',sans-serif;padding:5px 10px;text-align:center}",
    "#miru-obi small{display:block;font-weight:400;opacity:.85;font-size:10.5px}",
    "body.miru{padding-top:50px}",
    "body.miru-mura #waku{top:50px;align-items:flex-start}",
    "body.miru-mura #mura{width:min(100vw, calc((100vh - 50px) * 1376 / 768))}",
    "@media (orientation:portrait){#miru-toi{top:calc(50px + 100vw * 768 / 1376);max-height:none!important}}",
    "@media (orientation:landscape){#miru-toi.tatamu{max-height:34px!important;overflow:hidden}}",
    "#miru-toi{position:fixed;left:0;right:0;bottom:0;z-index:98;background:rgba(255,250,240,.97);border-top:2px solid #8a6a4a;padding:6px 8px calc(6px + env(safe-area-inset-bottom));font:14px/1.3 -apple-system,'Hiragino Sans',sans-serif;max-height:46vh;overflow:auto}",
    "#miru-toi h4{margin:2px 0 4px;font-size:12px;color:#5b3f2a}",
    "#miru-toi button{display:inline-block;margin:3px 3px;padding:7px 10px;border-radius:16px;border:1.5px solid #8a6a4a;background:#fff;color:#4a3020;font-size:13px;text-align:left}",
    "#miru-toi button.yobu{background:#fff3d6}",
    "#miru-toi button:active{background:#ffe2a8}",
    "#miru-zu{font-size:11px;color:#4a3020;margin:6px 2px 0}",
    "#miru-zu img{display:block;width:100%;max-width:560px;margin-top:4px;border:1px solid #d8c8b0;border-radius:6px}",
    "#miru-doko{font-size:10.5px;color:#7a6a5a;margin:4px 2px 0}",
    ".miru-maku{position:absolute;inset:0;z-index:60;display:flex;flex-direction:column;align-items:center;justify-content:center;background:rgba(30,22,14,.62);color:#fff;opacity:0;transition:opacity .5s;pointer-events:none;font-family:'Hiragino Maru Gothic ProN','Hiragino Sans',sans-serif}",
    ".miru-maku.deru{opacity:1}",
    ".miru-maku b{font-size:7cqw;letter-spacing:.1em}",
    ".miru-maku small{font-size:2.6cqw;margin-top:.6em}",
    "#miru-toi .fuda-u,#miru-toi .fuda-s{display:inline-block;font-size:10px;font-weight:700;border-radius:8px;padding:1px 6px;margin-right:5px;vertical-align:1px;color:#fff}",
    "#miru-toi .fuda-u{background:#4f8a55}",
    "#miru-toi .fuda-s{background:#9a5a2a}",
    "#miru-toi button.tsuzuki{display:block;width:calc(100% - 6px);background:#c4571f;border-color:#8a3a12;color:#fff;font-weight:700;box-shadow:0 3px 0 #8a3a12}",
    "#miru-toi button.tsuzuki:active{background:#a8481a}",
    "#miru-toi button.tsuzuki small{display:block;font-weight:400;font-size:11px;color:#ffe9d6;margin-top:2px}",
    "#miru-toi .tojiru{float:right;border:none;background:none;font-size:12px;color:#8a6a4a;padding:2px 4px;margin:0}"
  ].join("\n");
  function tsukuru() {
    var st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
    var obi = document.createElement("div"); obi.id = "miru-obi";
    obi.innerHTML = "Mac の頭脳が実際に返した記録の再生です<small>公開版：返事は本物の頭脳の出力だけ（録画用の写し・本物の村の帳面）。マイク・新しい返事・写真から作る所は Mac の中で動きます</small>";
    document.body.appendChild(obi); document.body.classList.add("miru");
    if (!document.getElementById("mura") || !window.MURA) return;      // 図鑑は帯だけ
    document.body.classList.add("miru-mura");
    var box = document.createElement("div"); box.id = "miru-toi";
    var tj = document.createElement("button"); tj.className = "tojiru"; tj.textContent = "たたむ／ひらく";
    tj.addEventListener("click", function () { box.classList.toggle("tatamu"); }); box.appendChild(tj);
    function midashi(fuda, ji) {                         // 見出し：緑の札＝自分で動かせる物／茶の札＝頭脳の返事を再生する物
      var h = document.createElement("h4"), f = document.createElement("span");
      f.className = fuda === "u" ? "fuda-u" : "fuda-s"; f.textContent = fuda === "u" ? "自分で動かす" : "頭脳の返事を再生";
      h.appendChild(f); h.appendChild(document.createTextNode(ji)); box.appendChild(h);
    }
    if (K.tsuzuki) {
      midashi("s", "次の日も覚えている（ある日の会話 → 思い出に整理 → 次の日の出迎え）");
      var tb = document.createElement("button"); tb.className = "tsuzuki";
      tb.innerHTML = "▶ ある日の会話から、次の日の出迎えまで続けて再生<small></small>";
      tb.lastChild.textContent = "ユイ「" + K.tsuzuki.toi + "」→ 次の日、アオちゃんは何と言う？（" + K.tsuzuki.toki.slice(0, 10) + " の本物の記録）";
      tb.addEventListener("click", function () {
        if (tsuzukiChuu) return; tsuzukiChuu = true; maku("ある日", "ユイが学校から帰ってきて、アオちゃんに話す");
        setTimeout(function () { MURA.iu(K.tsuzuki.toi, "ao"); }, 2400);
      });
      box.appendChild(tb);
      if (hajimeNiTsuzuki && !tsugiMise) setTimeout(function () { tb.click(); }, 1200);
    }
    midashi("u", "名前を呼ぶ（歩いて来ます）・村の子をタップでなでる");
    ["アオちゃん", "タイガー", "ゼブラ"].forEach(function (na) {
      var b = document.createElement("button"); b.className = "yobu"; b.textContent = na + "、おいで";
      b.addEventListener("click", function () { MURA.iu(na + "、おいで"); }); box.appendChild(b);
    });
    var h2 = document.createElement("h4"); box.appendChild(h2); h2.remove(); midashi("s", "話しかける（その時の本当の返事が出ます。上から順に話すと、前の話を覚えている様子が見えます）");
    var ID = { "アオちゃん": "ao", "タイガー": "tiger", "ゼブラ": "zebra" };
    K.kiroku.forEach(function (r) {
      var b = document.createElement("button"); if (r.sodatsu) b.className = "yobu"; b.textContent = (r.sodatsu ? "★話すほど育つ記憶：" : "") + (r.mura !== "アオちゃん" ? r.mura + "に：" : "") + "「" + r.toi + "」";
      b.addEventListener("click", function () { MURA.iu(r.toi, ID[r.mura]); }); box.appendChild(b);
    });
    var h3 = document.createElement("h4"); box.appendChild(h3); h3.remove(); midashi("u", "景色を替える言葉（決まった替わり方。景色に合わせて村人が言う一言は、アプリに元からある決まった一言で、頭脳の返事ではありません）");
    ["お花見", "雪", "お誕生日", "ハロウィン", "戻して"].forEach(function (w) {
      var b = document.createElement("button"); b.textContent = w;
      b.addEventListener("click", function () { MURA.iu(w, "ao"); }); box.appendChild(b);
    });
    var doko = document.createElement("div"); doko.id = "miru-doko"; doko.textContent = (tsugiMise && K.tsuzuki) ? "次の日の出迎え（再生）：" + K.tsuzuki.toki + " の会話を思い出に整理した後に、出迎えが実際に返した一言。12/17の同じ日の録画で、村を開き直して『次に来た時』を再現した記録です" : "村の子をタップするとなでられます"; box.appendChild(doko);
    document.body.appendChild(box);
    if (tsugiMise) maku("次の日", "（12/17の同じ日の録画で、村を開き直して『次に来た時』を再現した記録です）");
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { setTimeout(tsukuru, 0); });
  else setTimeout(tsukuru, 0);
})();
