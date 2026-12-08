import fs from 'node:fs';
import { launch, connect, evalJs, setView, nav, sleep } from './cdp.mjs';
const URL = 'file:///C:/Project/UmanIdea/docs/40_design/adopted/samples/stage-clear.html';
const { proc, ws } = await launch(9347); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable');
await setView(c, 360, 800, 2, true); await nav(c, URL);
async function runs(n, wait, pre = '') {
  const ends = [];
  for (let i = 0; i < n; i++) { await evalJs(c, pre + `;window.__m4=null;document.getElementById('btn-go').click()`, true); await sleep(wait); const m = await evalJs(c, 'window.__m4'); ends.push(m ? m.end + ':' + m.clock + ':lag' + Math.round(m.maxLag) : '미완'); }
  return ends.join(',');
}
const out = {};
await evalJs(c, `document.getElementById('chk-noaudio').checked=true`);
out.perf_normal = await runs(5, 2600);
await c.send('Emulation.setCPUThrottlingRate', { rate: 4 });
out.perf_cpu4 = await runs(5, 4500);
await c.send('Emulation.setCPUThrottlingRate', { rate: 1 });
// 숨은 탭: 다른 탭을 앞으로
for (const noaudio of [true, false]) {
  await evalJs(c, `document.getElementById('chk-noaudio').checked=${noaudio}`);
  const r = [];
  for (let i = 0; i < 3; i++) {
    await evalJs(c, `window.__m4=null;document.getElementById('btn-go').click()`, true);
    await sleep(100);
    const t = await c.send('Target.createTarget', { url: 'about:blank', background: false });
    await sleep(3500);
    const vis = await evalJs(c, 'document.visibilityState');
    const m = await evalJs(c, 'window.__m4');
    r.push((m ? m.end + ':' + m.clock + ':lag' + Math.round(m.maxLag) : '미완') + ':' + vis);
    await c.send('Target.closeTarget', { targetId: t.targetId });
    await sleep(300);
  }
  out['hidden_noaudio_' + noaudio] = r.join(',');
}
out.date = new Date().toISOString(); fs.writeFileSync('C:/Project/UmanIdea/docs/40_design/adopted/tools/stage_hidden_perf_output.json', JSON.stringify(out, null, 1), 'utf8'); console.log(JSON.stringify(out)); c.close(); proc.kill();
