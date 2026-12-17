// 試験の手伝い：頭なしの Chrome で開き、本当の時間で待ってから、画面の中身（HTML）を出す。
// 使い方: node chrome_matsu.mjs 開く先 待つミリ秒 （使わない） 作業フォルダ
// マイクは Chrome の内蔵のにせマイク（ピッという音）。声のファイルを渡す形は、この Chrome では無音になったのでやめた。
import { spawn } from "node:child_process";
const [, , url, matsu, wav, dir, shiki] = process.argv;   // shiki＝開いてすぐ画面の中で流す式（無くてよい）
const PORT = 9333, CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const ch = spawn(CH, ["--headless=new", "--disable-gpu", "--no-first-run", "--user-data-dir=" + dir, "--remote-debugging-port=" + PORT,
  "--autoplay-policy=no-user-gesture-required", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
  url], { stdio: "ignore" });
const neru = (ms) => new Promise((r) => setTimeout(r, ms));
try {
  let page = null;
  for (let i = 0; i < 60 && !page; i++) {
    await neru(150);
    try { page = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find((p) => p.type === "page"); } catch (e) {}
  }
  if (!page) throw new Error("Chrome につながらない");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  if (shiki) { await neru(800); ws.send(JSON.stringify({ id: 7, method: "Runtime.evaluate", params: { expression: shiki } })); }
  await neru(Number(matsu));
  const html = await new Promise((r) => {
    ws.onmessage = (e) => { const d = JSON.parse(e.data); if (d.id === 1) r(d.result.result.value); };
    ws.send(JSON.stringify({ id: 1, method: "Runtime.evaluate", params: { expression: "document.documentElement.outerHTML" } }));
  });
  await new Promise(r => process.stdout.write(html, r));   // 64KBより長い時も、書き切ってから終わる
} finally { ch.kill("SIGKILL"); }
process.exit(0);
