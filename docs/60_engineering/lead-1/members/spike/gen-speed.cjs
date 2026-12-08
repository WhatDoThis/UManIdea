// 스파이크 S3·A4: 생성기 속도·결정성·실행 시 검증 비용 실측 (node 내장 os·perf_hooks·crypto·fs 만 사용)
// 실행: node docs/60_engineering/lead-1/members/spike/gen-speed.cjs [반복=5]   (작업 폴더 C:\Project\UmanIdea)
// 생성 루프 = 02_generator-and-difficulty.md 1장 흐름도의 '출제 조건 A + 요일 사양' 부분만 JS 로 옮긴 스파이크.
//   판정 함수는 프로토타입 overpaint-engine.js 의 paint·verifyBoard·maxLayers 를 그대로 씀 (수정 없이 require)
//   기준 B·C·D(다양성·재발 방지) 는 JS 엔진에 없어 미포함 → 실제 묶음 생성 시간의 하한값
//   난수 = mulberry32 (mix-engine.js rng 와 같은 식). Python random(MT) 과 수열이 달라 판 내용은 Python 묶음과 다름
'use strict';
const os = require('node:os');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { performance } = require('node:perf_hooks');

const ROOT = path.resolve(__dirname, '../../../../..');
const E = require(path.join(ROOT, 'docs/80_gameplay/prototypes/engine/overpaint-engine.js'));
const MIX = require(path.join(ROOT, 'docs/80_gameplay/prototypes/engine/mix-engine.js'));
const REPS = Number(process.argv[2] || 5);
const COLORS = 'RBYGPO';
// colorsOf 는 엔진에서 export 되지 않아 엔진 63~67행과 같은 식을 복제
function colorsOf(t) { const s = {}; for (const x of t) if (x) s[x] = true; return Object.keys(s).sort(); }

function rng(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// 요일 사양: 02 문서 8장 표 (현행). need·층 조건만 반영
const SPECS = {
  '월·화': { n: 5, k: 4, count: 104, ok: (v) => true },
  '수·목': { n: 6, k: 6, count: 104, ok: (v) => true },
  '금': { n: 5, k: 6, count: 53, ok: (v) => v.need >= 1 },
  '토': { n: 5, k: 6, count: 52, ok: (v, b, d) => v.need >= 1 && E.maxLayers(b.n, d) >= 4 },
  '일': { n: 5, k: 6, count: 52, ok: (v) => v.need >= 2 }
};

// 칸 k개 무작위 → 순서 섞기 (Python random_seq 와 같은 구조: sample 후 shuffle)
function randomDrops(rnd, n, k) {
  const cells = [];
  for (let i = 0; i < n * n; i++) cells.push(i);
  for (let i = 0; i < k; i++) { const j = i + Math.floor(rnd() * (n * n - i)); [cells[i], cells[j]] = [cells[j], cells[i]]; }
  const seq = [];
  for (let i = 0; i < k; i++) seq.push({ color: COLORS[i], r: Math.floor(cells[i] / n), c: cells[i] % n });
  for (let i = k - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [seq[i], seq[j]] = [seq[j], seq[i]]; }
  return seq;
}

function genOne(rnd, spec) {
  let tries = 0;
  for (;;) {
    tries++;
    const drops = randomDrops(rnd, spec.n, spec.k);
    const target = E.paint(spec.n, drops);
    const colors = colorsOf(target);
    if (colors.length !== spec.k) continue;                                  // 전 색 노출
    const cover = target.filter((x) => x !== null).length;
    if (cover > 0.85 * spec.n * spec.n) continue;                            // 덮인 비율 85% 이하
    const board = { n: spec.n, K: spec.k, colors, target };
    const v = E.verifyBoard(board);                                          // 위치 유일 + 무추측
    if (!v.pass) continue;
    if (!spec.ok(v, board, drops)) continue;                                 // 요일 사양
    return { board, drops, tries };
  }
}

function genYear(seed) {
  const rnd = rng(seed);
  const out = [], per = {};
  for (const name of Object.keys(SPECS)) {
    const spec = SPECS[name];
    per[name] = { ms: [], tries: 0 };
    for (let i = 0; i < spec.count; i++) {
      const t0 = performance.now();
      const g = genOne(rnd, spec);
      per[name].ms.push(performance.now() - t0);
      per[name].tries += g.tries;
      out.push({ spec: name, target: g.board.target.map((x) => x || '.').join(''), drops: g.drops });
    }
  }
  return { out, per };
}

const med = (a) => { const s = a.slice().sort((x, y) => x - y); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const f = (x, d = 3) => x.toFixed(d);

// ---- 기기 사양 ----
const cpu = os.cpus();
console.log('# gen-speed  node ' + process.version + '  반복 ' + REPS + '회');
console.log('기기: ' + os.type() + ' ' + os.release() + ' ' + os.arch() + ' | CPU ' + cpu[0].model.trim() + ' x' + cpu.length +
  ' (' + cpu[0].speed + ' MHz) | RAM ' + f(os.totalmem() / 2 ** 30, 1) + ' GiB | 여유 ' + f(os.freemem() / 2 ** 30, 1) + ' GiB');

// ---- 1) 365판 일괄 생성 (같은 시드 REPS 회) ----
const SEED = 20262027;
const totals = [], hashes = [], perSpec = {};
for (let r = 0; r < REPS; r++) {
  const t0 = performance.now();
  const y = genYear(SEED);
  totals.push(performance.now() - t0);
  hashes.push(crypto.createHash('sha256').update(JSON.stringify(y.out)).digest('hex').slice(0, 12));
  for (const k of Object.keys(y.per)) {
    (perSpec[k] = perSpec[k] || { med: [], tries: y.per[k].tries, n: y.per[k].ms.length }).med.push(med(y.per[k].ms));
    perSpec[k].mean = (perSpec[k].mean || []).concat([y.per[k].ms.reduce((a, b) => a + b, 0) / y.per[k].ms.length]);
  }
}
console.log('\n[1] 365판 일괄 생성 (시드 ' + SEED + ', 출제 조건 A + 요일 사양, 기준 B·C·D 제외)');
console.log('회차별 총 ms: ' + totals.map((x) => f(x, 1)).join(' / ') + '  → 중앙값 ' + f(med(totals), 1) + ' ms');
console.log('회차별 결과 sha256 앞 12자: ' + hashes.join(' / ') + '  → ' + (new Set(hashes).size === 1 ? '전 회차 동일 (결정적)' : '불일치'));
console.log(['사양', '판 수', '시도 수', '수율(%)', '판당 ms 중앙값(5회 중앙값)', '판당 ms 평균(5회 중앙값)'].join('\t'));
for (const k of Object.keys(perSpec)) {
  const p = perSpec[k];
  console.log([k, p.n, p.tries, f(100 * p.n / p.tries, 3), f(med(p.med), 4), f(med(p.mean), 4)].join('\t'));
}

// ---- 2) 다른 시드 → 다른 묶음 (시드가 결과를 정함) ----
const other = crypto.createHash('sha256').update(JSON.stringify(genYear(SEED + 1).out)).digest('hex').slice(0, 12);
console.log('시드 ' + (SEED + 1) + ' sha256 앞 12자: ' + other + ' (시드 ' + SEED + ' 와 ' + (other === hashes[0] ? '같음' : '다름') + ')');

// ---- 3) 실행 시 검증 비용: 빌드 묶음 daily_2027 365판 verifyBoard ----
const pack = JSON.parse(fs.readFileSync(path.join(ROOT, 'docs/80_gameplay/boards/daily_2027.json'), 'utf8'));
const boards = pack.boards.map((b) => {
  const target = b.target.split('').map((c) => (c === '.' ? null : c));
  return { meta: b, board: { n: b.n, K: b.k, colors: colorsOf(target), target } };
});
const vt = []; let pass = 0, needEq = 0;
for (let r = 0; r < REPS; r++) {
  pass = 0; needEq = 0;
  const t0 = performance.now();
  for (const x of boards) { const v = E.verifyBoard(x.board); if (v.pass) pass++; if (v.need === x.meta.m.need) needEq++; }
  vt.push(performance.now() - t0);
}
console.log('\n[3] daily_2027.json 365판 JS verifyBoard (실행 시 검증 비용)');
console.log('회차별 총 ms: ' + vt.map((x) => f(x, 1)).join(' / ') + '  → 중앙값 ' + f(med(vt), 1) + ' ms, 판당 ' + f(med(vt) / boards.length, 4) + ' ms');
console.log('통과 ' + pass + ' / ' + boards.length + ', need 값이 묶음 m.need 와 일치 ' + needEq + ' / ' + boards.length);

// ---- 4) 프로토타입 기존 생성 함수: mix-engine buildBoards() (연습 2 + E7a 9 = 생성 11판) ----
const mt = []; let tries = 0, cnt = 0;
for (let r = 0; r < REPS; r++) {
  const t0 = performance.now();
  const b = MIX.buildBoards();
  mt.push(performance.now() - t0);
  const all = b.practice.concat(b.e7a).filter((x) => x.tries !== null);
  cnt = all.length; tries = all.reduce((a, x) => a + x.tries, 0);
}
console.log('\n[4] mix-engine.js buildBoards() (프로토타입 내장 생성 함수, 참고)');
console.log('회차별 총 ms: ' + mt.map((x) => f(x, 1)).join(' / ') + '  → 중앙값 ' + f(med(mt), 1) + ' ms, 생성 ' + cnt + '판, 시도 ' + tries + '회, 판당 ' + f(med(mt) / cnt, 3) + ' ms');
