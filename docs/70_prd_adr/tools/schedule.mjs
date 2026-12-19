// 7팀 일정 계산 (문서 검산용, 제품 코드 아님). 실행: node docs/70_prd_adr/tools/schedule.mjs
// 현행 일정 = H1 승인 일정 (기준값 v6, D20). 계산식 = 6부서 h1-estimate.mjs 의 정의 부분을 실행 때 읽음 (복사본 없음)
// [1] 만 원문 시간 검산. 6부서 도구가 BASE 와 [1] 을 읽으므로 형식을 바꾸지 않음. 계획이 아님
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = (p) => readFileSync(new URL(p, import.meta.url), 'utf8').replace(/\r\n/g, '\n');
const row = (...a) => console.log(a.join(' | '));

// [시간, 선행]. O-07 = 소유자 1일. 원문 = 개발 가이드 5장
const BASE = {
  'C-01': [7, []], 'C-02': [18, ['C-01']], 'C-03': [12, ['C-02']], 'C-04': [7, ['C-03']],
  'C-05': [18, ['C-02']], 'C-06': [6, ['C-05']], 'C-07': [4, ['C-01', 'C-10']], 'C-08': [5, ['C-01', 'C-07']],
  'C-09': [4, ['C-05']], 'C-10': [5, ['C-01']], 'C-18': [8, ['C-02', 'C-04', 'C-05']],
  'C-13': [8, ['C-04', 'C-06', 'C-07', 'C-08', 'C-09', 'C-10', 'C-18']],
  'C-20': [4, ['C-05', 'C-09']], 'C-14': [10, ['C-13']], 'C-15': [3, ['C-13']], 'C-16': [4, ['C-04', 'C-09']],
  'O-07': [0, ['C-14', 'C-15']], 'C-17': [2, ['C-14', 'C-15', 'C-16', 'C-18', 'C-20', 'O-07']],
};

// ---------- 6부서 계산식 불러오기: 검산 앞의 정의만 실행. 바꿔 넣는 곳이 없으면 멈춤 ----------
let src = read('../../60_engineering/adopted/tools/h1-estimate.mjs');
assert(src.includes('// ---------- 검산'));
src = src.split('// ---------- 검산')[0].replace(/^import .*$/gm, '').replace(/^const (SRC|BASE) = .*$/gm, '');
const put = (a, b) => { assert.equal(src.split(a).length, 2, '6부서 계산식이 바뀜: ' + a); src = src.replace(a, () => b); };
put('function cards(p, o) {', 'function cards(p, o) { return change(cardsOf(p, o), p, o); }\nfunction cardsOf(p, o) {');
put('while (c[last].end.done === undefined)', 'while (J.some((j) => j.done === undefined))');
put("if (j.stage !== 'D') return true;", "if (o.open && j.k in o.open && day < o.open[j.k]) return false;\n    if (j.stage !== 'D') return true;");
put("day < at('02-15')", "day < (o.asset ?? at('02-15'))");
put("day <= at('02-18')", "day <= (o.name ?? at('02-18'))");
// 늦은 카드 = 통합 뒤에 8 h × 일수를 더함 (사람 자리를 쓰지 않음). ⑦ = 13c 와 C-17 의 선행에서 C-18 제외, C-21 8 h 추가
function change(r, p, o) {
  for (const [k, n] of Object.entries(o.late ?? {})) r.c[k].after += 8 * n;
  if (o.split) {
    for (const k of ['13c', 'C-17']) r.c[k].pre = r.c[k].pre.filter((x) => x !== 'C-18');
    r.c['C-21'] = { pre: ['C-18', '13a', '13b', '13c', 'C-10'], wbs: 8, T: 0, D: 8, R: Math.max(p.reviewMin, p.review * 8), loops: p.loops, F: p.fix * 8, I: p.integ + p.board, after: 0 };
  }
  return r;
}
const { sim, simOne, pick, DAYS, START, PER, at, dates, plus, gap } = new Function('assert', 'BASE', 'change', src + '\nreturn { sim, simOne, pick, DAYS, START, PER, at, dates, plus, gap };')(assert, BASE, change);
const md = (i) => DAYS[i].slice(5);

// ---------- [1] 원문 시간만 (더한 시간 0) ----------
const z = (() => {
  const s = {}, e = {}, len = (k) => (k === 'O-07' ? 1 : Math.ceil(BASE[k][0] / 8));
  const run = (late = {}) => {
    const S = {}, E = {};
    const go = (k) => {
      if (E[k] !== undefined) return;
      let from = START;
      for (const p of BASE[k][1]) { go(p); from = Math.max(from, E[p] + 1); }
      if (k === 'C-20') from = Math.max(from, at('02-15'));
      if (k === 'C-17') from = Math.max(from, at('02-18') + 1);
      S[k] = from; E[k] = from + len(k) - 1 + (late[k] || 0);
      if (k === 'C-14') { go('C-20'); E[k] = Math.max(E[k], E['C-20']); }
    };
    Object.keys(BASE).forEach(go);
    return { S, E };
  };
  const r = run(); Object.assign(s, r.S); Object.assign(e, r.E);
  return { s, e, slack: (k) => { let f = 0; while (f < 20 && run({ [k]: f + 1 }).E['C-17'] === r.E['C-17']) f++; return f; } };
})();
console.log('[1] 원문 시간만의 검산 (시험, 리뷰, 검수 시간 0. 이력이며 계획 아님, 6부서 도구의 입력): 카드 | 시작 | 종료 | 여유일');
for (const k of Object.keys(BASE)) row(k, md(z.s[k]), md(z.e[k]), z.slack(k));
assert.equal(md(z.e['C-17']), '02-19');

// ---------- H1 계획 ----------
// 축소: 카드의 원문 시간을 바꿈. 시험 작성 시간은 줄지 않는다고 봄 [추정]
const CUT = { '①': ['C-09', 2], '②': ['C-07', 2], '③': ['C-05', 12], '④': ['C-04', 4], '⑥': ['C-14', 8] };
const ALL = ['①', '②', '③', '④', '⑥', '⑦'];
const RULE = (d) => (d < 1 ? [] : d < 2 ? ALL.slice(0, 2) : d < 4 ? ALL.slice(0, 5) : ALL); // PRD CON-04
// 시험 순서 = 기준 계획이 고른 순서 (0)로 고정. 늦은 뒤 순서를 다시 짜면 달라질 수 있음
function run(o = {}, cuts = []) {
  const old = structuredClone(BASE);
  for (const c of cuts) if (CUT[c]) BASE[CUT[c][0]][0] = CUT[c][1];
  try { return simOne(pick(1), { ...o, split: cuts.includes('⑦') }, 0); } finally { Object.assign(BASE, old); }
}
const plan = run(), LIMIT = plan.end, e = (r, k) => r.dayOf(r.c[k].end);
const begin = (r, k, st) => { const j = r.J.find((x) => x.k === k && x.stage === st); return j ? START + Math.floor(j.from / PER) : undefined; };
assert.deepEqual([plan.n, plan.end, plan.cand], (({ n, end, cand }) => [n, end, cand])(sim(pick(1)))); // 6부서가 고른 값과 같음
const CARDS = plan.order.filter((k) => !/^(검수|재작업)/.test(k));
const slack = (k) => { let f = 0; while (f < 12 && run({ late: { [k]: f + 1 } }).end === plan.end) f++; return f; };
console.log(`\n[2] H1 계획 (현행, 기준 ${plan.n}작업일, 착수 ${DAYS[START]}, 구현 종료 ${DAYS[LIMIT]}): 카드 | 시험 작성 시작 | 구현 시작 | 종료 | 여유일`);
for (const k of CARDS) { const t = begin(plan, k, 'T'); row(k, t === undefined ? '-' : md(t), md(begin(plan, k, 'D')), md(e(plan, k)), slack(k)); }
for (const k of plan.order.filter((x) => !CARDS.includes(x))) row(k, '-', md(begin(plan, k, 'D')), md(e(plan, k)), 0);
console.log('C-13 = 13a + 13b + 13c. C-14 의 줄 = C-14 + C-15 (25팀 한 줄)');

// ---------- 날짜 ----------
const D = dates(plan.end), W = D.sub, P = D.e0a;
const bv = read('../../00_foundation/baseline-values.md');
const REG = [
  ['구현 종료', DAYS[LIMIT], '| K4b 구현 종료 | **2027-03-09** (D20)'], ['동결, 신청', D.freeze, '**빌드 동결 2027-03-10**'], ['필증', D.cert, '필증 2027-03-30'],
  ['E0 1차 시작', D.e0a, 'E0 1차 외부 = 2027-03-10 ~ 2027-03-23'], ['E0 1차 종료', D.e0b, 'E0 1차 외부 = 2027-03-10 ~ 2027-03-23'], ['Poki 제출', D.sub, 'Poki 제출일 = **2027-04-13**'],
  ['K4(a)', DAYS[START + 15], '착수일 포함 16작업일 = 2027-02-24'], ['K6P(a)', D.k6p, '**2027-04-20** (제출 + 7일)'], ['K6', D.k6, '**2027-05-13** (제출 + 30일'],
  ['K7, K8', D.k78, '**2027-07-13** (제출 + 91일'], ['K9b', D.k9b, '**2027-08-12** (제출 + 121일)'], ['K9', D.k9, '**2027-11-12** (제출 + 213일'],
  ['제출 한계일', plus('2027-11-30', -213), '| 제출 한계일 | 2027-05-01'],
];
console.log('\n[3] 기준값 v6 의 날짜와 대조: 항목 | 계산 | 기준값');
for (const [k, d, text] of REG) { assert(bv.includes(text), '기준값에 없음: ' + text); assert(text.includes(d), `${k}: 계산 ${d} ≠ 기준값`); row(k, d, '일치'); }

const wd = (d) => new Date(d).getUTCDay(), back = (d) => { while (!DAYS.includes(d)) d = plus(d, -1); return d; };
const gapRow = (label, from, n, old) => { const d = plus(from, n); row(label, d, '일월화수목금토'[wd(d)], back(d), old); };
console.log('\n[4] 거꾸로 센 기한 (간격 = 3팀 위험 대장 0.3, 5.2, 7장. W = 제출, P = E0 1차 시작): 항목 | 계산 | 요일 | 쓸 날짜 (쉬는 날이면 직전 작업일) | 옛 값');
gapRow('W − 60 등급 의무 주체 질의', W, -60, '2027-01-29'); gapRow('W − 45 게임제작업 등록, 해외 배포 전 확인', W, -45, '2027-02-13');
gapRow('W − 40 GCRB 회원 가입', W, -40, '2027-02-18'); gapRow('W − 35 동결 전 법률 확인', W, -35, '2027-02-23');
gapRow('W − 14 처리방침, 원천징수', W, -14, '2027-03-16'); gapRow('W − 1 G2 종료, 계약서, H2', W, -1, '2027-03-29');
gapRow('P − 14 면제 확인 신청', P, -14, '2027-02-09'); gapRow('P − 7 시험용 확인 신청', P, -7, '2027-02-16');
gapRow('K7 − 30 CG, GD 제출', D.k78, -30, '2027-05-30');
row('C-17 의 전 작업일 (동결 선행 기록의 마지막 날)', md(begin(plan, 'C-17', 'D') - 1)); row('E0 1차 시작 2작업일 전 (실험 고정값)', md(at(P.slice(5)) - 2));

console.log('\n[5] E0 1차와 S2 재검사 (달력일): 1차 종료 | K5 판정 +3 | 재검사 끝 +14 | 재검사 판정 +3 | 제출일까지 남는 날');
for (const x of [D.e0b, plus(P, 14)]) { const k = plus(x, 3), s = plus(k, 14), f = plus(s, 3); row(x, k, s, f, gap(f, W)); }
row('K5-0 연장 (종료 + 7)', plus(D.e0b, 7), 'K5 판정', plus(D.e0b, 10));

// ---------- 가장 긴 경로: 카드의 구현 시작 ~ 종료를 작업일로 셈 (시험 작성은 앞 카드와 겹침) ----------
const span = (k) => e(plan, k) - begin(plan, k, 'D') + 1, last = plan.order.at(-1);
const paths = (k) => (plan.c[k].pre.length ? plan.c[k].pre.flatMap((x) => paths(x).map((q) => [...q, k])) : [[k]]);
const all = paths(last).map((p) => ({ p, d: p.reduce((a, k) => a + span(k), 0) })), top = Math.max(...all.map((x) => x.d));
console.log(`\n[6] 가장 긴 경로: 경로 ${all.length}개, ${top}작업일`);
all.filter((x) => x.d === top).forEach((x) => console.log('  ' + x.p.map((k) => `${k} ${span(k)}`).join(' → ')));
assert.equal(top, plan.n);

// ---------- K4(a), 지연 ----------
const C13 = ['13a', '13b', '13c'], K4 = [['C-03', 'C-04'], ['C-02'], ['C-05', 'C-07', 'C-01'], C13, C13, [...C13, 'C-04'], ['C-14', 'C-16']]; // PRD GATE-G2
const k4 = (r, day) => K4.filter((c) => c.every((k) => e(r, k) <= day)).length;
const flag = (i) => `${md(i)} 예비 ${LIMIT - i < 0 ? '−' + (i - LIMIT) : LIMIT - i}${i > LIMIT ? ' 이동' : ''}`;
const subsets = (a) => a.reduce((r, x) => r.concat(r.map((y) => [...y, x])), [[]]);
console.log('\n[7] K4(a): 항목 | 끝나는 날');
K4.forEach((c, i) => row(i + 1, md(Math.max(...c.map((k) => e(plan, k))))));
console.log(`검사일 ${DAYS[START + 15]} 의 완료 수 ${k4(plan, START + 15)}, 전 작업일의 완료 수 ${k4(plan, START + 14)}`);

console.log('\n[8] 착수 지연: 지연 | 착수 | 축소 없음 | 규칙대로 | ⑥만 | ①②③④⑥ | + ⑦ | 64조합 최선 | K4(a) 검사일, 완료 수 (축소 없음, 규칙대로) | 이동한 동결, 신청 | 필증 | E0 1차 | 제출');
for (let d = 0; d <= 5; d++) {
  const f = (c) => run({ start: START + d }, c), n = f([]), r = f(RULE(d)), x = dates(n.end);
  row(d, md(START + d), ...[n, r, f(['⑥']), f(ALL.slice(0, 5)), f(ALL)].map((q) => flag(q.end)), md(Math.min(...subsets(ALL).map((c) => f(c).end))), `${md(START + d + 15)}, ${k4(n, START + d + 15)}, ${k4(r, START + d + 15)}`, x.freeze, x.cert, `${x.e0a} ~ ${x.e0b}`, x.sub);
  assert.equal(DAYS[n.end + 1], x.freeze);
}

// 늦은 카드의 계획 종료일 저녁에 알았다고 봄. 그때 구현을 시작한 카드의 축소 = 0. ⑦ = 13c (연쇄 번짐을 합치는 작업) 시작 전에만
console.log(`\n[9] 진행 중 지연: 카드 | 지연 | 쓸 수 있는 축소 | 축소 없음 | 규칙대로 | ${md(START + 15)} 완료 수 (축소 없음, 규칙대로) | C-21 종료 | ①~④ 확인이 없을 때 (⑥⑦ 만)`);
for (const k of CARDS) for (let d = 1; d <= 5; d++) {
  const open = (x) => begin(plan, x, 'D') > e(plan, k), use = RULE(d).filter((c) => open(c === '⑦' ? '13c' : CUT[c][0]));
  const n = run({ late: { [k]: d } }), r = run({ late: { [k]: d } }, use);
  row(k, d, use.join('') || '없음', flag(n.end), flag(r.end), `${k4(n, START + 15)}, ${k4(r, START + 15)}`, r.c['C-21'] ? md(e(r, 'C-21')) : '-', flag(run({ late: { [k]: d } }, use.filter((c) => '⑥⑦'.includes(c))).end));
}
console.log('\n[10] 두 카드가 함께 1일씩 늦음');
for (const [a, b] of [['C-04', 'C-05'], ['C-06', 'C-09'], ['C-05', '13b'], ['C-04', '13a']]) row(`${a} + ${b}`, flag(run({ late: { [a]: 1, [b]: 1 } }).end));

console.log('\n[11] 이름 등 동결 선행 기록의 날짜 → 구현 종료');
for (const n of ['02-18', '03-03', '03-04', '03-05']) row(n, flag(run({ name: at(n) }).end));
console.log('자산 수령일 → 구현 종료');
for (const n of ['02-15', '02-16', '02-17', '02-18', '02-19', '02-22', '02-23', '02-24']) row(n, flag(run({ asset: at(n) }).end));

// 보안 승인 다음 작업일에 C-11 시험 작성 시작 (선작업 0), 끝난 뒤 O-08 1작업일, 그 뒤 C-14
console.log('\n[12] 보안 승인일 → C-11 시험 | 구현 | 종료 | O-08 | 구현 종료');
let okDay = -1;
for (let a = at('02-04'); a <= at('02-26'); a++) {
  const r = run({ c11: 1, open: { 'C-11': a + 1 }, late: { 'C-11': 1 } }), done = e(r, 'C-11');
  row(md(a), md(begin(r, 'C-11', 'T')), md(begin(r, 'C-11', 'D')), md(done - 1), md(done), flag(r.end));
  if (r.end <= LIMIT) okDay = a;
}
console.log(`동결일을 지키는 마지막 승인일 = ${DAYS[okDay]}`);

const w7 = run({}, ['⑦']), n21 = e(w7, 'C-21') - begin(w7, 'C-21', 'D') + 1, n13 = e(plan, '13b') - begin(plan, '13a', 'D') + 1;
console.log(`\n[13] C-21 의 가장 늦은 시작 (${DAYS[LIMIT]} 종료): 남은 선행 | 작업일 | 첫 시작`);
for (const [t, n] of [['없음', n21], ['C-18', span('C-18') + n21], ['13b, 13c', span('13b') + n21], ['C-13 전체', n13 + n21], ['C-04, C-13 전체', span('C-04') + n13 + n21]]) row(t, n, md(LIMIT - n + 1));

console.log(`
[14] 예시 (축소 없음): 작업 | 계획 | C-05 2일 | C-04 2일 | C-05 3일 | C-14 1일`);
const EX = [{}, { 'C-05': 2 }, { 'C-04': 2 }, { 'C-05': 3 }, { 'C-14': 1 }].map((late) => run({ late }));
for (const k of plan.order) row(k, ...EX.map((r) => md(e(r, k))));
// 남은 작업일 = [6] 의 가장 긴 경로 중 아직 하지 않은 부분
const rest = (k) => top - (e(plan, k) - START + 1);
console.log(`남은 작업일: C-05, C-04 계획 종료 뒤 ${rest('C-05')}, C-14 계획 종료 뒤 ${rest('C-14')}`);

// ---------- 되돌아감 막기: 승인된 값이 아니면 멈춤 ----------
assert.deepEqual([plan.n, DAYS[LIMIT], D.freeze, D.cert, D.e0b, D.sub], [24, '2027-03-09', '2027-03-10', '2027-03-30', '2027-03-23', '2027-04-13']);
assert.deepEqual([k4(plan, START + 14), k4(plan, START + 15)], [3, 6]);
console.log('\nH1 승인 값 (24작업일, 2027-03-09, 03-10, 03-30, 03-23, 04-13)과 대조: 일치');
