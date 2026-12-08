// 판 묶음 v2 스키마(mode 분기) 검증 스파이크 — 설계 검증용, 제품 코드 아님 (D6)
// 검수 3회차 정정 (2026-12-08): 시험 라벨 C1~C9 → SC1~SC9 (보완본 5.3 표·본문 2.7 과 통일), 첫 출력 줄에 정정 표기
// 실행: node docs/60_engineering/lead-1/spike/schema-check.cjs  (작업 폴더 = C:\Project\UmanIdea)
// 의존성 0: draft 2020-12 하위 집합 검증기 직접 구현 (설치 0)
// 지원 키워드: $ref(#/$defs) type enum const pattern minimum maximum minItems maxItems
//              required properties items(스키마|false) prefixItems allOf if/then/else  (format = 주석, 2020-12 기본값과 같음)
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const ROOT = path.resolve(__dirname, '../../../..');   // 검수 2회차 Q8: cwd → __dirname 기준 (어느 폴더에서 실행해도 같은 결과)
const SCHEMA = JSON.parse(fs.readFileSync(path.join(__dirname, 'overpaint-pack-v2.schema.json'), 'utf8'));

function typeOk(t, v) {
  if (Array.isArray(t)) return t.some((x) => typeOk(x, v));
  if (t === 'integer') return Number.isInteger(v);
  if (t === 'number') return typeof v === 'number';
  if (t === 'null') return v === null;
  if (t === 'array') return Array.isArray(v);
  if (t === 'object') return v !== null && typeof v === 'object' && !Array.isArray(v);
  return typeof v === t;
}
function resolve(ref) { return ref.split('/').slice(1).reduce((o, k) => o[k], SCHEMA); }
function validate(s, v, p, errs) {
  if (s === true) return; if (s === false) { errs.push(p + ': false 스키마'); return; }
  if (s.$ref) validate(resolve(s.$ref), v, p, errs);
  if (s.type && !typeOk(s.type, v)) { errs.push(p + ': type ' + JSON.stringify(s.type)); return; }
  if (s.enum && !s.enum.some((e) => JSON.stringify(e) === JSON.stringify(v))) errs.push(p + ': enum');
  if ('const' in s && JSON.stringify(s.const) !== JSON.stringify(v)) errs.push(p + ': const ' + JSON.stringify(s.const));
  if (typeof v === 'string' && s.pattern && !new RegExp(s.pattern, 'u').test(v)) errs.push(p + ': pattern');
  if (typeof v === 'number') {
    if (s.minimum !== undefined && v < s.minimum) errs.push(p + ': minimum');
    if (s.maximum !== undefined && v > s.maximum) errs.push(p + ': maximum');
  }
  if (Array.isArray(v)) {
    if (s.minItems !== undefined && v.length < s.minItems) errs.push(p + ': minItems');
    if (s.maxItems !== undefined && v.length > s.maxItems) errs.push(p + ': maxItems');
    const pre = s.prefixItems || [];
    pre.forEach((ps, i) => { if (i < v.length) validate(ps, v[i], p + '/' + i, errs); });
    if (s.items !== undefined) for (let i = pre.length; i < v.length; i++) validate(s.items, v[i], p + '/' + i, errs);
  }
  if (typeOk('object', v)) {
    (s.required || []).forEach((k) => { if (!(k in v)) errs.push(p + ': required ' + k); });
    Object.keys(s.properties || {}).forEach((k) => { if (k in v) validate(s.properties[k], v[k], p + '/' + k, errs); });
  }
  (s.allOf || []).forEach((sub) => validate(sub, v, p, errs));
  if (s.if) {
    const e = []; validate(s.if, v, p, e);
    if (e.length === 0) { if (s.then) validate(s.then, v, p, errs); } else if (s.else) validate(s.else, v, p, errs);
  }
}
function check(pack) { const errs = []; validate(SCHEMA, pack, '#', errs); return errs; }

// ---------- chain 팩: 동결본 chain-bloom-e00.html 92~99행 STAGES 사본 (판 데이터만) ----------
const N = 6;
const SHAPE = { K: [[0,0],[-1,0],[1,0],[0,-1],[0,1]], R: [[0,0],[-1,0],[1,0],[0,-1],[0,1]],
  B: [[0,0],[0,-1],[0,-2],[0,1],[0,2]], Y: [[0,0],[-1,0],[-2,0],[1,0],[2,0]], G: [[0,0],[-1,-1],[-1,1],[1,-1],[1,1]] }; // 74~79행
const STAGES = [
  [[2,2,'R'],[3,3,'R']], [[2,1,'R'],[2,3,'B'],[2,5,'B']], [[1,4,'R'],[3,0,'B'],[3,2,'Y'],[1,2,'B']],
  [[2,3,'R'],[2,5,'Y'],[0,5,'B'],[0,3,'R']], [[4,5,'R'],[4,3,'B'],[2,1,'R'],[4,1,'B']],
  [[4,2,'B'],[2,0,'Y'],[0,0,'G'],[2,4,'R'],[4,4,'B'],[4,0,'Y']]
];
// 샘플 run()·tick() 과 같은 파동 시뮬레이션 (150~182행): 반환 = { popped, waves }
function simulate(blobs, r, c) {
  const blob = {}; blobs.forEach((b) => { blob[b[0] * N + b[1]] = b[2]; });
  const burst = {}; let wave = [[r, c, 'K']], waves = 0;
  while (wave.length) {
    const next = [];
    wave.forEach((s) => SHAPE[s[2]].forEach((d) => {
      const rr = s[0] + d[0], cc = s[1] + d[1]; if (rr < 0 || rr >= N || cc < 0 || cc >= N) return;
      const id = rr * N + cc; if (blob[id] && !burst[id]) { burst[id] = true; next.push([rr, cc, blob[id]]); }
    }));
    if (next.length) waves++;
    wave = next;
  }
  return { popped: Object.keys(burst).length, waves };
}
function chainMeta(blobs) {
  const occ = new Set(blobs.map((b) => b[0] * N + b[1])); const sols = [];
  for (let i = 0; i < N * N; i++) {
    if (occ.has(i)) continue;
    const s = simulate(blobs, Math.floor(i / N), i % N);
    if (s.popped === blobs.length) sols.push({ i, waves: s.waves });
  }
  return sols;
}
const chainBoards = STAGES.map((blobs, k) => {
  const sols = chainMeta(blobs); const id = 'B' + String(k + 1).padStart(2, '0');
  const first = sols[0];
  return { id, n: 6, blobs, tries: 3, tap: first ? [Math.floor(first.i / N), first.i % N] : [0, 0],
    m: { chain_len: first ? first.waves : 0, solutions: sols.length }, goal_key: 'chain.goal.' + id, tip_key: 'chain.tip.' + id };
});
function withHash(p) { const body = JSON.stringify(p.boards); p.content_sha256 = crypto.createHash('sha256').update(body).digest('hex'); return p; }
const chainPack = withHash({ format: 'overpaint-boards-v1', schema_version: 2, mode: 'chain', kind: 'chain', colors: 'RBYG',
  shape: 'per_color', generator: { tool: 'hand', version: 'e00' }, boards: chainBoards });

// ---------- overpaint 팩: daily_2027.json 앞 3판 + 엔진 ahaOf (대조 TS 쪽 계산과 같은 함수) ----------
const E = require(path.join(ROOT, 'docs/80_gameplay/prototypes/engine/overpaint-engine.js'));
const daily = JSON.parse(fs.readFileSync(path.join(ROOT, 'docs/80_gameplay/boards/daily_2027.json'), 'utf8'));
const opBoards = daily.boards.slice(0, 3).map((b) => {
  const target = b.target.split('').map((ch) => (ch === '.' ? null : ch));
  const a = E.ahaOf({ n: b.n, target });
  return Object.assign({}, b, { aha_color: a.color, aha_cells: a.cells.map((rc) => rc[0] * b.n + rc[1]), aha_rule: a.rule });
});
const opPack = withHash({ format: daily.format, schema_version: 2, mode: 'overpaint', kind: daily.kind, year: daily.year,
  colors: daily.colors, blank: daily.blank, shape: daily.shape, answer_format: daily.answer_format,
  generator: { tool: 'gen_core.py', version: 'spike', criteria: 'baseline-values v3 4장' }, boards: opBoards });

// ---------- 시험 ----------
const clone = (o) => JSON.parse(JSON.stringify(o));
const cases = [
  ['SC1 chain 팩 6판 통과', chainPack, true],
  ['SC2 overpaint 팩 3판(aha 포함) 통과', opPack, true],
  ['SC3 chain 팩 mode=overpaint 로 바꿈 → 불합격', Object.assign(clone(chainPack), { mode: 'overpaint' }), false],
  ['SC4 overpaint 팩 mode=chain 으로 바꿈 → 불합격', Object.assign(clone(opPack), { mode: 'chain' }), false],
  ['SC5 chain tap 범위 밖 [6,0] → 불합격', (() => { const p = clone(chainPack); p.boards[0].tap = [6, 0]; return p; })(), false],
  ['SC6 chain tap 누락 → 불합격', (() => { const p = clone(chainPack); delete p.boards[0].tap; return p; })(), false],
  ['SC7 chain goal 문자열(구 형식) → 불합격', (() => { const p = clone(chainPack); p.boards[0].goal_key = '한 번 눌러'; return p; })(), false],
  ['SC8 overpaint aha_cells 누락 → 불합격', (() => { const p = clone(opPack); delete p.boards[0].aha_cells; return p; })(), false],
  ['SC9 chain 알 4번째 원소 → 불합격', (() => { const p = clone(chainPack); p.boards[0].blobs[0].push('R'); return p; })(), false]
];
let fail = 0;
console.log('# 검수 3회차 정정 (2026-12-08): 라벨 C1~C9 → SC1~SC9');
console.log('node ' + process.version);
cases.forEach(([name, pack, expect]) => {
  const errs = check(pack); const ok = errs.length === 0; const pass = ok === expect; if (!pass) fail++;
  console.log((pass ? 'PASS ' : 'FAIL ') + name + ' | 오류 ' + errs.length + (errs.length ? ' 첫 오류 = ' + errs[0] : ''));
});

// 구 스키마 결함 재현: boards.items = board 를 최상위에 두고 if/then 으로 chainBoard 만 추가 (applicator 누적)
const oldStyle = { properties: { boards: { items: { $ref: '#/$defs/board' } } },
  if: { properties: { mode: { const: 'chain' } } }, then: { properties: { boards: { items: { $ref: '#/$defs/chainBoard' } } } } };
const oe = []; validate(oldStyle, chainPack, '#', oe);
console.log('구조 비교: 구 방식(최상위 board + if/then 추가) chain 팩 오류 ' + oe.length + ' 건 → 항상 불합격 재현' + (oe.length ? ' (첫 오류 = ' + oe[0] + ')' : ''));

// 의미 검사 (스키마 밖, 파이프라인): tap = 빈 칸 ∧ tap 1회로 전 알 터짐 ∧ solutions 재계산 일치
chainBoards.forEach((b) => {
  const occ = b.blobs.some((x) => x[0] === b.tap[0] && x[1] === b.tap[1]);
  const s = simulate(b.blobs, b.tap[0], b.tap[1]);
  console.log('의미 ' + b.id + ': 알 ' + b.blobs.length + ', 정답 칸 ' + b.m.solutions + ', tap [' + b.tap + '], 연쇄 파동 ' + b.m.chain_len +
    ', tap=빈칸 ' + !occ + ', 전부 터짐 ' + (s.popped === b.blobs.length));
});
opBoards.forEach((b) => console.log('aha ' + b.id + ': ' + b.aha_color + ' ' + JSON.stringify(b.aha_cells) + ' ' + b.aha_rule));
console.log('결과: 시험 ' + cases.length + ' / 실패 ' + fail);
process.exitCode = fail ? 1 : 0;
