// 6부서 H1 작업일 산정 (문서 검산용, 제품 코드 아님). 실행: node docs/60_engineering/adopted/tools/h1-estimate.mjs
// 카드의 시간과 선행 = 7팀 schedule.mjs 의 BASE 를 실행할 때 읽음 (복사본 없음). 더한 시간 = 아래 CASES, 전부 [추정]
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const SRC = fileURLToPath(new URL('../../../70_prd_adr/tools/schedule.mjs', import.meta.url));
const BASE = new Function(`return ${readFileSync(SRC, 'utf8').match(/const BASE = (\{[\s\S]*?\n\});/)[1]}`)();

// ---------- 달력 ----------
// 02-08, 02-09, 03-01 = 7팀 계산 도구와 같음. 05-05, 05-13 = 이 문서의 가정. 공식 달력 [미확인]
const OFF = new Set(['2027-02-08', '2027-02-09', '2027-03-01', '2027-05-05', '2027-05-13']);
const iso = (t) => new Date(t).toISOString().slice(0, 10);
const DAYS = [];
for (let t = Date.UTC(2027, 0, 4); t <= Date.UTC(2027, 11, 31); t += 864e5) if (new Date(t).getUTCDay() % 6 && !OFF.has(iso(t))) DAYS.push(iso(t));
const at = (mmdd) => { const i = DAYS.indexOf('2027-' + mmdd); assert(i >= 0, mmdd); return i; };
const START = at('02-01'), LIMIT = at('02-22');
const plus = (d, n) => iso(Date.parse(d) + n * 864e5);
const gap = (a, b) => (Date.parse(b) - Date.parse(a)) / 864e5;

// ---------- 시험 수 (개발 가이드 5장 카드, 4.5): [이식과 재사용, 새 시험, 공백 시험], WBS 원문에 시험 이름이 있으면 credit ----------
const TESTS = {
  'C-01': [3, 14, 1, 1], 'C-02': [51, 4, 1, 1], 'C-03': [1, 17, 0, 1], 'C-04': [6, 26, 2, 1],
  'C-05': [4, 12, 4, 0], 'C-06': [0, 7, 1, 0], 'C-07': [0, 5, 1, 0], 'C-08': [1, 7, 2, 0],
  'C-09': [0, 5, 1, 0], 'C-10': [0, 9, 1, 0], 'C-18': [0, 7, 1, 1], '13a': [0, 22, 4, 1],
  '13b': [0, 3, 16, 0], '13c': [0, 5, 5, 0], 'C-20': [0, 3, 0, 0], 'C-16': [0, 1, 0, 0], 'C-17': [0, 1, 1, 0],
};
// 화면 층 (개발 가이드 4.7 의 [미확인] 18종): 작음 = 띠, 확인창, 중간 = 카드, 시트, 큼 = 입문, 설정, 성공, 공유
const LAYERS = {
  '13b': { S: ['L01', 'L02', 'L03b', 'L08', 'L10', 'L11', 'L18'], M: ['L04', 'L05', 'L07', 'L09', 'L12'], L: ['L03', 'L06', 'L13', 'L15'] },
  '13c': { S: ['L17', 'L20 연결'], M: ['L19', '연쇄 세션', '날짜와 스트릭', '뒤로 가기', '오프라인'], L: [] },
};

// ---------- 가정 (전부 [추정]) ----------
const CASES = {
  //              낮음  기준  높음
  port:        [0.05, 0.10, 0.15], // 이식 시험 1건 h
  fresh:       [0.15, 0.25, 0.50], // 새 시험 1건 h
  blank:       [0.50, 1.00, 1.50], // 공백 시험 1건 h
  prep:        [0.25, 0.50, 1.00], // 카드마다 원문 읽기, FAIL 실행과 기록 h
  credit:      [0.30, 0.15, 0.00], // WBS 원문에 시험 이름이 있는 카드 6개: 원문 h 중 시험 작성 몫 (25팀이 쓰므로 구현 h 에서 뺌)
  small:       [0.50, 1.00, 1.50], // 작은 층 1종 h
  medium:      [0.75, 1.50, 2.25], // 중간 층 또는 흐름 1건 h
  large:       [1.50, 3.00, 4.50], // 큰 층 1종 h
  review:      [0.10, 0.20, 0.30], // 코드 리뷰 h ÷ 구현 h
  reviewMin:   [0.50, 1.00, 1.50], // 카드당 리뷰 하한 h
  loops:       [0, 1, 2],          // 카드당 리뷰 뒤 수정 횟수
  fix:         [0.15, 0.15, 0.15], // 수정 1회 h ÷ 구현 h (재리뷰 = 첫 리뷰의 50%)
  integ:       [0.25, 0.50, 1.00], // 카드마다 통합 시험 h
  board:       [0.00, 0.25, 0.50], // 카드마다 21팀 배정표, 공개 형 판정 h
  lead:        [1, 2, 4],          // 검수 전 팀장 채점과 요약 h
  qaFirst:     [4, 8, 8],          // 5인 검수 첫 회 h
  qaAgain:     [4, 4, 4],          // 재검수 1회 h
  qaRounds:    [1, 2, 4],          // 검수 회차 수
  qaFix:       [8, 8, 8],          // 회차 사이 재작업 h (21팀 배정, 시험, 수정, 리뷰, 회귀, 재빌드)
  cond01:      [0, 0, 3],          // C-01 형 제거 후퇴 (WBS 조건부)
  cond10:      [0, 0, 2],          // C-10 판별 수정 (WBS 조건부)
};
const NAMES = ['낮음', '기준', '높음'];
const pick = (i, over = {}) => ({ ...Object.fromEntries(Object.entries(CASES).map(([k, v]) => [k, v[i]])), ...over });
const ZERO = Object.fromEntries(Object.keys(CASES).map((k) => [k, 0]));

// ---------- 카드 만들기 ----------
function cards(p, o) {
  const c = {};
  const testH = (k) => { const [a, b, g] = TESTS[k] || [0, 0, 0]; return TESTS[k] ? a * p.port + b * p.fresh + g * p.blank + p.prep : 0; };
  const add = (k, wbs, extra, pre) => {
    const t = testH(k), tt = TESTS[k];
    const cr = tt && tt[3] ? p.credit * wbs : 0;
    const own = o.zero || k === 'O-07';
    const d = (wbs - cr + extra) * (k === 'O-07' ? 1 : o.fD ?? 1);
    const r = own ? 0 : Math.max(p.reviewMin, p.review * d);
    c[k] = { pre, wbs, T: t * (o.fT ?? 1) * (1 - (o.specFirst ?? 0)), D: d, R: r * (o.fR ?? 1), loops: own ? 0 : p.loops, F: p.fix * d, I: own ? 0 : p.integ + p.board, after: 0 };
  };
  for (const [k, [h, pre]] of Object.entries(BASE)) {
    if (k === 'C-15') continue;                                                  // 25팀 한 줄: C-14 에 3 h 를 합침
    const q = pre.filter((x) => x !== 'C-15');
    if (k === 'C-13' && !o.zero) {                                               // D17/#34 초안: 13a → 13b, 13c
      const x = (id) => LAYERS[id].S.length * p.small + LAYERS[id].M.length * p.medium + LAYERS[id].L.length * p.large;
      add('13a', h, 0, ['C-04', 'C-07', 'C-08', 'C-10']);
      add('13b', 0, x('13b') / (o.ui2 ? 2 : 1), ['13a', 'C-06', 'C-09']);
      add('13c', 0, x('13c'), ['13a', 'C-18']);
      continue;
    }
    add(k, k === 'O-07' ? 8 : k === 'C-14' ? h + BASE['C-15'][0] : h, k === 'C-01' ? p.cond01 : k === 'C-10' ? p.cond10 : 0, q.flatMap((x) => (x === 'C-13' && !o.zero ? ['13a', '13b', '13c'] : [x])));
  }
  if (o.c11) { TESTS['C-11'] = [0, 18, 1, 0]; add('C-11', 6, 0, ['C-10']); delete TESTS['C-11']; c['C-14'].pre.push('C-11'); }
  c['C-17'].after = p.lead;
  const unit = (k, h, pre) => { c[k] = { pre: [pre], wbs: 0, T: 0, D: h, R: 0, loops: 0, F: 0, I: 0, after: 0 }; };
  let last = 'C-17';
  for (let n = 1; n <= p.qaRounds; n++) {
    if (n > 1) { unit(`재작업${n - 1}`, p.qaFix, last); last = `재작업${n - 1}`; }
    unit(`검수${n}`, n === 1 ? p.qaFirst : p.qaAgain, last); last = `검수${n}`;
  }
  return { c, last };
}

// 엄격 해석용 묶음 (앞 묶음의 리뷰와 통합이 모두 끝나야 다음 묶음의 시험 작성 시작) [추정: 개발 가이드 선행으로 나눔]
const LEVEL = [['C-01'], ['C-02', 'C-10', 'C-07', 'C-08'], ['C-03', 'C-04', 'C-05'], ['C-06', 'C-09', 'C-18'], ['13a', '13b', '13c'], ['C-16', 'C-20']];

// 구현 팀 (개발 가이드 4.4). 팀이 둘이면 두 팀의 자리를 함께 씀. 팀당 동시 작업 = 2 (개발 가이드 3.4 의 2명 제안), 13b 를 나누면 2자리
const TEAM = { 'C-01': [24], 'C-02': [22], 'C-03': [24], 'C-04': [24], 'C-05': [22, 23], 'C-06': [23], 'C-07': [23], 'C-08': [23], 'C-09': [22], 'C-10': [24], 'C-11': [24], 'C-13': [22, 23], '13a': [22], '13b': [23], '13c': [22, 23], 'C-17': [24], 'C-18': [22, 23], 'C-20': [23] };

// ---------- 3분 단위 모의 실행 ----------
const TICK = 20, PER = 8 * TICK; // 1 h = 20칸, 1작업일 = 8 h
// 25팀 시험 순서는 21팀이 정함 → 두 순서 (남은 길이, 필요한 날) 중 일찍 끝나는 쪽을 씀
function sim(p, o = {}) {
  const a = simOne(p, o, 0), b = simOne(p, o, 1);
  return b.end < a.end || (b.end === a.end && b.cand < a.cand) ? b : a;
}
function simOne(p, o, rule) {
  const start = o.start ?? START, { c, last } = cards(p, o), J = [], tail = {}, first = {};
  const size = (h) => Math.max(0, Math.ceil(h * TICK - 1e-9));
  const order = Object.keys(c);
  const rest = (k) => (tail[k] ??= c[k].D + Math.max(0, ...order.filter((x) => c[x].pre.includes(k)).map(rest)));
  const head = {}, need = (k) => (head[k] ??= Math.max(0, ...c[k].pre.map((q) => need(q) + c[q].D)));
  const rank = [...order].sort((a, b) => (rule ? need(a) - need(b) : 0) || rest(b) - rest(a));
  for (const k of order) {
    const x = c[k]; let prev = null;
    const push = (stage, h, lane) => { const j = { k, stage, left: size(h), lane, prev, pr: rank.indexOf(k) }; J.push(j); prev = j; return j; };
    if (x.T) push('T', x.T, 'T');
    first[k] = push('D', x.D, k === 'C-14' ? 'T' : null);
    if (x.R) push('R', x.R, 'R');
    for (let n = 0; n < x.loops; n++) { push('F', x.F, null); push('R', x.R / 2, 'R'); }
    if (x.I) push('I', x.I, 'T');
    if (x.after) push('L', x.after, null);
    x.end = prev;
  }
  const lv = (k) => LEVEL.findIndex((l) => l.includes(k));
  const doneBefore = (k, now) => {
    const d = Math.floor(now / PER);
    return c[k].pre.every((q) => c[q].end.done !== undefined && (o.flow ? c[q].end.done <= now : Math.floor((c[q].end.done - 1) / PER) < d));
  };
  const ready = (j, now) => {
    if (j.prev && !(j.prev.done <= now)) return false;
    const day = start + Math.floor(now / PER);
    if (o.strict && (j.stage === 'T' || j.stage === 'D') && lv(j.k) > 0 && !LEVEL[lv(j.k) - 1].every((q) => c[q].end.done <= now)) return false;
    if (j.k === 'C-14' && j.stage !== 'D' && !(c['C-20'].end.done <= now)) return false; // V-a, V-b 기준 갱신은 C-20 뒤
    if (j.stage !== 'D') return true;
    if (!o.free && j.k === 'C-20' && day < at('02-15')) return false;                       // 자산 수령일 (7팀 도구와 같음)
    if (!o.free && j.k === 'C-17' && day <= at('02-18')) return false;                      // 이름 등 동결 선행 기록
    if (o.overlapReview) return c[j.k].pre.every((q) => first[q].done !== undefined && Math.floor((first[q].done - 1) / PER) < Math.floor(now / PER) && (q !== 'C-14' || c[q].end.done <= now)) && (j.k !== 'C-17' && j.k !== 'O-07' || doneBefore(j.k, now));
    return doneBefore(j.k, now);
  };
  let now = 0; const used = { T: 0, R: 0 };
  while (c[last].end.done === undefined) {
    const cap = o.cap ?? 2, free = { T: o.test2 ? 2 : 1, R: 1, 22: cap, 23: cap, 24: cap };
    const run = J.filter((j) => j.done === undefined && ready(j, now)).sort((a, b) => (a.stage === 'T') - (b.stage === 'T') || a.pr - b.pr);
    for (const j of run) {
      if (j.left > 0 && j.lane) { if (!free[j.lane]) continue; free[j.lane]--; used[j.lane]++; }
      if (j.left > 0 && (j.stage === 'D' || j.stage === 'F') && TEAM[j.k]) {
        const seat = TEAM[j.k].map((t) => [t, o.ui2 && j.k === '13b' ? 2 : 1]);
        if (seat.some(([t, n]) => free[t] < n)) continue;
        seat.forEach(([t, n]) => { free[t] -= n; });
      }
      j.from ??= now; if (j.left > 0) j.left--;
      if (j.left === 0) j.done = now + 1;
    }
    if (++now > PER * 200) throw new Error('끝나지 않음');
  }
  assert(c['C-20'].end.done <= c['C-14'].end.done, 'C-20 이 C-14 보다 늦음');
  const dayOf = (j) => start + Math.floor((j.done - 1) / PER);
  const sum = (f) => order.reduce((a, k) => a + f(c[k], k), 0);
  return { c, order, first, J, dayOf, used, end: dayOf(c[last].end), n: dayOf(c[last].end) - start + 1, cand: dayOf(c['C-17'].end),
    hours: { T: sum((x) => x.T), D: sum((x, k) => (/^(O-07|검수|재작업)/.test(k) ? 0 : x.D)), R: sum((x) => x.R + x.loops * x.R / 2), F: sum((x) => x.loops * x.F), I: sum((x) => x.I), Q: p.lead + sum((x, k) => (/^(검수|재작업)/.test(k) ? x.D : 0)) } };
}

// ---------- 날짜 이동 (D17/#27): 같은 작업일만큼 ----------
const shift = (mmdd, n) => DAYS[at(mmdd) + n];
function dates(end) {
  const n = Math.max(0, end - LIMIT), s = (d) => shift(d, n), sub = s('03-30');
  return { n, freeze: s('02-23'), apply: s('02-23'), cert: s('03-16'), cert21: plus(s('02-23'), 21), e0a: s('02-23'), e0b: s('03-09'), sub, k6p: plus(sub, 7), k6: plus(sub, 30), k78: plus(sub, 91), k9b: plus(sub, 121), k9: plus(sub, 213) };
}
const row = (...a) => console.log(a.join(' | '));
const f1 = (x) => x.toFixed(1);

// ---------- 검산: 더한 시간 0 이면 7팀 계획과 같아야 함 ----------
const live = Object.fromEntries([...execFileSync(process.execPath, [SRC], { encoding: 'utf8' }).split('[2]')[0].matchAll(/^([CO]-\d\d) \| (\S+) \| (\S+) \|/gm)].map((m) => [m[1], m[3]]));
const z = sim(ZERO, { zero: true });
for (const k of z.order.filter((x) => !x.startsWith('검수'))) assert.equal(DAYS[z.dayOf(z.c[k].end)].slice(5), live[k], k);
assert.equal(z.cand - START + 1, 13);
assert.equal(plus('2027-03-30', 91), '2027-06-29'); assert.equal(plus('2027-03-30', 213), '2027-10-29'); assert.equal(plus('2027-02-23', 21), '2027-03-16');
console.log(`[0] 검산: 더한 시간 0 → C-17 ${DAYS[z.cand]}, ${z.cand - START + 1}작업일, 카드 ${Object.keys(live).length - 1}개의 종료일이 7팀 계산 도구와 일치`);

const R = [0, 1, 2].map((i) => sim(pick(i)));
console.log('\n[1] 결과 (착수 2027-02-01): 경우 | 작업일 | C-17 후보 | 구현 종료 (검수 통과) | 14작업일 초과');
R.forEach((r, i) => row(NAMES[i], r.n, DAYS[r.cand], DAYS[r.end], r.n - 14));
console.log('\n[2] 이동한 날짜 (D17/#27): 경우 | 이동 작업일 | 동결과 신청 | 필증 | 필증 (신청 + 21일) | E0 1차 | Poki 제출');
const D = R.map((r) => dates(r.end));
D.forEach((d, i) => row(NAMES[i], d.n, d.freeze, d.cert, d.cert21, `${d.e0a} ~ ${d.e0b}`, d.sub));

console.log('\n[3] 에이전트 시간 h: 경우 | 시험 작성 | 구현 (C-14, C-15 포함) | 리뷰 | 리뷰 뒤 수정 | 통합과 21팀 | 채점, 검수, 재작업 | 합계');
R.forEach((r, i) => { const h = r.hours; row(NAMES[i], ...['T', 'D', 'R', 'F', 'I', 'Q'].map((k) => f1(h[k])), f1(Object.values(h).reduce((a, b) => a + b, 0))); });

console.log('\n[4] 기준 경우의 카드: 카드 | 원문 h | 시험 h | 구현 h | 리뷰 h (재리뷰 포함) | 수정 h | 구현 시작 | 카드 종료');
const b = R[1];
for (const k of b.order) { const x = b.c[k]; row(k, x.wbs, f1(x.T), f1(x.D), f1(x.R * (1 + x.loops / 2)), f1(x.F * x.loops), DAYS[START + Math.floor(b.first[k].from / PER)].slice(5), DAYS[b.dayOf(x.end)].slice(5)); }
console.log('C-13 하위 작업의 종료일: ' + R.map((r, i) => `${NAMES[i]} ${['13a', '13b', '13c'].map((k) => `${k} ${DAYS[r.dayOf(r.c[k].end)].slice(5)}`).join(', ')}`).join(' / '));

const K4 = [['C-03', 'C-04'], ['C-02'], ['C-05', 'C-07', 'C-01'], ['13a', '13b', '13c'], ['13a', '13b', '13c'], ['13a', '13b', '13c', 'C-04'], ['C-14', 'C-16']];
console.log('\n[5] K4(a) 검사일 2027-02-16 의 완료 수 (중단선 4 미만): 경우 | 완료 수 | 완료 4개가 되는 날 | 그날까지 작업일');
R.forEach((r, i) => {
  const cnt = (d) => K4.filter((c) => c.every((k) => r.c[k].end.done !== undefined && r.dayOf(r.c[k].end) <= d)).length;
  let d = START; while (cnt(d) < 4) d++;
  row(NAMES[i], cnt(START + 9), DAYS[d], d - START + 1);
});

console.log('\n[6] 입력 1개만 바꿀 때 (기준 = ' + b.n + '작업일): 입력 | 낮음 값 | 높음 값 | 폭');
const groups = { '시험 작성 단가': ['port', 'fresh', 'blank', 'prep'], '원문에 든 시험 비율': ['credit'], '화면 층 단가': ['small', 'medium', 'large'], '리뷰 비율과 하한': ['review', 'reviewMin'], '리뷰 뒤 수정 횟수': ['loops'], '통합과 21팀': ['integ', 'board'], '팀장 채점': ['lead'], '검수 회차 수': ['qaRounds'], '첫 검수 시간': ['qaFirst'], 'WBS 조건부 시간': ['cond01', 'cond10'] };
Object.entries(groups).map(([g, ks]) => [g, ...[0, 2].map((i) => sim(pick(1, Object.fromEntries(ks.map((k) => [k, CASES[k][i]])))).n)])
  .sort((x, y) => (y[2] - y[1]) - (x[2] - x[1])).forEach(([g, lo, hi]) => row(g, lo, hi, hi - lo));

console.log('\n[7] C-01 실측 배율 (실측 h ÷ 추정 h): 배율 | 구현만 | 시험, 구현, 리뷰 모두 | 모두일 때 구현 종료 | 동결일');
for (const f of [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2]) { const a = sim(pick(1), { fD: f }), q = sim(pick(1), { fD: f, fT: f, fR: f }); row(f, a.n, q.n, DAYS[q.end], dates(q.end).freeze); }

console.log('\n[8] 운영 방식을 바꿀 때: 방식 | 낮음 | 기준 | 높음');
for (const [n, o] of [['기본 (묶음 겹침 허용, 카드마다 올림)', {}], ['엄격: 앞 묶음 통합 뒤에만 다음 시험 작성', { strict: 1 }], ['올림 없이 시간을 이어 씀', { flow: 1 }], ['22, 23, 24팀이 팀마다 1명', { cap: 1 }], ['25팀 시험 담당 2명', { test2: 1 }], ['13b 를 23팀 2명이 나눔', { ui2: 1 }], ['시험 2명 + 13b 2명', { test2: 1, ui2: 1 }], ['시험 명세를 착수 전에 끝냄 (시험 h 30% 감소)', { specFirst: 0.3 }], ['보안 승인이 있어 C-11 포함', { c11: 1 }], ['규칙 위반 참고값: 리뷰 전에 다음 카드 구현', { overlapReview: 1 }]]) row(n, ...[0, 1, 2].map((i) => sim(pick(i), o).n));

const st = sim(pick(1), { strict: 1 });
console.log(`엄격 해석의 기준 경우: 구현 종료 ${DAYS[st.end]}, 동결 ${dates(st.end).freeze}, 제출 ${dates(st.end).sub}`);

console.log('\n[9] 2027-02-22 에 끝내는 가장 늦은 착수일: 경우 | 이름 02-18, 자산 02-15 그대로 | 이름과 자산도 앞당김 | 앞당길 때의 H1 기한 (착수 10작업일 전)');
[0, 1, 2].forEach((i) => {
  const late = (o) => { let s = START; while (s >= 0 && sim(pick(i), { ...o, start: s }).end > LIMIT) s--; return s; };
  const a = late({}), e = late({ free: 1 }), show = (s) => (s < 0 ? '01-04 착수도 불가' : DAYS[s]);
  row(NAMES[i], show(a), show(e), e < 0 ? '-' : e < 10 ? '2027-01-04 이전' : DAYS[e - 10]);
});

console.log('\n[10] 제출 뒤 기한 (전략 4.4 의 간격): 경우 | K6P(a) +7 | K6 +30 | K7, K8 +91 | K9b +121 | K9 +213');
D.forEach((d, i) => row(NAMES[i], d.k6p, d.k6, d.k78, d.k9b, d.k9));
console.log(`제출 한계일: K7, K8 ≤ 08-31 → ${plus('2027-08-31', -91)} / K9b ≤ 08-31 → ${plus('2027-08-31', -121)} / K9 ≤ 11-30 → ${plus('2027-11-30', -213)}`);

console.log('\n[11] 소유자 시간 h (확정 26.55~31.55, S2 포함 최대 38.60, 상한 40): 경우 | 늘어난 달력일 | 주간 보고 | 재확인 | 추가 합 | 확정 | S2 포함 최대 | 검토 누계 (K4(c) 15)');
D.forEach((d, i) => {
  const days = gap('2027-03-30', d.sub), wk = Math.ceil(days / 7) * 0.25, re = (CASES.qaRounds[i] - 1) * 1, a = wk + re;
  row(NAMES[i], days, wk, re, a, `${(26.55 + a).toFixed(2)}~${(31.55 + a).toFixed(2)}`, (38.6 + a).toFixed(2), `${10 + re}~${15 + re}`);
});

console.log('\n[12] 전체 누계 h (조건부 최대 85.15, 상한 88): 경우 | G2 추가만 | G3 주간 확인이 같은 주만큼 줄 때');
D.forEach((d, i) => { const wk = Math.ceil(gap('2027-03-30', d.sub) / 7) * 0.25, re = CASES.qaRounds[i] - 1; row(NAMES[i], (85.15 + wk + re).toFixed(2), (85.15 + re).toFixed(2)); });

console.log('\n[13] E0 1차를 달력 14일로 잡고 S2 재검사 (14일 + 판정 3일)까지 쓸 때: 경우 | E0 1차 종료 | K5 판정 | S2 판정 | 제출일까지 남는 날');
D.forEach((d, i) => { const e = plus(d.e0a, 14), k = plus(e, 3), x = plus(k, 17); row(NAMES[i], e, k, x, gap(x, d.sub)); });
