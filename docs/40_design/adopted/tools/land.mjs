// 검수 3회차 미해결 #5·#3: lead-1/samples/board-drop-bloom.html 착지음·낙하 시간 전환 검산
// 조건 360×900 배율 2 mobile, 시연 순서 6방울 (5×5), 낙하 180/260 × 착지음 A/B/끔 + 움직임 줄이기 에뮬레이션
// 출력 = land_output.json (UTF-8)
import fs from 'node:fs';
import { launch, connect, evalJs, setView, nav, sleep } from './cdp.mjs';
const D = 'C:/Project/UmanIdea/docs/40_design/';
const URL = 'file:///' + D + 'lead-1/samples/board-drop-bloom.html';
const { proc, ws } = await launch(9363); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable'); await c.send('Network.enable');
let errs = [], reqs = [];
c.on(d => { if (d.method === 'Runtime.exceptionThrown') errs.push(d.params.exceptionDetails.exception?.description?.slice(0, 120) || 'exc'); if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') errs.push('console.error'); if (d.method === 'Network.requestWillBeSent') reqs.push(d.params.request.url); });
await setView(c, 360, 900, 2, true); await nav(c, URL);
const out = { date: new Date().toISOString(), tool: 'land.mjs (검수 3회차)', cond: '360×900 배율 2 mobile, 시연 6방울 5×5', tokens: await evalJs(c, '__setLand("A", true).LAND'), runs: [] };
out.testBefore = await evalJs(c, 'window.__runTest()');
const sum = (L) => { const a = L.map(x => x.toneMinusLandMs).filter(x => x !== null), b = L.map(x => x.landSeenLagMs).filter(x => x !== null); return { n: L.length, alt: [...new Set(L.map(x => x.alt))].join('/'), fallMs: [...new Set(L.map(x => x.fallMs))].join('/'), toneMinusLand: a.length ? Math.min(...a) + '~' + Math.max(...a) : '음 없음', landSeenLag: b.length ? Math.min(...b) + '~' + Math.max(...b) : '-', hz: L.map(x => x.hz ?? '-').join(','), toneMs: [...new Set(L.map(x => x.toneMs ?? '-'))].join('/'), gain: [...new Set(L.map(x => x.gain ?? '-'))].join('/'), acState: [...new Set(L.map(x => x.acState ?? '-'))].join('/') }; };
async function run(fall, alt, on, label) {
  await evalJs(c, `document.getElementById('clear').click(); window.__setFall(${fall}); window.__setLand('${alt}', ${on}); window.__land = [];`, true);
  await evalJs(c, `document.getElementById('demo').click()`, true);
  await sleep(6 * (fall + 220 + 60) + 800);
  const L = await evalJs(c, 'window.__land');
  out.runs.push(Object.assign({ label }, sum(L)));
}
for (const fall of [180, 260]) for (const [alt, on] of [['A', true], ['B', true], ['A', false]]) await run(fall, alt, on, `낙하 ${fall} · ${on ? '착지음 ' + alt : '소리 끔'}`);
await c.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
await nav(c, URL);
out.rmChecked = await evalJs(c, `document.getElementById('rm').checked`);
await run(180, 'A', true, '움직임 줄이기 (OS 에뮬레이션) · 착지음 A');
await c.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });
await nav(c, URL);
await evalJs(c, 'window.__setFall(260)');
out.testFall260 = await evalJs(c, 'window.__runTest()');
await evalJs(c, 'window.__setFall(180)');
out.testAfter = await evalJs(c, 'window.__runTest()');
out.defaultFall = await evalJs(c, `getComputedStyle(document.documentElement).getPropertyValue('--dur-fall').trim()`);
out.errs = errs; out.ext = reqs.filter(u => !u.startsWith('file:') && !u.startsWith('data:'));
for (const k of ['testBefore', 'testFall260', 'testAfter']) out[k] = { pixel: out[k].pixel, spreadPass: out[k].spreadPass };
fs.writeFileSync(D + 'adopted/tools/land_output.json', JSON.stringify(out, null, 1), 'utf8');
console.log(JSON.stringify(out, null, 1)); c.close(); proc.kill();
