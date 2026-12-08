const drive = require('./cdp.js');
const OUT = 'C:/Project/UmanIdea/docs/50_uiux/lead-2/members/04_screens/';
const URL = 'http://127.0.0.1:8805/50_uiux/lead-2/members/04_prototype.html';
const log = [];
const L = (...a) => { const s = a.map(x => typeof x === 'string' ? x : JSON.stringify(x)).join(' '); log.push(s); console.log(s); };
drive(async (b) => {
  const { ev, shot, key, click, tap, sleep, size, go, S } = b;
  const center = async (sel) => ev(`const el=document.querySelector(${JSON.stringify(sel)}); if (getComputedStyle(el).position!=='fixed' && !el.closest('.nextbar')) el.scrollIntoView({block:'center'}); await new Promise(r=>setTimeout(r,30)); const r=el.getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2];`);
  const clickSel = async (sel) => { const p = await center(sel); await click(p[0], p[1]); };
  const put = async (k, r, c) => { await clickSel(`#chips [data-c="${k}"]`); const n = await ev('return __proto.board().n'); await clickSel(`#mine .cell[data-i="${r * n + c}"]`); };
  const measure = async (label) => { const m = await ev(`const els=[...document.querySelectorAll('button, textarea')].filter(e=>e.offsetParent!==null && !e.closest('[hidden]')); const sz=els.map(e=>{const r=e.getBoundingClientRect();return {t:(e.id||e.className||e.tagName)+'', w:Math.round(r.width*10)/10, h:Math.round(r.height*10)/10, tgt: !!e.closest('#tgt')}}).filter(x=>!x.tgt); const small=sz.filter(x=>x.w<44||x.h<44); return {n:sz.length, minW:Math.min(...sz.map(x=>x.w)), minH:Math.min(...sz.map(x=>x.h)), small, sw:document.documentElement.scrollWidth, iw:innerWidth};`); L('MEASURE', label, m); return m; };

  // ---------- 1280x800 데스크톱 전체 흐름 ----------
  await size(1280, 800, false);
  await go(URL + '?fresh=1'); await ev(`localStorage.removeItem('overpaint-plus-proto-v1'); return 1`);
  await go(URL); await sleep(250); await shot(OUT + 'd00_loading_1280.jpg'); await sleep(1100);
  L('screen', await ev('return __proto.screen()'));
  // 입문 1판: 깔린 빨강 칸 마우스 클릭 → 오답 + 노란 테두리
  await clickSel('#peel-board .cell[data-i="1"]'); await sleep(200); await shot(OUT + 'd01_peel1_wrong_blame_1280.jpg');
  L('peel1 wrong msg', await ev(`return document.getElementById('peel-msg').textContent`));
  await measure('peel 1280');
  const peel = async (ks) => { for (const k of ks) { await clickSel(`#peel-board .cell[data-c="${k}"]`); await sleep(420); } await sleep(1600); };
  await peel(['B', 'R']); await clickSel('#btn-peel-next'); await sleep(200);
  await peel(['B', 'R', 'Y']); await clickSel('#btn-peel-next'); await sleep(200);
  await peel(['Y', 'B', 'O', 'G']); await shot(OUT + 'd02_peel3_clear_1280.jpg');
  await clickSel('#btn-peel-next'); await sleep(300);
  await shot(OUT + 'd03_intro-paint_start_1280.jpg'); await measure('play intro 1280');
  // 키보드만으로 1판 클리어 (입문 칠하기)
  L('focus', await ev('return document.activeElement.getAttribute("aria-label")'));
  for (const k of [['3','Digit3','3'], ['ArrowUp'], ['ArrowLeft'], ['Enter','Enter','\r'], ['2','Digit2','2'], ['ArrowDown'], ['ArrowRight'], ['Enter','Enter','\r'], ['1','Digit1','1'], ['ArrowDown'], ['ArrowRight'], ['Enter','Enter','\r']]) await key(k[0], k[1], k[2]);
  await sleep(500); await shot(OUT + 'd04_intro-paint_keyboard_replay_1280.jpg'); await sleep(1200);
  L('kbd clear', await ev(`return {phase: __proto.state().drops.length, sum: document.getElementById('clear-sum').innerText, introDone: __proto.store().intro.done}`));
  await shot(OUT + 'd05_intro-paint_keyboard_clear_1280.jpg');
  await key('n', 'KeyN', 'n'); await sleep(300); L('after N', await ev('return __proto.screen()'));
  await shot(OUT + 'd06_map_first-day_1280.jpg'); await measure('map 1280');
  // 날짜 판
  await clickSel('#btn-today'); await sleep(300);
  const ans = await ev('return __proto.answer()'); L('answer len', ans.length, 'board', await ev('return __proto.board().n'));
  // 첫 방울 위치를 한 칸 옮겨 불일치 유도
  const n = await ev('return __proto.board().n');
  const wrong = ans.map((d, i) => i === 0 ? { color: d.color, r: d.r, c: d.c + 1 < n ? d.c + 1 : d.c - 1 } : d);
  for (const d of wrong) await put(d.color, d.r, d.c);
  await sleep(200); L('mismatch fb', await ev(`return document.getElementById('fb').innerText.split('\\n')[0]`));
  await shot(OUT + 'd07_day_mismatch_split_1280.jpg');
  await clickSel('#mine .marker.diverged'); await sleep(200);
  L('preview', await ev(`return document.getElementById('fb').innerText.split('\\n').slice(0,2).join(' / ')`));
  await shot(OUT + 'd08_day_rewind-preview_1280.jpg');
  await clickSel('#btn-rw-ok'); await sleep(200);
  for (const d of ans) await put(d.color, d.r, d.c);
  await sleep(500); await shot(OUT + 'd09_day_clear_replay-mid_1280.jpg'); await sleep(1500);
  L('clear', await ev(`return {sum: document.getElementById('clear-sum').innerText, fb: document.getElementById('fb').innerText, next: document.getElementById('btn-next').getBoundingClientRect().toJSON()}`));
  await clickSel('#btn-share'); await sleep(300);
  L('share', await ev(`return {box: document.getElementById('share-box').value, msg: document.getElementById('share-msg').textContent, btn: document.getElementById('btn-share').textContent}`));
  await shot(OUT + 'd10_day_clear_share_1280.jpg'); await measure('clear 1280');
  await clickSel('#btn-next'); await sleep(200); await shot(OUT + 'd11_ad-break_1280.jpg');
  L('ad btn disabled', await ev('return document.getElementById("btn-ad-done").disabled'));
  await sleep(2100); await clickSel('#btn-ad-done'); await sleep(300); await shot(OUT + 'd12_map_streak1_1280.jpg');
  L('map', await ev(`return {streak: document.getElementById('streak').innerText, nodes: [...document.querySelectorAll('.node')].map(n=>n.dataset.s)}`));
  // 대조군
  await clickSel('#btn-ctrl'); await sleep(200); await shot(OUT + 'd13_control_start_1280.jpg'); await measure('control 1280');
  await clickSel('#ctrl-board .cell[data-i="15"]'); await sleep(100); L('egg tap', await ev(`return document.getElementById('ctrl-msg').textContent`));
  await clickSel('#ctrl-board .cell[data-i="0"]'); await sleep(100); L('preview tap', await ev(`return document.getElementById('ctrl-msg').textContent + ' | ' + document.getElementById('ctrl-status').textContent`));
  await clickSel('#ctrl-board .cell[data-i="0"]'); await sleep(1500); L('fail', await ev(`return document.getElementById('ctrl-msg').textContent + ' | ' + document.getElementById('ctrl-status').textContent`));
  await shot(OUT + 'd14_control_miss-trace_1280.jpg');
  await clickSel('#ctrl-board .cell[data-i="16"]'); await sleep(100); await clickSel('#ctrl-board .cell[data-i="16"]'); await sleep(2500);
  L('win', await ev(`return document.getElementById('ctrl-msg').textContent + ' | ' + document.getElementById('ctrl-status').textContent`));
  await shot(OUT + 'd15_control_win_1280.jpg');
  await clickSel('#btn-ctrl-back'); await sleep(200);
  // 설정
  await clickSel('#scr-map [data-act="settings"]'); await sleep(150);
  await clickSel('#set-reduce'); await clickSel('#set-sound'); await clickSel('#set-en'); await sleep(150);
  await shot(OUT + 'd16_settings_en_reduce_1280.jpg'); await measure('settings 1280');
  L('settings', await ev('return __proto.store().settings'), 'focusTrapInert', await ev(`return document.getElementById('app').hasAttribute('inert')`));
  await key('Escape'); await sleep(150); await shot(OUT + 'd17_map_en_1280.jpg');
  L('focus after close', await ev('return document.activeElement.getAttribute("aria-label")||document.activeElement.id'));
  await clickSel('#set-ko').catch(()=>{});

  // ---------- 360x740 터치 (탭 이벤트) ----------
  await size(360, 740, true);
  await ev(`localStorage.removeItem('overpaint-plus-proto-v1'); return 1`);
  await go(URL); await sleep(1400);
  L('360 screen', await ev('return __proto.screen()'));
  const tapSel = async (sel) => { const p = await center(sel); await tap(p[0], p[1]); };
  await tapSel('#peel-board .cell[data-c="B"]'); await sleep(450); L('touch peel', await ev(`return document.getElementById('peel-msg').textContent`));
  await measure('peel 360');
  await ev(`const s=JSON.parse(localStorage.getItem('overpaint-plus-proto-v1')); s.intro={done:true,step:4}; s.startDay=null; localStorage.setItem('overpaint-plus-proto-v1', JSON.stringify(s)); return 1`);
  await go(URL); await sleep(1400); await measure('map 360');
  await tapSel('#btn-today'); await sleep(300); await measure('play 360');
  const ans2 = await ev('return __proto.answer()');
  for (const d of ans2.slice(0, -1)) { await tapSel(`#chips [data-c="${d.color}"]`); const n2 = await ev('return __proto.board().n'); await tapSel(`#mine .cell[data-i="${d.r * n2 + d.c}"]`); }
  // 마지막 방울은 일부러 1칸 옆 → 불일치 → 쓴 칩 1탭 미리보기
  const last = ans2[ans2.length - 1], n3 = await ev('return __proto.board().n');
  await tapSel(`#chips [data-c="${last.color}"]`); await tapSel(`#mine .cell[data-i="${last.r * n3 + (last.c + 1 < n3 ? last.c + 1 : last.c - 1)}"]`); await sleep(150);
  await tapSel(`#chips [data-c="${last.color}"]`); await sleep(150);
  L('360 preview confirm in view', await ev(`const r=document.getElementById('btn-rw-ok').getBoundingClientRect(); return {top:r.top,bottom:r.bottom,vh:innerHeight}`));
  await shot(OUT + 'e01_touch_rewind-preview_360.jpg');
  await tapSel('#btn-rw-ok'); await sleep(150);
  await tapSel(`#chips [data-c="${last.color}"]`); await tapSel(`#mine .cell[data-i="${last.r * n3 + last.c}"]`);
  await sleep(1800); await shot(OUT + 'e02_touch_clear_fixed-next_360.jpg');
  L('360 clear', await ev(`const r=document.getElementById('btn-next').getBoundingClientRect(); const m=document.querySelector('#mine').getBoundingClientRect(); const s=document.getElementById('clear-sum').getBoundingClientRect(); return {next:[r.top,r.bottom], vh:innerHeight, sumTop:s.top, mineBottom:m.bottom, sw:document.documentElement.scrollWidth, sum:document.getElementById('clear-sum').innerText}`));
  await measure('clear 360');
  await tapSel('#btn-next'); await sleep(2300); await measure('ad 360'); await tapSel('#btn-ad-done'); await sleep(300);
  await tapSel('#btn-ctrl'); await sleep(200); await measure('control 360');
  await shot(OUT + 'e03_touch_control_360.jpg');

  // ---------- Web Audio 없음 ----------
  await S('Page.addScriptToEvaluateOnNewDocument', { source: 'window.AudioContext = undefined; window.webkitAudioContext = undefined;' });
  await size(1280, 800, false);
  await ev(`const s=JSON.parse(localStorage.getItem('overpaint-plus-proto-v1')); s.days={}; s.settings={sound:true,reduce:false,lang:'ko'}; localStorage.setItem('overpaint-plus-proto-v1', JSON.stringify(s)); return 1`);
  await go(URL); await sleep(1400);
  L('noaudio AC', await ev('return typeof window.AudioContext'));
  await clickSel('#btn-today'); await sleep(200);
  const ans3 = await ev('return __proto.answer()'); for (const d of ans3) await put(d.color, d.r, d.c);
  await sleep(1800); L('noaudio clear', await ev(`return document.getElementById('clear-sum').innerText`));
  await shot(OUT + 'd18_no-webaudio_clear_1280.jpg');

  // ---------- 저장소 막힘 ----------
  await S('Page.addScriptToEvaluateOnNewDocument', { source: 'Storage.prototype.setItem = function(){ throw new Error("QuotaExceededError (test)"); };' });
  await go(URL + '?fresh=1'); await sleep(1400);
  await clickSel('#peel-board .cell[data-c="B"]'); await sleep(500);
  L('storage blocked', await ev(`return {bar: document.getElementById('savebar').textContent, hidden: document.getElementById('savebar').hidden, saveOk: __proto.saveOk(), screen: __proto.screen()}`));
  await shot(OUT + 'd19_storage-blocked_notice_1280.jpg');

  // ---------- 집계 ----------
  const exc = b.events.filter(e => e.method === 'Runtime.exceptionThrown');
  const cerr = b.events.filter(e => e.method === 'Runtime.consoleAPICalled' && e.params.type === 'error');
  const lerr = b.events.filter(e => e.method === 'Log.entryAdded' && e.params.entry.level === 'error');
  const reqs = b.events.filter(e => e.method === 'Network.requestWillBeSent').map(e => e.params.request.url);
  L('EXCEPTIONS', exc.length, exc.map(e => e.params.exceptionDetails.exception && e.params.exceptionDetails.exception.description).slice(0, 5));
  L('CONSOLE_ERRORS', cerr.length, 'LOG_ERRORS', lerr.length, lerr.map(e => e.params.entry.text + ' ' + (e.params.entry.url||'')).slice(0, 5));
  const uniq = {}; reqs.forEach(u => { uniq[u] = (uniq[u] || 0) + 1; });
  L('REQUESTS', reqs.length, uniq);
  require('fs').writeFileSync('run-log.txt', log.join('\n'));
}).catch(e => { console.error('FAIL', e); require('fs').writeFileSync('run-log.txt', log.join('\n') + '\nFAIL ' + e); process.exit(1); });
