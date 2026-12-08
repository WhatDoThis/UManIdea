// 최소 CDP 클라이언트 (Node 내장 WebSocket, 외부 패키지 0)
import { spawn } from 'node:child_process';
import fs from 'node:fs';
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
export async function launch(port = 9333) {
  const ud = process.env.TEMP + '/cdp-edge-' + port;
  const p = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--autoplay-policy=no-user-gesture-required',
    '--remote-debugging-port=' + port, '--user-data-dir=' + ud, 'about:blank'], { stdio: 'ignore' });
  for (let i = 0; i < 150; i++) {  // Edge 158: 기동 지연·대화 상자 페이지 → 30초 대기, about:blank 페이지 선택
    try { const r = await fetch('http://127.0.0.1:' + port + '/json/list'); const j = await r.json(); const pg = j.find(x => x.type === 'page' && x.url === 'about:blank'); if (pg) return { proc: p, ws: pg.webSocketDebuggerUrl }; if (i > 10 && i % 10 === 1) await fetch('http://127.0.0.1:' + port + '/json/new?about:blank', { method: 'PUT' }); } catch (e) {}   // 검수 3회차: 이전 실행이 남긴 브라우저(페이지 0)가 포트를 잡고 있으면 빈 페이지를 새로 열어 재사용
    await new Promise(r => setTimeout(r, 200));
  }
  throw new Error('no edge');
}
export async function connect(url) {
  const ws = new WebSocket(url); let id = 0; const pend = new Map(); const handlers = [];
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { const { res, rej } = pend.get(d.id); pend.delete(d.id); d.error ? rej(new Error(JSON.stringify(d.error))) : res(d.result); } else handlers.forEach(h => h(d)); };
  const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pend.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
  return { send, on: (h) => handlers.push(h), close: () => ws.close() };
}
export const sleep = (ms) => new Promise(r => setTimeout(r, ms));
export async function evalJs(c, expr, gesture = false) {
  const r = await c.send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true, userGesture: gesture });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0, 500));
  return r.result.value;
}
export async function setView(c, w, h, dpr, mobile = false) {
  await c.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: dpr, mobile });
}
export async function nav(c, url) {
  await c.send('Page.navigate', { url });
  for (let i = 0; i < 100; i++) { await sleep(100); try { const s = await evalJs(c, 'document.readyState'); if (s === 'complete') break; } catch (e) {} }
  await sleep(300);
}
export async function shot(c, file, opts = {}) {
  const r = await c.send('Page.captureScreenshot', Object.assign({ format: 'jpeg', quality: 82 }, opts));
  fs.writeFileSync(file, Buffer.from(r.data, 'base64'));
}
