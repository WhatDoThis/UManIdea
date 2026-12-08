// 검수 2회차 재측정: 열쇠 6종(고리·배지·가림), 정상·CPU 4배 반복(끝·화면 지연 최대), 움직임 줄이기 에뮬레이션, 새로고침 1회 한정, 360×640 연출 중 캡처
// 출력 = stage_measure_output.json (UTF-8, 이 스크립트가 직접 기록)
import fs from 'node:fs';
import { launch, connect, evalJs, setView, nav, sleep, shot } from './cdp.mjs';
const D = 'C:/Project/UmanIdea/docs/40_design/';
const URL = 'file:///' + D + 'adopted/samples/stage-clear.html';
const CAP = D + 'adopted/captures/';
const { proc, ws } = await launch(9356); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable'); await c.send('Network.enable');
let errs = [], reqs = [];
c.on(d => { if (d.method === 'Runtime.exceptionThrown') errs.push(d.params.exceptionDetails.text); if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') errs.push('console'); if (d.method === 'Network.requestWillBeSent') reqs.push(d.params.request.url.slice(0, 80)); });
const res = { date: new Date().toISOString(), tool: 'stage.mjs (검수 3회차: h640 카드 맞춤·--audio-offset)' };
const setKey = (k) => evalJs(c, `(function(){var s=document.getElementById('sel-key');s.value='${k}';s.dispatchEvent(new Event('change'));})()`);
// 1) 360×800 배율 2: 첫 화면 → 첫 재생(열쇠 2) 중간 캡처 → 끝
await setView(c, 360, 800, 2, true); await nav(c, URL);
res.first = await evalJs(c, `({sw: document.documentElement.scrollWidth, pending: document.getElementById('app').classList.contains('pending')})`);
await evalJs(c, `document.getElementById('btn-next').click()`, true);
await sleep(700); await shot(c, CAP + 'stage-clear_360_mid-bloom.jpg');
await sleep(2200);
res.firstRun = await evalJs(c, 'window.__m4');
// 열쇠 6종: 고리 칸 = 목표판 칸, 배지 반전 칸, 배지 가림
res.keys = [];
for (const k of [1, 2, 3, 4, 5, 6]) {
  await setKey(k);
  res.keys.push(await evalJs(c, `(function(){var o=window.__m4key();o.check=window.__m4check().text;o.badge=window.__m4badge();return o;})()`));
}
// 열쇠 2 끝 상태 캡처 (Q1 수정 후: 고리 13 = 목표판 13, 낙하 칸 14 = 배지 반전만)
await setKey(2); await evalJs(c, 'window.__m4=null;document.getElementById("btn-go").click()', true); await sleep(2700);
res.key2Run = await evalJs(c, 'window.__m4'); res.key2Badge = await evalJs(c, 'window.__m4badge()');
// 연출 중 배지 가림 (낙하 3 번짐 중 560ms · 물결 중 1,560ms · 1,700ms)
res.key2BadgeMid = [];
await evalJs(c, 'window.__m4=null;document.getElementById("btn-go").click()', true);
for (const t of [560, 1000, 1200]) { await sleep(t === 560 ? 560 : t === 1000 ? 1000 : 140); res.key2BadgeMid.push(Object.assign({ approxMs: t === 560 ? 560 : t === 1000 ? 1560 : 1700 }, await evalJs(c, 'window.__m4badge()'))); }
await sleep(1500);
await evalJs(c, 'window.scrollTo(0,0)'); await shot(c, CAP + 'stage-clear_360_key2-final.jpg');
// 노랑 열쇠 끝 상태 캡처
await setKey(3); await evalJs(c, 'window.__m4=null;document.getElementById("btn-go").click()', true); await sleep(2700);
res.yellowRun = await evalJs(c, 'window.__m4');
await evalJs(c, 'window.scrollTo(0,0)'); await shot(c, CAP + 'stage-clear_360_key-yellow.jpg');
// 2) 반복
async function runs(n, key, wait) {
  const ends = [], maxLags = [], avgLags = [], clocks = new Set(), offs = new Set(), checks = new Set(), tones = new Set();
  await setKey(key);
  for (let i = 0; i < n; i++) {
    await evalJs(c, `window.__m4=null;document.getElementById('btn-go').click()`, true);
    await sleep(wait);
    const m = await evalJs(c, 'window.__m4');
    if (!m) { ends.push('미완'); continue; }
    ends.push(m.end); maxLags.push(+m.maxLag.toFixed(1)); avgLags.push(+m.avgLag.toFixed(1)); clocks.add(m.clock); offs.add(m.offset); checks.add(m.check.text); tones.add(m.tones);
  }
  const num = ends.filter(x => typeof x === 'number');
  return { n, key, min: Math.min(...num), max: Math.max(...num), ends: ends.join(','), maxLag: Math.max(...maxLags), maxLagEach: maxLags.join(','), avgLag: Math.min(...avgLags) + '~' + Math.max(...avgLags), clock: [...clocks].join('/'), planOffset: [...offs].join('/'), tones: [...tones].join('/'), check: [...checks].join(' | ') };
}
res.normal360 = [await runs(10, 2, 2600), await runs(5, 3, 2600)];
await c.send('Emulation.setCPUThrottlingRate', { rate: 4 });
res.cpu4_360 = [await runs(5, 2, 4500)];
await c.send('Emulation.setCPUThrottlingRate', { rate: 1 });
// 3) 움직임 줄이기 = OS 설정 에뮬레이션 (prefers-reduced-motion: reduce), 흉내 체크 상자 사용 안 함
await c.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
res.reducedMotion = { mq: await evalJs(c, `matchMedia('(prefers-reduced-motion: reduce)').matches`), chk: await evalJs(c, `document.getElementById('chk-rm').checked`), run: await runs(3, 2, 2600) };
res.reducedMotion.last = await evalJs(c, 'window.__m4');
await c.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });
// 4) 새로고침 1회 한정: 위에서 재생 완료(sessionStorage 기록) → 새로고침 → 연출·소리 없이 결과만
await nav(c, URL);
res.reload = await evalJs(c, `(function(){var a=document.getElementById('app');return {store: sessionStorage.getItem('m4-stage-clear-b2-cleared-adopted'), pending: a.classList.contains('pending'), rmClass: a.classList.contains('rm'), m4: window.__m4 === undefined ? 'undefined(재생 0)' : window.__m4, note: document.getElementById('note').textContent, check: window.__m4check().text, key: window.__m4key()};})()`);
await sleep(2500);
res.reload.after2500 = await evalJs(c, `window.__m4 === undefined ? 'undefined(재생 0)' : window.__m4`);
res.grain360 = await evalJs(c, 'window.__grain');
res.errs360 = errs.slice(); res.reqs360 = reqs.filter(u => !u.startsWith('file:///') && !u.startsWith('data:'));
// 5) 360×640 (낮은 화면) 연출 중 캡처 + 결과 카드 위치
await setView(c, 360, 640, 2, true); await evalJs(c, 'sessionStorage.clear()'); await nav(c, URL);
await evalJs(c, `document.getElementById('btn-next').click()`, true); await sleep(1700);
const H640 = `(function(){var r=document.querySelector('.result').getBoundingClientRect(),b=document.getElementById('btn-next').getBoundingClientRect(),h=document.getElementById('head').getBoundingClientRect(),k=document.getElementById('keyline').getBoundingClientRect(),p=document.getElementById('press').getBoundingClientRect(),st=document.getElementById('stars').getBoundingClientRect(),rw=document.getElementById('rewline').getBoundingClientRect();var lim=innerHeight-52-12;return {innerH: innerHeight, scrollY: Math.round(scrollY), fit: window.__m4fit, pressTop: Math.round(p.top), pressBottom: Math.round(p.bottom), cardTop: Math.round(r.top), cardBottom: Math.round(r.bottom), starsBottom: Math.round(st.bottom), rewlineBottom: Math.round(rw.bottom), keylineTop: Math.round(k.top), keylineBottom: Math.round(k.bottom), keylineText: document.getElementById('keyline').textContent, headTop: Math.round(h.top), btnTop: Math.round(b.top), btnH: Math.round(b.height), limit576: lim, pass: r.bottom <= lim && k.bottom <= lim && p.top >= 0};})()`;
res.h640 = await evalJs(c, H640);
await shot(c, CAP + 'stage-clear_360x640_mid.jpg');
await sleep(1200);
res.h640.end = await evalJs(c, 'window.__m4 && {end: window.__m4.end, check: window.__m4.check.text}');
res.h640_final = await evalJs(c, H640);
// 360×640 다시 재생(btn-go) 3회 + 열쇠 6종 각 1회 끝 상태: 카드 아래끝
res.h640_replays = [];
for (const k of [2, 2, 2, 1, 3, 4, 5, 6]) { await setKey(k); await evalJs(c, 'window.scrollTo(0,0);window.__m4=null;document.getElementById("btn-go").click()', true); await sleep(1700); const m = await evalJs(c, H640); await sleep(1000); const e = await evalJs(c, 'window.__m4 && window.__m4.end'); res.h640_replays.push({ key: k, mid1700: { cardBottom: m.cardBottom, keylineBottom: m.keylineBottom, pressTop: m.pressTop, scrollY: m.scrollY, pass: m.pass }, end: e }); }
// 360×900 = 이동 0 확인
await setView(c, 360, 900, 2, true); await setKey(2); await evalJs(c, 'window.scrollTo(0,0);window.__m4=null;document.getElementById("btn-go").click()', true); await sleep(1700);
res.h900 = await evalJs(c, H640); await sleep(1000); res.h900.end = await evalJs(c, 'window.__m4 && window.__m4.end');
// 6) 1280px 배율 1
await setView(c, 1280, 900, 1, false); errs = []; reqs = []; await nav(c, URL);
res.sw1280 = await evalJs(c, 'document.documentElement.scrollWidth');
res.normal1280 = [await runs(5, 2, 2600)];
await c.send('Emulation.setCPUThrottlingRate', { rate: 4 });
res.cpu4_1280 = [await runs(3, 2, 4500)];
await c.send('Emulation.setCPUThrottlingRate', { rate: 1 });
await evalJs(c, 'window.scrollTo(0,0)'); await shot(c, CAP + 'stage-clear_1280_final.jpg');
res.errs1280 = errs; res.reqs1280 = reqs.filter(u => !u.startsWith('file:///') && !u.startsWith('data:'));
fs.writeFileSync(D + 'adopted/tools/stage_measure_output.json', JSON.stringify(res, null, 1), 'utf8');
console.log('ok'); c.close(); proc.kill();
