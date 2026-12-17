// 見る村（公開版）：サーバーも頭脳も無い静的ページで、村と図鑑をそのまま動かすための差し込み。
// ・返事は、Mac の頭脳が実際に返した記録（kiroku.js）を再生するだけ。新しい返事は作らない・外へ通信しない。
// ・マイク・写真から村人を作る・AIの風景当て・帳面の整理は、この版では使わない（Mac の中で動く物）。
(function () {
  "use strict";
  var K = window.MIRU_KIROKU || { zukan: [], arubamu: [], kiroku: [], demukae: {} };
  var OSHIRASE = "（この公開版は、Macの頭脳が実際に返した記録を再生するだけです。下の「話しかける」から選んでね）";
  window.MIRU = true;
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
      var d = K.demukae[karada(init).mura];
      return d ? kotae({ ok: true, ji: d.ji }) : kotae({ ok: false });
    }
    if (owari === "hanasu") {
      var b = karada(init), s = soroe(b.hitokoto);
      var r = K.kiroku.filter(function (x) { return soroe(x.toi) === s && (!b.mura || x.mura === b.mura); })[0]
           || K.kiroku.filter(function (x) { return soroe(x.toi) === s; })[0];
      if (r) { kiroku(r); return kotae({ henji: r.henji }); }
      kiroku(null); return kotae({ henji: OSHIRASE });
    }
    if (/^(seiri|fukei|koe|sekenbanashi|hanasu_minna|modosu|mukaeru|mukae|e)$/.test(owari) || /^https?:\/\/127\.0\.0\.1/.test(u))
      return Promise.reject(new Error("見る村では使わない口：" + owari));
    return motoFetch(url, init);
  };
  function kiroku(r) {                                   // いま再生した記録の出どころを、下の札に出す
    var el = document.getElementById("miru-doko"); if (!el) return;
    el.textContent = r ? "再生：" + r.toki + "／" + r.doko + "／" + r.mura + "の返事" : "記録に無い言葉です（新しい返事は作りません）";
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
    "#miru-doko{font-size:10.5px;color:#7a6a5a;margin:4px 2px 0}",
    "#miru-toi .tojiru{float:right;border:none;background:none;font-size:12px;color:#8a6a4a;padding:2px 4px;margin:0}"
  ].join("\n");
  function tsukuru() {
    var st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
    var obi = document.createElement("div"); obi.id = "miru-obi";
    obi.innerHTML = "Mac の頭脳が実際に返した記録の再生です<small>公開版：返事は録画用の写しで出た本物の出力だけ。マイク・新しい返事・写真から作る所は Mac の中で動きます</small>";
    document.body.appendChild(obi); document.body.classList.add("miru");
    if (!document.getElementById("mura") || !window.MURA) return;      // 図鑑は帯だけ
    document.body.classList.add("miru-mura");
    var box = document.createElement("div"); box.id = "miru-toi";
    var tj = document.createElement("button"); tj.className = "tojiru"; tj.textContent = "たたむ／ひらく";
    tj.addEventListener("click", function () { box.classList.toggle("tatamu"); }); box.appendChild(tj);
    var h = document.createElement("h4"); h.textContent = "名前を呼ぶ（歩いて来ます）"; box.appendChild(h);
    ["アオちゃん", "タイガー", "ゼブラ"].forEach(function (na) {
      var b = document.createElement("button"); b.className = "yobu"; b.textContent = na + "、おいで";
      b.addEventListener("click", function () { MURA.iu(na + "、おいで"); }); box.appendChild(b);
    });
    var h2 = document.createElement("h4"); h2.textContent = "話しかける（その時の本当の返事が出ます。上から順に話すと、前の話を覚えている様子が見えます）"; box.appendChild(h2);
    var ID = { "アオちゃん": "ao", "タイガー": "tiger", "ゼブラ": "zebra" };
    K.kiroku.forEach(function (r) {
      var b = document.createElement("button"); b.textContent = (r.mura !== "アオちゃん" ? r.mura + "に：" : "") + "「" + r.toi + "」";
      b.addEventListener("click", function () { MURA.iu(r.toi, ID[r.mura]); }); box.appendChild(b);
    });
    var h3 = document.createElement("h4"); h3.textContent = "景色を替える言葉（決まった替わり方。景色に合わせて村人が言う一言は、アプリに元からある決まった一言で、頭脳の返事ではありません）"; box.appendChild(h3);
    ["お花見", "雪", "お誕生日", "ハロウィン", "戻して"].forEach(function (w) {
      var b = document.createElement("button"); b.textContent = w;
      b.addEventListener("click", function () { MURA.iu(w, "ao"); }); box.appendChild(b);
    });
    var doko = document.createElement("div"); doko.id = "miru-doko"; doko.textContent = "村の子をタップするとなでられます"; box.appendChild(doko);
    document.body.appendChild(box);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { setTimeout(tsukuru, 0); });
  else setTimeout(tsukuru, 0);
})();
