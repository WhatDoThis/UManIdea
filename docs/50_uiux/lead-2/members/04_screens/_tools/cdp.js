// 최소 CDP 드라이버 (Node 내장 WebSocket/fetch 만 사용, 설치 0)
const fs = require('fs');
const PORT = 9333;
let ws, id = 0; const pend = {}; const events = [];
function send(method, params = {}, sessionId) {
  return new Promise((res, rej) => { const i = ++id; pend[i] = { res, rej }; const m = { id: i, method, params }; if (sessionId) m.sessionId = sessionId; ws.send(JSON.stringify(m)); });
}
async function connect() {
  for (let k = 0; k < 50; k++) { try { const r = await fetch(`http://127.0.0.1:${PORT}/json/version`); const j = await r.json(); return j.webSocketDebuggerUrl; } catch (e) { await new Promise(r => setTimeout(r, 200)); } }
  throw new Error('no cdp');
}
module.exports = async function (run) {
  const url = await connect();
  ws = new WebSocket(url);
  await new Promise(r => ws.onopen = r);
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { (m.error ? pend[m.id].rej : pend[m.id].res)(m.error ? new Error(JSON.stringify(m.error)) : m.result); delete pend[m.id]; } else events.push(m); };
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Runtime.enable'); await S('Network.enable'); await S('Log.enable');
  const api = {
    S, events,
    async size(w, h, mobile) { await S('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: !!mobile }); if (mobile) await S('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 }); else await S('Emulation.setTouchEmulationEnabled', { enabled: false }); },
    async go(u) { await S('Page.navigate', { url: u }); await new Promise(r => setTimeout(r, 600)); },
    async ev(expr) { const r = await S('Runtime.evaluate', { expression: `(async()=>{${expr}})()`, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0, 400)); return r.result.value; },
    async shot(file) { const r = await S('Page.captureScreenshot', { format: 'jpeg', quality: 80 }); fs.writeFileSync(file, Buffer.from(r.data, 'base64')); },
    async key(k, code, text) { await S('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code: code || k, text: text, windowsVirtualKeyCode: ({ Enter: 13, ArrowUp: 38, ArrowDown: 40, ArrowLeft: 37, ArrowRight: 39, Tab: 9, Escape: 27 })[k] || (text ? text.toUpperCase().charCodeAt(0) : 0) }); await S('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code: code || k }); await new Promise(r => setTimeout(r, 60)); },
    async tap(x, y) { await S('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await S('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await new Promise(r => setTimeout(r, 120)); },
    async click(x, y) { for (const t of ['mouseMoved', 'mousePressed', 'mouseReleased']) await S('Input.dispatchMouseEvent', { type: t, x, y, button: 'left', clickCount: 1 }); await new Promise(r => setTimeout(r, 120)); },
    sleep: ms => new Promise(r => setTimeout(r, ms))
  };
  try { await run(api); } finally { ws.close(); }
};
