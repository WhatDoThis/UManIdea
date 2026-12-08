// 검수 2회차: 채택 9파일 + 팀장 2 견본 10개를 같은 조건(360 배율 2 mobile / 1280 배율 1)으로 측정
// 넘침 = scrollWidth + 요소 오른쪽 끝 최대값(getBoundingClientRect, overflow-x: hidden 무력화 보완)
// 캡처 = 팀장 1 견본 6개 360·1280 현행본 → adopted/captures/l1_<이름>_<폭>.jpg
// 출력 = all_output.json (UTF-8)
import fs from 'node:fs';
import { launch, connect, evalJs, setView, nav, sleep, shot } from './cdp.mjs';
const D = 'C:/Project/UmanIdea/docs/40_design/';
const L1 = ['board-drop-bloom.html', 'paper-ink-bg.html', 'tokens.html', 'icons.html', 'wordmark-placeholder.html', 'chain-bloom-tokens.html'];
const L2 = ['clear-moment.html', 'board-drop.html', 'drop-bloom.html', 'chain-bloom-skin.html', 'tokens.html', 'paper-ink-bg.html', 'icons.html', 'icons.svg', 'wordmark.svg', 'character-options.svg'];
const files = ['adopted/samples/stage-clear.html', 'adopted/samples/character-options.svg', ...L1.map(f => 'lead-1/samples/' + f), 'lead-1/samples/stage-clear.html', ...L2.map(f => 'lead-2/samples/' + f)];
const startedAt = new Date().toISOString();
const { proc, ws } = await launch(9352); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable'); await c.send('Network.enable'); await c.send('Log.enable');
let errs = [], reqs = [];
c.on(d => { if (d.method === 'Runtime.exceptionThrown') errs.push(d.params.exceptionDetails.exception?.description?.slice(0, 120) || 'exc'); if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') errs.push('console.error'); if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') errs.push('log:' + d.params.entry.text.slice(0, 80)); if (d.method === 'Network.requestWillBeSent') reqs.push(d.params.request.url); });
const rows = [];
const OVER = `(function(){var W=document.documentElement.clientWidth,mx=0,n=0;Array.prototype.forEach.call(document.querySelectorAll('*'),function(e){var r=e.getBoundingClientRect();if(r.width===0&&r.height===0)return;if(r.right>mx)mx=r.right;if(r.right>W+1)n++;});return {clientW:W,sw:document.documentElement.scrollWidth,maxRight:Math.round(mx),overN:n,ox:getComputedStyle(document.body||document.documentElement).overflowX+'/'+getComputedStyle(document.documentElement).overflowX};})()`;
for (const w of [360, 1280]) for (const f of files) {
  await setView(c, w, 900, w === 360 ? 2 : 1, w === 360); errs = []; reqs = [];
  await nav(c, 'file:///' + D + f); await sleep(300);
  const extra = {};
  if (f.includes('lead-1') && f.includes('board-drop')) { const t = await evalJs(c, 'window.__runTest()'); extra.pixel = JSON.stringify(t.pixel); extra.spread = t.spreadPass; }
  if (f.includes('lead-1') && f.includes('paper-ink')) { const g = await evalJs(c, 'window.__lastGen'); extra.gen = g.ms + 'ms sub ' + g.subContrast + ' body ' + g.bodyContrast + ' pad ' + g.pad; }
  const o = await evalJs(c, OVER);
  const name = f.split('/').pop().replace(/\.(html|svg)$/, '');
  if (f.startsWith('lead-1/') && L1.some(x => f.endsWith(x))) { await evalJs(c, 'window.scrollTo(0,0)'); await shot(c, D + 'adopted/captures/l1_' + name + '_' + w + '.jpg'); }
  rows.push({ w, f, errs: errs.length, errTxt: errs.join('|').slice(0, 100), ext: reqs.filter(u => !u.startsWith('file:') && !u.startsWith('data:')).length, extList: reqs.filter(u => !u.startsWith('file:') && !u.startsWith('data:')).slice(0, 3), ...o, overflow: o.sw > o.clientW || o.overN > 0, ...extra });
}
// 팀장 2 clear-moment 끝 시각 (K01 근거 2,107ms 재현), 360 배율 2, 권장 A, 5회
await setView(c, 360, 900, 2, true); await nav(c, 'file:///' + D + 'lead-2/samples/clear-moment.html');
const cm = [];
for (let i = 0; i < 5; i++) { await evalJs(c, `document.getElementById('btn-play').click()`, true); await sleep(3000); const L = await evalJs(c, 'window.__clearLog()'); cm.push(L.lines.filter(x => x.indexOf('재생 끝') === 0).pop()); }
const out = { date: new Date().toISOString(), startedAt, finishedAt: new Date().toISOString(), tool: 'all.mjs (검수 3회차 재측정: board-drop-bloom 착지음·낙하 전환, tokens 9장 동기화, stage-clear 낮은 화면 맞춤 반영)', cond: '360 = 360×900 배율 2 mobile / 1280 = 1280×900 배율 1', rows, lead2ClearEnd: cm };
fs.writeFileSync(D + 'adopted/tools/all_output.json', JSON.stringify(out, null, 1), 'utf8');
console.log('ok'); c.close(); proc.kill();
