// 재작업 1회차 검증 구동 (Edge 헤드리스 + CDP, Node 내장 기능만 사용, 설치 0)
const drive = require('./cdp.js');
const fs = require('fs');
const OUT = 'C:/Project/UmanIdea/docs/50_uiux/lead-2/members/04_screens/r1/';
const URL = 'http://127.0.0.1:8805/50_uiux/lead-2/members/04_prototype.html';
const KEY = 'overpaint-plus-proto-v2';
const log = []; const used = {};
const L = (...a) => { const s = a.map(x => typeof x === 'string' ? x : JSON.stringify(x)).join(' '); log.push(s); console.log(s); };
drive(async (b) => {
  const { ev, shot, key, click, tap, sleep, size, go, S } = b;
  const center = async (sel) => ev(`const el=document.querySelector(${JSON.stringify(sel)}); if(!el) throw new Error('no '+${JSON.stringify(sel)}); if (getComputedStyle(el).position!=='fixed' && !el.closest('.nextbar')) el.scrollIntoView({block:'center'}); await new Promise(r=>setTimeout(r,30)); const r=el.getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2];`);
  let touch = false;
  const hit = async (sel) => { const p = await center(sel); if (touch) await tap(p[0], p[1]); else await click(p[0], p[1]); };
  const n = async () => ev('return __proto.board().n');
  const put = async (k, r, c) => { await hit(`#chips [data-c="${k}"]`); const nn = await n(); await hit(`#mine .cell[data-i="${r * nn + c}"]`); };
  const screen = async () => ev('return __proto.screen()');
  const keys = async () => { const u = await ev('return __proto.usedKeys()'); Object.keys(u).forEach(k => used[k] = (used[k] || 0) + u[k]); };
  const measure = async (label) => { const m = await ev(`const els=[...document.querySelectorAll('button, textarea')].filter(e=>e.offsetParent!==null && !e.closest('[hidden]') && !e.closest('[inert]')); const sz=els.map(e=>{const r=e.getBoundingClientRect();return {t:(e.id||e.className||e.tagName)+'', w:Math.round(r.width*10)/10, h:Math.round(r.height*10)/10}}); const small=sz.filter(x=>x.w<44||x.h<44); return {n:sz.length, minW:Math.min(...sz.map(x=>x.w)), minH:Math.min(...sz.map(x=>x.h)), small, sw:document.documentElement.scrollWidth, iw:innerWidth};`); L('MEASURE', label, m); return m; };
  const fb = async () => ev(`return document.getElementById('fb').innerText.replace(/\\n+/g,' / ')`);
  const kbPut = async (idx, r, c) => {   // 키보드만: 숫자 칩 → 방향키 → Enter
    await key(String(idx + 1), 'Digit' + (idx + 1), String(idx + 1));
    const nn = await n(); let cur = +(await ev(`return document.getElementById('mine').dataset.cur`));
    let cr = Math.floor(cur / nn), cc = cur % nn;
    while (cr > r) { await key('ArrowUp'); cr--; } while (cr < r) { await key('ArrowDown'); cr++; }
    while (cc > c) { await key('ArrowLeft'); cc--; } while (cc < c) { await key('ArrowRight'); cc++; }
    await key('Enter', 'Enter', '\r');
  };
  const colorsIdx = async (k) => ['R','B','Y','G','P','O'].indexOf(k);
  const startApp = async () => { await sleep(1300); };

  // ================= A. 1280×800 마우스 + 키보드 =================
  await size(1280, 800, false);
  await go(URL + '?fresh=1'); await ev(`localStorage.clear(); return 1`);
  await go(URL); await sleep(250); await shot(OUT + 'd00_loading_1280.jpg');
  await startApp(); L('A screen', await screen(), 'skip visible', await ev(`return !document.getElementById('btn-skip').hidden`));
  await measure('peel 1280');
  await hit('#peel-board .cell[data-i="1"]'); await sleep(200); await shot(OUT + 'd01_peel1_locked_1280.jpg');
  L('peel locked msg', await ev(`return document.getElementById('peel-msg').textContent`));
  const peel = async (ks) => { for (const k of ks) { await hit(`#peel-board .cell[data-c="${k}"]`); await sleep(420); } await sleep(1600); };
  await peel(['B', 'R']); await hit('#btn-peel-next'); await sleep(200);
  await peel(['B', 'R', 'Y']); await hit('#btn-peel-next'); await sleep(200);
  await peel(['Y', 'B', 'O', 'G']); await shot(OUT + 'd02_peel3_done_1280.jpg');
  L('peel3 msg', await ev(`return document.getElementById('peel-msg').textContent + ' | btn=' + document.getElementById('btn-peel-next').textContent`));
  await hit('#btn-peel-next'); await sleep(300);
  await shot(OUT + 'd03_intro-paint_start_1280.jpg'); await measure('intro paint 1280');
  // 키보드만으로 입문 칠하기 클리어
  L('intro paint fb', await fb()); for (const d of await ev('return __proto.answer()')) await kbPut(await colorsIdx(d.color), d.r, d.c);
  await sleep(450); await shot(OUT + 'd04_intro-paint_keyboard_replay_1280.jpg'); await sleep(1200);
  L('kbd intro clear', await ev(`return {fb: document.getElementById('fb').innerText, sum: document.getElementById('clear-sum').innerText, next: document.getElementById('btn-next').textContent, introDone: __proto.store().intro.done}`));
  await shot(OUT + 'd05_intro-paint_clear_1280.jpg');
  await key('n', 'KeyN', 'n'); await sleep(300); L('after N', await screen());
  await shot(OUT + 'd06_map_first-day_1280.jpg'); await measure('map 1280');
  L('map first', await ev('return document.getElementById("scr-map").innerText.split(String.fromCharCode(10)).filter(Boolean).join(" / ")'));
  // 입문 직후 첫 날짜판 = 광고 0
  await hit('#btn-today'); await sleep(300); L('first day screen (no ad expected)', await screen(), await ev('return __proto.adLog()'));
  await measure('play 1280'); L('day start fb', await fb());
  await key('?', 'Slash', '?'); await sleep(150); L('rules panel', await fb()); await shot(OUT + 'd06b_rules-panel_1280.jpg'); await key('Escape'); await sleep(100);
  const ans = await ev('return __proto.answer()'); const nn = await n();
  L('D0 board', nn, 'K', ans.length);
  const wrong = ans.map((d, i) => i === 0 ? { color: d.color, r: d.r, c: d.c + 1 < nn ? d.c + 1 : d.c - 1 } : d);
  for (const d of wrong) await put(d.color, d.r, d.c);
  await sleep(200); L('mismatch fb', await fb());
  await shot(OUT + 'd07_day_mismatch_split_1280.jpg');
  await hit('#mine .marker.diverged'); await sleep(200);
  L('preview', await fb()); await shot(OUT + 'd08_day_rewind-preview_1280.jpg');
  await hit('#btn-rw-ok'); await sleep(200); L('rewound', await fb());
  const placed = await ev('return __proto.state().drops.map(d=>d.color)');
  for (const d of ans) if (placed.indexOf(d.color) < 0) await put(d.color, d.r, d.c);
  await sleep(500); await shot(OUT + 'd09_day_clear_replay-mid_1280.jpg'); await sleep(1800);
  L('D0 clear', await ev(`return {fb: document.getElementById('fb').innerText, sum: document.getElementById('clear-sum').innerText, next: document.getElementById('btn-next').textContent, nextRect: document.getElementById('btn-next').getBoundingClientRect().toJSON(), vh: innerHeight}`));
  await hit('#btn-share'); await sleep(1500);
  L('share D0', await ev(`return {box: document.getElementById('share-box').value, msg: document.getElementById('share-msg').textContent}`));
  await shot(OUT + 'd10_day_clear_share_1280.jpg'); await measure('clear 1280');
  await hit('#btn-next'); await sleep(300); L('after 지도 보기', await screen(), await ev('return __proto.adLog()'));
  // 이틀 넘기기 → 놓친 날 + 끊김 문구
  await hit('#scr-map [data-act="settings"]'); await sleep(150); await hit('#set-day'); await hit('#set-day'); await key('Escape'); await sleep(200);
  L('map D+2', await ev(`return {streak: document.getElementById('streak').innerText, nodes: [...document.querySelectorAll('.node')].map(n=>n.dataset.s+':'+n.innerText.replace(/\\n/g,' '))}`));
  await shot(OUT + 'd11_map_missed-past_streak-broken_1280.jpg');
  // 지도 → 판 진입 = 광고 휴식점 ②
  await hit('#btn-today'); await sleep(200); L('screen after today', await screen()); await shot(OUT + 'd12_ad-break_map-to-board_1280.jpg');
  await sleep(2300); L('after ad', await screen());
  // 여분 소진 실패 유도: 첫 방울 틀리게 → Backspace+Enter 로 마지막 방울 되감고 다시 놓기 반복
  const ans2 = await ev('return __proto.answer()'); const n2 = await n();
  const w2 = ans2.map((d, i) => i === 0 ? { color: d.color, r: d.r, c: d.c + 1 < n2 ? d.c + 1 : d.c - 1 } : d);
  for (const d of w2) await put(d.color, d.r, d.c);
  for (let i = 0; i < 6; i++) {
    const st = await ev('return __proto.state()'); const ph = await ev(`return document.getElementById('fb').innerText`);
    if (st.s === 0 && st.drops.length === ans2.length) break;
    await key('Backspace', 'Backspace'); await sleep(100);
    if (i === 0) { L('backspace preview', await fb()); await shot(OUT + 'd13_keyboard_backspace-preview_1280.jpg'); }
    await key('Enter', 'Enter', '\r'); await sleep(150);
    const last = w2[w2.length - 1]; await put(last.color, last.r, last.c); await sleep(150);
  }
  L('fail fb', await fb(), await ev('return __proto.state()'));
  await shot(OUT + 'd14_fail_out-of-spare_1280.jpg');
  // 재도전(R) → 키보드만으로 정답 → 완성
  await key('r', 'KeyR', 'r'); await sleep(200); L('after R', await fb());
  for (const d of ans2) await kbPut(await colorsIdx(d.color), d.r, d.c);
  await sleep(2400);
  L('kbd D2 clear', await ev(`return {fb: document.getElementById('fb').innerText, sum: document.getElementById('clear-sum').innerText, next: document.getElementById('btn-next').textContent}`));
  await key('s', 'KeyS', 's'); await sleep(1500);
  L('share D2 (S key)', await ev(`return {box: document.getElementById('share-box').value, msg: document.getElementById('share-msg').textContent}`));
  await shot(OUT + 'd15_retry-clear_share-B_1280.jpg');
  // 다음 판(N) = 광고 휴식점 ① → 지난 판
  await key('n', 'KeyN', 'n'); await sleep(200); L('after N', await screen()); await shot(OUT + 'd16_ad-break_next-board_1280.jpg');
  await sleep(2300); L('next board', await screen(), await ev('return __proto.store().days ? Object.keys(__proto.store().days) : null'));
  await hit('#btn-giveup'); await sleep(150); L('giveup confirm', await fb()); await shot(OUT + 'd16b_giveup-confirm_1280.jpg'); await hit('#btn-gu-yes'); await sleep(150); L('giveup fail', await fb());
  await key('a', 'KeyA', 'a'); await sleep(1300); L('answer replay', await fb()); await shot(OUT + 'd16c_answer-replay_1280.jpg'); await sleep(6200); L('after replay', await fb());
  await key('r', 'KeyR', 'r'); await sleep(200);
  const ans3 = await ev('return __proto.answer()');
  for (const d of ans3) await put(d.color, d.r, d.c);
  await sleep(2400);
  L('past clear', await ev(`return {fb: document.getElementById('fb').innerText, sum: document.getElementById('clear-sum').innerText, next: document.getElementById('btn-next').textContent}`));
  await hit('#btn-next'); await sleep(300);
  L('map end', await ev(`return {streak: document.getElementById('streak').innerText, nodes: [...document.querySelectorAll('.node')].map(n=>n.dataset.s+':'+n.innerText.replace(/\\n/g,' '))}`));
  await shot(OUT + 'd17_map_past-cleared_1280.jpg');
  await hit('.node[data-s="locked"]'); await sleep(150); L('locked note', await ev(`return document.getElementById('map-note').textContent`));
  // 판 → 지도(◀) = 광고 0 확인
  await hit('.node[data-s="clear"]:not([data-k="intro"])'); await sleep(2300); await hit('#btn-back'); await sleep(200);
  L('AD LOG', await ev('return __proto.adLog()'));
  // 설정: 움직임 줄이기 · 소리 끔 · 영어 · 글자 단축키 끔
  await hit('#scr-map [data-act="settings"]'); await sleep(150);
  await hit('#set-reduce'); await hit('#set-sound'); await hit('#set-en'); await hit('#set-letters'); await sleep(150);
  await shot(OUT + 'd18_settings_en_1280.jpg'); await measure('settings 1280');
  L('settings', await ev('return __proto.store().settings'), 'inert', await ev(`return document.getElementById('app').hasAttribute('inert')`));
  for (let i = 0; i < 12; i++) await key('Tab');
  L('focus trapped', await ev(`return document.getElementById('settings').contains(document.activeElement)`));
  await key('Escape'); await sleep(150); await shot(OUT + 'd19_map_en_1280.jpg');
  L('focus after close', await ev('return document.activeElement.getAttribute("aria-label")||document.activeElement.id'));
  L('EN texts', await ev(`return document.getElementById('scr-map').innerText.slice(0,200)`));
  // 글자 단축키 끔 확인: 판에서 H 눌러도 힌트 0
  await hit('.node[data-s="clear"]:not([data-k="intro"])'); await sleep(2300);
  await key('m', 'KeyM', 'm'); await sleep(150); L('M with letters off → screen', await screen());
  await keys();

  // ================= B. ?arm=chain (1280) =================
  const before = await ev(`return localStorage.getItem('${KEY}')`);
  await go(URL + '?arm=chain'); await startApp();
  L('chain screen', await screen(), await ev(`return document.getElementById('scr-ctrl').innerText.slice(0,160)`));
  await shot(OUT + 'd20_chain_start_1280.jpg'); await measure('chain 1280');
  await hit('#ctrl-board .cell[data-i="15"]'); await sleep(100); L('bead tap', await ev(`return document.getElementById('ctrl-msg').textContent`));
  await hit('#ctrl-board .cell[data-i="0"]'); await sleep(100); L('preview tap', await ev(`return document.getElementById('ctrl-msg').textContent + ' | ' + document.getElementById('ctrl-status').textContent`));
  await hit('#ctrl-board .cell[data-i="0"]'); await sleep(1600); L('miss', await ev(`return document.getElementById('ctrl-msg').textContent + ' | ' + document.getElementById('ctrl-status').textContent`));
  await shot(OUT + 'd21_chain_miss-trace_1280.jpg');
  await hit('#ctrl-board .cell[data-i="16"]'); await sleep(100); await hit('#btn-cb-ok'); await sleep(2600);
  L('win', await ev(`return document.getElementById('ctrl-msg').textContent + ' | ' + document.getElementById('ctrl-status').textContent`), 'chainKey', await ev('return __proto.chain()'));
  await shot(OUT + 'd22_chain_win_1280.jpg');
  const after = await ev(`return localStorage.getItem('${KEY}')`);
  L('main store unchanged by chain (days/streak)', JSON.stringify(JSON.parse(before).days) === JSON.stringify(JSON.parse(after).days));
  L('chain has map/share/back', await ev(`return {map: !!document.querySelector('#scr-ctrl .node'), share: !!document.querySelector('#scr-ctrl #btn-share'), back: !!document.querySelector('#scr-ctrl #btn-back')}`));
  await keys();

  // ================= C. 360×640 터치 =================
  touch = true;
  await size(360, 640, true);
  await ev(`localStorage.clear(); return 1`);
  await go(URL); await sleep(300); await shot(OUT + 'm00_loading_360x640.jpg'); await startApp();
  await measure('peel 360x640'); await shot(OUT + 'm01_peel1_skip_360x640.jpg');
  await hit('#peel-board .cell[data-c="B"]'); await sleep(450); L('touch peel', await ev(`return document.getElementById('peel-msg').textContent`));
  await hit('#btn-skip'); await sleep(150); L('skip confirm', await ev(`return document.getElementById('skip-confirm').innerText`)); await shot(OUT + 'm01b_skip-confirm_360x640.jpg'); await hit('#btn-skip-yes'); await sleep(300); L('skip → ', await screen());
  await measure('map 360x640'); await shot(OUT + 'm02_map_after-skip_360x640.jpg');
  L('map today btn in view', await ev(`const r=document.getElementById('btn-today').getBoundingClientRect(); return {top:r.top,bottom:r.bottom,vh:innerHeight}`));
  await hit('#btn-today'); await sleep(300); L('360 first day', await screen(), await ev('return __proto.adLog()'));
  await measure('play 360x640'); await shot(OUT + 'm03_play_start_360x640.jpg');
  const a4 = await ev('return __proto.answer()'); const n4 = await n();
  for (const d of a4.slice(0, -1)) await put(d.color, d.r, d.c);
  const l4 = a4[a4.length - 1];
  await hit(`#chips [data-c="${l4.color}"]`); await hit(`#mine .cell[data-i="${l4.r * n4 + (l4.c + 1 < n4 ? l4.c + 1 : l4.c - 1)}"]`); await sleep(150);
  await shot(OUT + 'm04_mismatch_360x640.jpg');
  await hit(`#chips [data-c="${l4.color}"]`); await sleep(150);
  L('360x640 preview confirm in view', await ev(`const r=document.getElementById('btn-rw-ok').getBoundingClientRect(); return {top:r.top,bottom:r.bottom,vh:innerHeight, fb: document.getElementById('fb').innerText}`));
  await shot(OUT + 'm05_rewind-preview_360x640.jpg');
  await hit('#btn-rw-ok'); await sleep(150);
  await put(l4.color, l4.r, l4.c); await sleep(2200); await shot(OUT + 'm06_clear_fixed-next_360x640.jpg');
  L('360x640 clear', await ev(`const r=document.getElementById('btn-next').getBoundingClientRect(); return {next:[r.top,r.bottom], vh:innerHeight, gap: innerHeight-r.bottom, sw:document.documentElement.scrollWidth, sum:document.getElementById('clear-sum').innerText}`));
  await measure('clear 360x640');
  await hit('#btn-next'); await sleep(300); await measure('map 360x640 end');
  await hit('#scr-map [data-act="settings"]'); await sleep(150); await measure('settings 360x640'); await shot(OUT + 'm07_settings_360x640.jpg'); await hit('#btn-set-close');
  await go(URL + '?arm=chain'); await startApp(); await measure('chain 360x640'); await shot(OUT + 'm08_chain_360x640.jpg');
  await keys();

  // ================= D. 360×740 터치 =================
  await size(360, 740, true);
  await ev(`localStorage.clear(); return 1`);
  await go(URL); await startApp(); await shot(OUT + 'e00_peel1_360x740.jpg'); await measure('peel 360x740');
  await hit('#btn-skip'); await sleep(150); await hit('#btn-skip-yes'); await sleep(200); await measure('map 360x740'); await shot(OUT + 'e01_map_360x740.jpg');
  await hit('#btn-today'); await sleep(300); await measure('play 360x740');
  const a5 = await ev('return __proto.answer()'); for (const d of a5) await put(d.color, d.r, d.c);
  await sleep(2200); await shot(OUT + 'e02_clear_360x740.jpg');
  L('360x740 clear', await ev(`const r=document.getElementById('btn-next').getBoundingClientRect(); return {next:[r.top,r.bottom], vh:innerHeight, gap: innerHeight-r.bottom, sw:document.documentElement.scrollWidth}`));
  await measure('clear 360x740');
  await keys();
  touch = false;

  // ================= E. Web Audio 없음 =================
  await S('Page.addScriptToEvaluateOnNewDocument', { source: 'window.AudioContext = undefined; window.webkitAudioContext = undefined;' });
  await size(1280, 800, false);
  await go(URL); await startApp(); L('noaudio AC', await ev('return typeof window.AudioContext'), await screen());
  await hit('.node[data-s="clear"]:not([data-k="intro"])').catch(async () => { await hit('#btn-today'); });
  await sleep(2300);
  L('noaudio screen', await screen(), await ev(`return document.getElementById('clear-sum').innerText`));
  await ev(`localStorage.setItem('${KEY}', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('${KEY}')), {days:{}}))); return 1`);
  await go(URL); await startApp(); await hit('#btn-today'); await sleep(2400);
  const a6 = await ev('return __proto.answer()'); for (const d of a6) await put(d.color, d.r, d.c);
  await sleep(2000); L('noaudio clear', await ev(`return document.getElementById('clear-sum').innerText`));
  await shot(OUT + 'd23_no-webaudio_clear_1280.jpg');

  // ================= F. 저장소 막힘 =================
  await S('Page.addScriptToEvaluateOnNewDocument', { source: 'Storage.prototype.setItem = function(){ throw new Error("blocked (test)"); };' });
  await go(URL + '?fresh=1'); await startApp();
  await hit('#peel-board .cell[data-c="B"]'); await sleep(500);
  L('storage blocked', await ev(`return {bar: document.getElementById('savebar').textContent, hidden: document.getElementById('savebar').hidden, err: __proto.saveErr(), screen: __proto.screen()}`));
  await shot(OUT + 'd24_storage-blocked_notice_1280.jpg');
  const strKeys = await ev('return __proto.strKeys()');

  // ================= 집계 =================
  const exc = b.events.filter(e => e.method === 'Runtime.exceptionThrown');
  const cerr = b.events.filter(e => e.method === 'Runtime.consoleAPICalled' && e.params.type === 'error');
  const lerr = b.events.filter(e => e.method === 'Log.entryAdded' && e.params.entry.level === 'error');
  const reqs = b.events.filter(e => e.method === 'Network.requestWillBeSent').map(e => e.params.request.url);
  L('EXCEPTIONS', exc.length, exc.map(e => e.params.exceptionDetails.exception && e.params.exceptionDetails.exception.description).slice(0, 5));
  L('CONSOLE_ERRORS', cerr.length, 'LOG_ERRORS', lerr.length, lerr.map(e => e.params.entry.text + ' ' + (e.params.entry.url || '')).slice(0, 5));
  const uniq = {}; reqs.forEach(u => { uniq[u] = (uniq[u] || 0) + 1; });
  L('REQUESTS', reqs.length, uniq, 'NON_LOCAL', reqs.filter(u => !u.startsWith('http://127.0.0.1:8805/')).length);
  const cat = k => k.startsWith('proto_') ? 'proto' : (k.startsWith('x03_') ? 'x03' : 'k03');
  const cnt = { k03: 0, x03: 0, proto: 0 }; strKeys.forEach(k => cnt[cat(k)]++);
  const ucnt = { k03: 0, x03: 0, proto: 0 }; Object.keys(used).forEach(k => ucnt[cat(k)]++);
  L('STR_KEYS', strKeys.length, cnt, 'USED_KEYS', Object.keys(used).length, ucnt, 'USED_PROTO', Object.keys(used).filter(k => cat(k) === 'proto'));
  fs.writeFileSync(__dirname + '/run2-log.txt', log.join('\n'));
}).catch(e => { console.error('FAIL', e); fs.writeFileSync(__dirname + '/run2-log.txt', log.join('\n') + '\nFAIL ' + e); process.exit(1); });
