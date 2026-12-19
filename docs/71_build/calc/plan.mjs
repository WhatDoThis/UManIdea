// 21팀 배정 계산 (문서용, 제품 코드 아님). 실행: node docs/71_build/calc/plan.mjs > docs/71_build/calc/plan-output.txt
// 시간 단가와 자리 규칙 = docs/60_engineering/adopted/tools/h1-estimate.mjs 의 기준 값 (전부 [추정])
import { readFileSync } from 'node:fs';
import { TASKS, COND, REOPEN, STATUS, START, ASOF, STATES, BUNDLES, PATHS, REQUESTED, ORDER, ORDER_R1, ORDER_R2, ORDER_R3, ORDER_R4A, ORDER_ALT, ADDED, ANSWERED, ROUND4, D23ADD, TESTERS, TESTER } from './plan-data.mjs';
// 선택 인자: --ratio=시험,구현,리뷰,수정 (남은 작업에 곱할 배율을 직접 넣음), --tests (지금 돌릴 시험 명령만 출력. --tests=C-14 = 통합과 완료에 C-14 의 시험을 더함)

const P = { port: 0.10, fresh: 0.25, blank: 1.00, prep: 0.50, review: 0.20, reviewMin: 1.00, fix: 0.15, integ: 0.75, lead: 2 };
const OFF = new Set(['2027-02-08', '2027-02-09', '2027-03-01']); // 공식 달력 [미확인]
export const DAYS = [];
for (let t = Date.UTC(2027, 1, 1); t <= Date.UTC(2027, 5, 30); t += 864e5) {
  const s = new Date(t).toISOString().slice(0, 10);
  if (new Date(t).getUTCDay() % 6 && !OFF.has(s)) DAYS.push(s);
}
export const md = (i) => DAYS[i].slice(5);
export const at = (x) => DAYS.indexOf('2027-' + x);

// 시험 준비와 통합 = 6부서 가정대로 "카드마다" 1회. 나눈 작업이 1회를 함께 쓸 수 있는 것은 실제로 한 번에 통합할 수 있을 때만 (ONCE):
// 같은 묶음, 서로 선행 아님, 종료일 차이 1작업일 이내, 뒤 작업의 구현이 모두 끝난 다음에 시작. 출력 1 이 계산한 날짜로 검사
// 따로 세는 것: C-08a 와 C-08b (날짜가 떨어짐), C-18c (C-18a 의 통합 뒤 시작), 13b3 (13c1 이 먼저 기다림)
export const ONCE = [['C-01a', 'C-01b', 'C-01c'], ['C-05a', 'C-05b'], ['C-18a', 'C-18b'], ['13b1', '13b2']];
const ONCE_R3 = [['C-01a', 'C-01b', 'C-01c'], ['C-05a', 'C-05b'], ['C-08a', 'C-08b'], ['C-18a', 'C-18b', 'C-18c'], ['13b1', '13b2', '13b3']]; // 검수 3회차의 가정, 비교용
export const hours = (t, o = {}) => {
  const k = o.solo ? 1 : (o.once ?? ONCE).find((g) => g.includes(t.id))?.length ?? 1;
  const test = t.team === 25 ? 0 : t.n[0] * P.port + t.n[1] * P.fresh + t.n[2] * P.blank + P.prep / k + (t.x ?? 0) - (o.less?.[t.id] ?? 0) * P.fresh;
  const R = Math.max(P.reviewMin, P.review * t.D);
  return { T: test, D: t.D, R, R2: R / 2, F: P.fix * t.D, I: P.integ / k + (t.xi ?? 0) };
};
const other = (id, D, pre) => ({ id, team: 0, D, pre, plain: true });
const tail = [other('O-07', 8, ['C-14', 'C-15']), other('검수1', 8, ['C-17']), other('재작업1', 8, ['검수1']), other('검수2', 4, ['재작업1'])];

// ---------- K4(a) 7항목 (PRD GATE-G2). C-13 = 하위 작업 전부 ----------
const T13 = ['13a', '13b1', '13b2', '13b3', '13c1', '13c2', '13d'], T13P = [...T13, 'C-04a'];
export const K4 = [['1 생성 조건과 생성기', ['C-03', 'C-04a', 'C-04b']], ['2 규칙 엔진', ['C-02']], ['3 클리어 연출', ['C-01a', 'C-02', 'C-05a', 'C-05b', 'C-07']],
  ['4 입문판', T13], ['5 공유와 판정 UI', T13], ['6 실패 안내와 360px', T13P], ['7 QA', ['C-14', 'C-16']]];
export const k4 = (s, day) => K4.filter(([, t]) => t.every((x) => s.rows[x].E <= day)).length;
// 검사일 = 착수일 포함 16작업일째 (기준값 7.4, 8장, D19-5). 착수일은 늘 일정 s 안의 값에서 읽음 → 검사일을 따로 고정하는 곳 0
export const checkDay = (s) => s.start + 15;
export const k4c = (s) => k4(s, checkDay(s));

// ---------- 3분 단위 모의 실행: 하루 8 h, 선행이 끝난 다음 날 구현 시작, 시험 2명 (작업별로 나눔, D23-1), 리뷰 1명, 구현 팀당 2자리 ----------
// 시험 담당: testers 1 = 1명이 전부, pool = 2명이 아무 작업이나 나눠 맡음 (비교용), 기본 = TESTER 의 작업별 담당만 그 작업의 시험, 통합, 25팀 일을 함
// 정해진 날 전에는 못 하는 일: 자산, 이름, 승인 뒤, 소유자 동결 지시일 (기준값 일정). NOTEST = 시험 작성도 그날부터
const FROM = { 'C-20': '02-15', 'C-05b r2': '02-16', 'C-09 r2a': '02-16', 'C-09 r2b': '02-19', 'C-17': '02-19', 'C-11': '02-19', 'O-07': '03-03' };
const NOTEST = new Set(['C-11', 'C-05b r2', 'C-09 r2a', 'C-09 r2b']);
const PER = 160, size = (h) => Math.ceil(h * 20 - 1e-9);
export function sim(o = {}) {
  const extra = o.extra ?? [];
  const list = [...TASKS, ...REOPEN.filter((t) => t.base || extra.includes(t.id)), ...(o.c11 ? [COND[0], other('O-08', 8, ['C-11'])] : []), ...tail].map((t) => ({ ...t, pre: [...(o.pre?.[t.id] ?? t.pre)], xi: o.xi?.[t.id], D: o.D?.[t.id] ?? t.D }));
  const add = (k, p) => list.find((t) => t.id === k).pre.push(p);
  if (o.c11) add('C-14', 'O-08'); // C-11 → O-08 (소유자 1작업일) → C-14, 개발 가이드 1.6
  if (extra.includes('C-05b r2')) add('C-20', 'C-05b r2');
  if (extra.includes('C-04a r2')) { add('C-14', 'C-04a r2'); add('C-17', 'C-16 r2'); }
  if (o.order) return run(list, 3, o);
  // 다시 짤 때의 후보: 21팀이 정한 순서, 앞서 찾은 순서 5개, 일반 규칙 3가지. 일찍 끝나는 쪽, 같으면 검사일의 K4(a) 완료 수가 많은 쪽, 또 같으면 앞의 후보
  const cand = [ORDER, ORDER_R4A, ORDER_R3, ORDER_R2, ORDER_ALT, ORDER_R1].map((order) => run(list, 3, { ...o, order })).concat([0, 1, 2].map((rule) => run(list, rule, { ...o, order: ORDER })));
  // 착수가 늦으면 전체를 그만큼 미룬 일정도 항상 가능 (정해진 날보다 늦게 하는 것은 위반이 아님)
  if (o.start) cand.unshift(run(list, 3, { ...o, order: ORDER, from: Object.fromEntries(Object.entries({ ...FROM, ...o.from }).map(([k, v]) => [k, md(at(v) + o.start)])) }));
  // 늦은 작업의 우선순위 자리만 옮긴 순서: 나머지 작업의 순서는 그대로 두고 늦은 작업만 빈 자리로 보냄
  for (const id of lateIds(o)) for (const order of moved(id)) { if (o.enough && cand.some((c) => c.end <= o.enough)) break; cand.push(run(list, 3, { ...o, order })); }
  return cand.reduce((a, b) => (b.end < a.end || (b.end === a.end && k4c(b) > k4c(a)) ? b : a));
}
const lateIds = (o) => [...new Set([...Object.keys(o.late ?? {}), ...Object.entries(o.status ?? {}).filter(([, v]) => v.late > 0 && v.state !== '완료').map(([k]) => k)])];
const moved = (id) => { const rest = ORDER.filter((x) => x !== id); return [...rest, null].map((_, i) => [...rest.slice(0, i), id, ...rest.slice(i)]); };
function run(list, rule, o) {
  const by = Object.fromEntries(list.map((t) => [t.id, t])), J = [], E = {}, first = {}, m1 = {}, m2 = {}, log = {}, s0 = o.start ?? 0;
  const rest = (k) => (m1[k] ??= by[k].D * 1.5 + Math.max(0, ...list.filter((x) => x.pre.includes(k)).map((x) => rest(x.id))));
  const need = (k) => (m2[k] ??= Math.max(0, ...by[k].pre.map((q) => need(q) + by[q].D)));
  const key = (k) => [0, need(k), need(k) - rest(k) / 4, (o.order.indexOf(k) + 1 || 99)][rule];
  const rank = list.map((t) => t.id).sort((a, b) => key(a) - key(b) || rest(b) - rest(a));
  const X = o.asof ? (at(o.asof) - s0 + 1) * PER : 0, sh = {}, nT = o.testers ?? TESTERS, split = nT === 2 && !o.pool, who = o.tester ?? TESTER, tl = (id) => (split ? 'T' + (who[id] ?? 1) : 'T');
  // 선행이 늦어 밀린 작업일: 끝난 선행 = 실제 − 기준, 안 끝난 선행 = 그 선행이 밀린 날
  const shift = (k) => (sh[k] ??= Math.max(0, ...by[k].pre.map((q) => { const v = o.status?.[q]; return v?.state === '완료' ? at(v.end) - (o.base.rows[q]?.E ?? Infinity) : shift(q) + (v?.late ?? 0); })));
  for (const t of list) {
    const h = t.plain ? { D: t.D } : hours(t, o), lane = t.team === 25 ? tl(t.id) : t.team, st = o.status?.[t.id], done = st?.state === '완료' ? (at(st.end) - s0 + 1) * PER : undefined;
    if (o.ratio && done === undefined && !t.plain) { for (const k of ['T', 'D', 'R', 'F']) h[k] *= o.ratio[k]; h.R2 *= o.ratio.R; }
    const late = done === undefined ? o.late?.[t.id] ?? st?.late ?? 0 : 0, w = o.asof ? o.base?.work[t.id] : null, gone = w && done === undefined ? X - shift(t.id) * PER : 0;
    // 상태를 적은 날 (X)까지의 일은 다시 배치하지 않음. 끝난 작업 = 실제 종료일로 고정, 안 끝난 작업 = 계획에서 그때까지 한 몫만 했다고 보고 남은 일만 배치
    const open = done === undefined && t.pre.every((q) => o.status?.[q]?.state === '완료');
    // late = 계획 종료일보다 늦는 작업일의 합. 구현을 시작한 뒤 이미 지나간 몫 (used)은 그때까지 한 일에서 빼고, 남은 몫만 구현에 더함. 둘 다 더하면 같은 1일을 두 번 셈
    const used = late && open && w?.D?.length ? Math.min(late * PER, Math.max(0, gone - w.D[0])) : 0;
    let prev = null;
    const push = (stage, hh, ln) => {
      if (!(hh > 0)) return;
      const j = { t, stage, left: size(hh), lane: ln, prev, pr: rank.indexOf(t.id), ticks: [] }, old = w?.[stage] ?? [];
      if (done !== undefined) { j.done = stage === 'T' && old.length ? Math.min(done, old.at(-1) + 1 + Math.max(0, at(st.end) - o.base.rows[t.id].E) * PER) : done; j.from = Math.min(old[0] ?? j.done - 1, j.done - 1); }
      else if (w && (!prev || prev.done !== undefined) && (stage === 'T' || open)) {
        const did = old.filter((x) => x < (stage === 'T' ? gone : gone - used));
        if (old[0] < gone) { j.from = old[0] + shift(t.id) * PER; j.left -= did.length; if (j.left <= 0) { j.left = 0; j.done = X; } }
      }
      J.push(prev = j); (first[t.id] ??= {})[stage] ??= j;
    };
    push('T', h.T, tl(t.id)); push('D', h.D + late * 8 - used / 20, lane);
    push('R', h.R, 'R'); push('F', h.F, lane); push('R2', h.R2, 'R'); push('I', h.I, tl(t.id));
    if (t.id === 'C-17') push('L', P.lead, null);
    E[t.id] = prev;
    if (done === undefined && prev.done !== undefined) { prev.done = undefined; prev.left = 1; } // 계획으로는 끝났어야 하는데 "완료"가 없음 = 아직 안 끝남
  }
  let now = X;
  const ready = (j) => {
    if (j.prev && !(j.prev.done <= now)) return false;
    const day = s0 + Math.floor(now / PER), from = o.free ? null : o.from?.[j.t.id] ?? FROM[j.t.id];
    if (from && day < at(from) && (j.stage === 'D' || NOTEST.has(j.t.id))) return false;
    const floor = o.floor?.[j.t.id]?.[j.stage]; if (floor > day) return false; // 여유일 계산: 늦은 작업은 계획보다 앞당기지 않음
    if (j.stage === 'T') return j.t.pre.every((q) => !first[q].T || first[q].T.done <= now); // 선행의 시험을 다 쓴 뒤에 다음 시험을 씀
    if (j.stage !== 'D') return true;
    return j.t.pre.every((q) => E[q].done !== undefined && Math.floor((E[q].done - 1) / PER) < Math.floor(now / PER));
  };
  const goal = o.goal ?? '검수2';
  while (E[goal].done === undefined) {
    const cap = o.cap ?? 2, free = { ...(split ? { T1: 1, T2: 1 } : { T: nT }), R: o.reviewers ?? 1, 22: cap, 23: cap, 24: cap, 8: 1 };
    for (const j of J.filter((x) => x.done === undefined && ready(x)).sort((a, b) => (a.stage === 'T') - (b.stage === 'T') || a.pr - b.pr)) {
      if (free[j.lane] !== undefined) {
        if (!free[j.lane]) continue;
        free[j.lane]--;
        if (j.stage === 'D') ((log[s0 + Math.floor(now / PER)] ??= {})[j.lane] ??= new Set()).add(j.t.id);
      }
      j.from ??= now; j.ticks.push(now);
      if (--j.left === 0) j.done = now + 1;
    }
    if (++now > PER * 90) throw new Error('끝나지 않음');
    if (o.stop !== undefined && now > (o.stop - s0 + 1) * PER) return null; // 정한 날을 넘긴 후보는 더 계산하지 않음
  }
  const d1 = (j) => (j ? s0 + Math.floor(j.from / PER) : null), d2 = (j) => (j ? s0 + Math.floor((j.done - 1) / PER) : null);
  const rows = Object.fromEntries(list.map(({ id }) => [id, { T: d1(first[id].T), Tend: d2(first[id].T), tick: first[id].T?.done, tickE: E[id].done, D: d1(first[id].D), E: d2(E[id]) }]));
  const work = {}; for (const j of J) (work[j.t.id] ??= {})[j.stage] = j.ticks;
  return { rows, end: d2(E[goal]), log, list, start: s0, work };
}
// 조건부 작업만 따로: 다른 선행이 모두 끝난 상태에서 조건이 선 날 바로 시작할 때 걸리는 작업일
export const alone = (ids) => { const l = COND.filter((t) => ids.includes(t.id)).map((t) => ({ ...t, pre: t.pre.filter((p) => ids.includes(p)) })); return run(l, 3, { order: ids, goal: ids.at(-1), free: true }).end + 1; };
{ // 순환이 있으면 모의 실행 전에 이름을 알리고 멈춤
  const pre = Object.fromEntries([...TASKS, ...COND, ...REOPEN].map((t) => [t.id, t.pre])), st = {};
  const go = (k, path) => { if (st[k] === 2) return; if (st[k] === 1) throw new Error('선행 순환: ' + [...path, k].join(' → ')); st[k] = 1; (pre[k] ?? []).forEach((p) => go(p, [...path, k])); st[k] = 2; };
  Object.keys(pre).forEach((k) => go(k, []));
}
// PLAN = 배정표 7.1 의 계획 (02-01 착수). 지연은 늘 이것과 비교. plannedFrom(착수) = 그날 착수해 계획대로 갈 때의 일정
export const PLAN = sim();
const memo = { 0: PLAN };
export const plannedFrom = (start) => (memo[start] ??= sim({ start }));
// 진행 상태를 넣은 예상은 모두 이 함수로만 계산: 착수일이 기준 일정, 남은 일정, 검사일에 함께 들어감
export const forecast = ({ start, status, asof, ratio, order }) => {
  if (!(start >= 0)) throw new Error('착수일이 작업일이 아님: ' + start);
  const base = plannedFrom(start);
  if (!Object.keys(status).length && !asof && !ratio) return base;
  // 상태에 적은 조건부 작업과 재개 작업은 일정에 넣음. from = 그날부터 할 수 있음 (승인, 이름, 자산이 늦을 때)
  const from = Object.fromEntries(Object.entries(status).filter(([, v]) => v.from).map(([k, v]) => [k, v.from]));
  return sim({ start, status, asof, ratio, base, from, order, c11: 'C-11' in status, extra: REOPEN.filter((t) => !t.base && t.id in status).map((t) => t.id) });
};
export const S0 = at(START), NOW = forecast({ start: S0, status: STATUS, asof: ASOF });
// 보고용 지연 = PLAN 보다 늦은 작업일. 착수 지연과 밀린 작업도 셈 (D19-5, D21-5)
export const lateOf = (s) => s.list.filter((t) => s.rows[t.id].E > PLAN.rows[t.id]?.E).map((t) => [t.id, s.rows[t.id].E - PLAN.rows[t.id].E]);
// 계획대로 끝낸 상태를 만들어 되짚는 시험에 씀
export const asPlanned = (start, asof) => Object.fromEntries(Object.entries(plannedFrom(start).rows).filter(([, v]) => v.E <= at(asof)).map(([k, v]) => [k, { state: '완료', end: md(v.E) }]));
// 실측 배율 = 끝난 작업의 실측 합 ÷ 예상 합. 남은 작업의 시험, 구현, 리뷰, 수정에만 곱함 (배정표 8.4, D19-6)
export const ratioOf = (ids) => {
  if (!ids.every((k) => STATUS[k]?.state === '완료' && ['T', 'D', 'R', 'F'].every((x) => STATUS[k].h?.[x] >= 0))) return null;
  const e = { T: 0, D: 0, R: 0, F: 0 }, a = { ...e };
  for (const k of ids) { const h = hours(TASKS.find((t) => t.id === k)); for (const x of ['T', 'D', 'R', 'F']) { e[x] += x === 'R' ? h.R + h.R2 : h[x]; a[x] += STATUS[k].h[x]; } }
  return Object.fromEntries(Object.keys(e).map((x) => [x, a[x] / e[x]]));
};
// 여유일 = 그 작업의 구현이 n작업일분 (8 h × n) 더 걸려 7.1 의 종료일보다 n작업일 이상 늦게 끝나도 계획 종료일을 지키는 최대 n (검수 4회차 6.1)
// 후보: 시작은 계획과 같거나 0 ~ 12작업일 뒤. 계획보다 앞당긴 후보는 쓰지 않음. 순서는 기본, 앞서 찾은 5개, 늦은 작업만 자리를 옮긴 것
// 처음부터 알고 순서를 다시 짠 값이라 진행 중의 판정에는 쓰지 않음 (출력 11, 13)
const slacks = {}, LIST = () => [...TASKS, ...REOPEN.filter((t) => t.base), ...tail].map((t) => ({ ...t, pre: [...t.pre] }));
export const slackPlan = (id, n) => {
  const P0 = PLAN.rows[id], orders = [ORDER, ORDER_R4A, ORDER_R3, ORDER_R2, ORDER_ALT, ORDER_R1, ...moved(id)];
  for (let k = 0; k <= 12 && P0.D + k + n <= PLAN.end + 1; k++) for (const order of orders) {
    const s = run(LIST(), 3, { order, late: { [id]: n }, floor: { [id]: { T: P0.T ?? 0, D: P0.D + k } }, stop: PLAN.end });
    if (s && s.end <= PLAN.end && s.rows[id].E >= P0.E + n) return s;
  }
  return null;
};
export const slack = (id) => { if (slacks[id] === undefined) { let n = 0; while (n < 12 && slackPlan(id, n + 1)) n++; slacks[id] = n; } return slacks[id]; };
// 진행 중에 1작업일 늦음을 안 때: 계획 종료일 저녁에 그 작업만 "구현, late 1", 나머지는 계획대로 (검수 4회차 6.1 의 3번)
const known = {};
export const inProgress = (id, n = 1, order) => { const go = () => { const d = md(PLAN.rows[id].E); return forecast({ start: 0, status: { ...asPlanned(0, d), [id]: { state: '구현', late: n } }, asof: d, order }); }; return order ? go() : (known[id + n] ??= go()); };
// 축소용 지연 [제안, BR-12] = 같은 입력의 예상 종료일 − 계획 종료일. 종료일과 반대 결론이 나올 수 없음
export const cutLate = (s) => Math.max(0, s.end - PLAN.end);

// ---------- 시험 이름 펼치기 ----------
export function expand(txt) {
  const out = new Set(), add = (p, a, b) => { for (let i = +a; i <= +(b || a); i++) out.add(p + i); };
  const eat = (re, fn) => { txt = txt.replace(re, (...m) => (fn(...m), ' ')); };
  txt = txt.replace(/\*\*|`/g, '').replace(/\([^)]*\)/g, ' ').replace(/#(\d)b/g, '#4b');
  eat(/병합 시험 ((?:#\d+b?(?:~#\d+)?(?:, (?=#))?)+)/g, (_, l) => { for (const m of l.matchAll(/#(\d+)(b)?(?:~#(\d+))?/g)) m[2] ? out.add(`병합 #${m[1]}b`) : add('병합 #', m[1], m[3]); });
  eat(/릴리스 점검 R(\d+)(?:~R(\d+))?/g, (_, a, b) => add('점검 R', a, b));
  eat(/V-([abc])/g, (_, a) => out.add('V-' + a));
  eat(/공백-([a-z]{1,2})/g, (_, a) => out.add('공백-' + a));
  eat(/\d+팀\/\S+|U-\d+|C-\d+|FR-\d+/g, () => {});
  eat(/\b(CM|CH|ER|RD|RT|IN|AU|SV|SC|PL|SH|CL|ST|[MNPSRTBXHDV])(\d+)(?:\s*~\s*[A-Z]+(\d+))?/g, (_, p, a, b) => add({ V: '팩 V', D: '시험 D' }[p] ?? p, a, b));
  return out;
}

export const k4t = (s) => `${md(checkDay(s))} 에 ${k4c(s)}`;
const row = (...a) => console.log(a.join(' | ')), f1 = (x) => (Math.abs(x) < 0.05 ? 0 : x).toFixed(1);
// 지금 돌릴 시험 = 통합이나 완료인 작업의 폴더. 나머지는 미리 쓴 시험이라 빼고 "미실행"으로 적음 (배정표 1.4)
const globs = (st) => [...TASKS, ...COND, ...REOPEN].filter((t) => ['통합', '완료'].includes(st[t.id]?.state)).flatMap((t) => [...(t.files ?? []), ...t.tfiles]).filter((f) => /^tests\/(?!support).*\*\*$/.test(f)).map((f) => f + '/*.test.ts');
const NODE = 'node --disable-warning=ExperimentalWarning --disable-warning=MODULE_TYPELESS_PACKAGE_JSON';
// C-20 의 통합 뒤 C-05a r2 가 끝날 때까지 V-a, V-b 는 옛 기준이라 빼고 알림
const ran = (st, k) => ['통합', '완료'].includes(st[k]?.state), waitsBase = (st) => ran(st, 'C-20') && !ran(st, 'C-05a r2');
const testCmd = (st) => { const g = globs(st).filter((f) => !waitsBase(st) || !f.startsWith('tests/render/c05a/')), b = g.filter((f) => /^tests\/(rules|save|pack|portal|chain\/c18[ac]|game\/t13a|render\/c05a)\//.test(f)); return [`시험(전체): ${g.length ? `${NODE} --test ${g.map((x) => `"${x}"`).join(' ')}` : '통합이나 완료인 작업 없음'}`, `빌드의 --tests 값: ${b.join(',') || 'none'}`, ...(waitsBase(st) ? ['기준 갱신 대기 (미실행): tests/render/c05a, C-05a r2 뒤에 다시 넣음'] : [])]; };
if (process.argv[1]?.endsWith('plan.mjs') && process.argv.some((x) => /^--tests(=|$)/.test(x))) {
  const own = process.argv.find((x) => x.startsWith('--tests='))?.slice(8).split(',').filter(Boolean) ?? [], no = own.filter((k) => ![...TASKS, ...COND, ...REOPEN].some((t) => t.id === k));
  if (no.length) throw new Error('없는 작업: ' + no.join(', '));
  console.log(testCmd({ ...STATUS, ...Object.fromEntries(own.map((k) => [k, { state: '통합' }])) }).join('\n'));
}
else if (process.argv[1]?.endsWith('plan.mjs')) {
  const ALL = [...TASKS, ...COND], bad = [], of = (c) => ALL.filter((t) => t.card === c);
  const check = (name, list) => { row(name, list.length ? `실패 ${list.length}건` : '통과', list.join(', ')); if (list.length) bad.push(name); };
  const preOf = (k) => [...ALL, ...REOPEN].find((t) => t.id === k)?.pre ?? (k === 'O-07' ? ['C-14', 'C-15'] : []);
  const anc = (k, s = new Set()) => { for (const p of preOf(k)) if (!s.has(p)) { s.add(p); anc(p, s); } return s; };

  console.log(`[1] 구조 검사 (기본 작업 ${TASKS.length}개, 조건부 ${COND.length}개)`);
  const ids = new Set([...ALL, ...REOPEN].map((t) => t.id)), OWN = ['O-07', 'O-08', '검수1', '재작업1', '검수2']; // OWN = 상태만 적는 일
  check('없는 선행', [...ALL, ...REOPEN].flatMap((t) => t.pre).filter((p) => !ids.has(p) && p !== 'O-07'));
  check('선행 순환', [...ids].filter((k) => anc(k).has(k)));
  const own = [...ALL, ...REOPEN.map((t) => ({ ...t, files: [] }))].flatMap((t) => [...t.files, ...t.tfiles].map((f) => [f, t.id])), dup = [];
  own.forEach(([f, a], i) => own.slice(i + 1).forEach(([g, b]) => {
    const x = f.replace('**', ''), y = g.replace('**', '');
    if (x === y || (f !== x && y.startsWith(x)) || (g !== y && x.startsWith(y))) dup.push(`${a}:${f} = ${b}:${g}`);
  }));
  check(`파일 중복과 포함 (경로 ${own.length}개, 재개 작업의 시험 폴더 ${REOPEN.length}개 포함)`, dup);
  const inside = (t, f, set) => (set[t.team] ?? []).some((p) => f.startsWith(p));
  const src = ALL.flatMap((t) => t.files.map((f) => [t, f]));
  check('팀 경로 밖', src.filter(([t, f]) => !inside(t, f, PATHS) && !inside(t, f, REQUESTED)).map(([t, f]) => `${t.id}:${f}`).concat(ALL.flatMap((t) => t.tfiles).filter((f) => !f.startsWith('tests/'))));
  row('경로 추가 요청이 필요한 파일', src.filter(([t, f]) => !inside(t, f, PATHS)).map(([t, f]) => `${t.id}:${f}`).join(', '));
  check('병렬 묶음 크기 3~5 밖', BUNDLES.filter(([n, t]) => n.startsWith('묶음') && (t.length < 3 || t.length > 5)).map(([n]) => n));
  check('묶음 안 선행 관계', BUNDLES.flatMap(([n, t]) => t.flatMap((a) => t.filter((b) => anc(a).has(b)).map((b) => `${n} ${a} ← ${b}`))));
  const spec = readFileSync(new URL('../02_interface-spec.md', import.meta.url), 'utf8').split('### 2.4 ')[1].split('\n## 3.')[0], TID = /C-\d\d[a-c]?|13[a-d]\d?/g, calls = [];
  for (const l of spec.split('\n').filter((x) => x.startsWith('| `src/'))) { const c = l.split(/(?<!\\)\|/).map((x) => x.trim()); for (const p of c[3].match(TID) ?? []) for (const u of c[4].match(TID) ?? []) if (p !== u) calls.push([p, u]); }
  check(`명세 2.4 의 부르는 작업 중 선행에 없음 (호출 ${calls.length}쌍)`, calls.length < 40 ? ['명세 표를 읽지 못함'] : calls.filter(([p, u]) => !ids.has(p) || !ids.has(u) || !anc(u).has(p)).map(([p, u]) => `${u} ← ${p}`));
  check('상태 자료의 이름이나 값이 틀림', Object.entries(STATUS).filter(([k, v]) => !(ids.has(k) || OWN.includes(k)) || !STATES.includes(v.state)).map(([k]) => k));
  const errS = Object.entries(STATUS).flatMap(([k, v]) => [
    v.state === '완료' && !(at(v.end) >= 0 && at(v.end) <= at(ASOF)) && `${k}: 완료인데 end 가 없거나 작업일이 아니거나 ASOF 뒤`,
    v.state === '완료' && [...ALL, ...REOPEN].find((t) => t.id === k)?.pre.some((p) => ids.has(p) && STATUS[p]?.state !== '완료') && `${k}: 선행이 완료가 아님`,
    v.late !== undefined && !(v.late >= 0) && `${k}: late`, v.from !== undefined && at(v.from) < 0 && `${k}: from 이 작업일이 아님`].filter(Boolean));
  if (Object.keys(STATUS).length && at(ASOF) < 0) errS.push('ASOF 없음'); check('상태 자료의 날짜와 순서가 틀림', errS);
  check('착수일 START 가 틀림', [S0 < 0 && '작업일이 아니거나 02-01 전', ASOF && at(ASOF) < S0 && 'ASOF 가 START 보다 앞', ...Object.entries(STATUS).filter(([, v]) => v.end && at(v.end) < S0).map(([k]) => `${k}: end 가 START 보다 앞`)].filter(Boolean));
  const shared = ONCE.flatMap((g) => { // 1회를 함께 쓸 수 있는지 계산한 날짜로 확인
    const E = g.map((k) => PLAN.rows[k].E), last = Math.max(...E), next = PLAN.list.filter((t) => !g.includes(t.id) && t.pre.some((x) => g.includes(x)));
    return [last - Math.min(...E) > 1 && '종료일이 2작업일 이상 떨어짐', !BUNDLES.some(([, t]) => g.every((k) => t.includes(k))) && '다른 묶음', g.some((a) => g.some((b) => anc(a).has(b))) && '서로 선행', ...next.filter((t) => PLAN.rows[t.id].D <= last).map((t) => `${t.id} 이 먼저 기다림`)].filter(Boolean).map((w) => g.join('+') + ': ' + w);
  });
  check(`시험 준비와 통합을 함께 쓸 수 없는 묶음 (함께 쓰는 묶음 ${ONCE.length}개)`, shared);
  // 배정표 4.2 의 몫과 4.1 의 시험 목록 대조: 4.2 에 나온 작업은 4.1 의 자기 줄에 그 시험이 1개 이상 있어야 함 (재개 작업 제외)
  const s42 = readFileSync(new URL('../01_task-board.md', import.meta.url), 'utf8').split('\n### 4.2 ')[1].split('\n### 4.3 ')[0], part = [];
  for (const l of s42.split('\n').filter((x) => x.startsWith('| '))) {
    const [name, who] = l.slice(2).split(' | '), t = expand(name.replace(/ ~ /g, '~').replace(/병합 #/g, '병합 시험 #').replace(/점검 R/g, '릴리스 점검 R')); for (const x of ['재현 해시', '전체 회귀']) if (name.includes(x)) t.add(x);
    for (const p of (who ?? '').split('<br>')) for (const k of (p.match(/^((?:C-\d\d[a-c]?|13[a-d]\d?)(?:, )?)+(?= = )/)?.[0] ?? '').match(TID) ?? []) part.push([k, name, ALL.find((x) => x.id === k)?.tests.some((x) => t.has(x))]);
  }
  check(`배정표 4.2 에 나온 몫 중 4.1 에 시험이 없음 (몫 ${part.length}개)`, part.length < 60 ? ['4.2 표를 읽지 못함'] : part.filter((x) => !x[2]).map(([k, n]) => `${k} ${n}`));
  const inB = BUNDLES.flatMap(([, t]) => t);
  check('묶음이나 직렬 구간에 정확히 1번 들지 않은 작업', TASKS.map((t) => t.id).filter((k) => inB.filter((x) => x === k).length !== 1));
  // 시험 담당 2명 (D23-1): 작업마다 담당 1명, 두 담당의 파일 겹침 0
  const TW = [...ALL, ...REOPEN];
  check('시험 담당이 없거나 1, 2 가 아닌 작업', TW.map((t) => t.id).filter((k) => ![1, 2].includes(TESTER[k])).concat(Object.keys(TESTER).filter((k) => !ids.has(k))));
  // 25팀이 직접 고치는 파일도 넣음: 25팀 작업의 소유 파일, 25팀 재개 작업이 고치는 시험 폴더 (예: C-05a r2 → tests/render/c05a/)
  const tf = (n) => TW.filter((t) => TESTER[t.id] === n).flatMap((t) => [...(t.tfiles ?? []), ...(t.team === 25 ? [...(t.files ?? []), ...[...(t.what ?? '').matchAll(/`(tests\/[^`]*)`/g)].map((m) => m[1].replace(/\/?$/, '/**'))] : [])]), f1s = tf(1), f2s = tf(2);
  check('시험 담당 1 과 2 가 같은 파일이나 폴더를 씀', f1s.flatMap((a) => f2s.filter((b) => { const x = a.replace('**', ''), y = b.replace('**', ''); return x === y || (a !== x && y.startsWith(x)) || (b !== y && x.startsWith(y)); }).map((b) => `${a} = ${b}`)));
  for (const n of [1, 2]) { const l = [...TASKS, ...REOPEN.filter((t) => t.base)].filter((t) => TESTER[t.id] === n), h = l.reduce((a, t) => { const x = hours(t); return a + x.T + x.I + (t.team === 25 ? x.D : 0); }, 0); row(`시험 담당 ${n}: 기본 일정의 작업 ${l.length}개, 시험과 통합과 25팀 일 ${f1(h)} h`, l.map((t) => t.id).join(', ')); }

  console.log('\n[2] 개발 가이드, 추적표, PRD 와 대조 (실행할 때 원문을 읽음)');
  const read = (f) => readFileSync(new URL(`../../70_prd_adr/${f}`, import.meta.url), 'utf8');
  const dg = read('dev-guide.md'), tr = read('traceability.md'), prd = read('PRD.md'), cards = [...dg.matchAll(/^### (C-\d\d) /gm)].map((m) => m[1]);
  check(`작업 카드 ${cards.length}장 중 배정 없음`, cards.filter((c) => !of(c).length));
  const dReq = [], dTest = [], dPre = [], allT = new Set(ALL.flatMap((t) => t.tests));
  for (const c of cards) {
    const sec = dg.split(`\n### ${c} `)[1].split(/\n##/)[0], cell = (k) => sec.split('\n').find((l) => l.startsWith(`| ${k} |`)).split(' | ').slice(1).join(' | ');
    const rq = new Set(cell('관련 ID').match(/(?:FR|NFR|CON|EXP|GATE)-\w+/g)), mine = new Set(of(c).flatMap((t) => t.req));
    dReq.push(...[...rq].filter((x) => !mine.has(x)).map((x) => `${c} 빠짐 ${x}`), ...[...mine].filter((x) => !rq.has(x)).map((x) => `${c} 더함 ${x}`));
    const want = expand(c === 'C-13' ? [...sec.matchAll(/^\| 13[abc] \|[^|]*\|([^|]*)\|/gm)].map((m) => m[1]).join(' , ') : cell('먼저 쓸 실패 시험'));
    if (c === 'C-04') want.delete('팩 V8'); // 카드 원문: V8 = C-16 에서 통과
    const have = new Set(of(c).flatMap((t) => t.tests));
    dTest.push(...[...want].filter((x) => !have.has(x)).map((x) => `${c} ${x}`));
    const up = new Set(of(c).flatMap((t) => [...anc(t.id)]).map((x) => [...ALL, ...REOPEN].find((t) => t.id === x)?.card ?? x));
    dPre.push(...(cell('선행').match(/[CO]-\d\d/g) ?? []).filter((x) => !(c === 'C-14' && x === 'C-11') && x !== 'O-01' && !up.has(x)).map((x) => `${c} ← ${x}`));
  }
  check('카드의 관련 ID 와 다름 (양방향)', dReq); check('카드의 "먼저 쓸 실패 시험" 중 빠짐', dTest); check('카드의 선행 중 빠짐', dPre);
  const gaps = [...new Set([...tr.matchAll(/^\| (공백-[a-z]+) \|/gm)].map((m) => m[1]))];
  check(`공백 시험 ${gaps.length}개 중 배정 없음 (공백-d = 병합 시험 10개)`, gaps.filter((g) => (g === '공백-d' ? ['#1', '#2', '#3', '#4', '#4b', '#5', '#6', '#7', '#8', '#9'].some((x) => !allT.has('병합 ' + x)) : !allT.has(g))));
  const trT = new Set(), trR = [];
  for (const l of tr.split('## 3.')[0].split('\n')) { const c = l.split(' | '); if (/^\| (FR|NFR)-\d\d$/.test(c[0])) { trR.push(c[0].slice(2)); expand(c[5]).forEach((x) => trT.add(x)); } }
  check(`추적표 요구 ${trR.length}개의 시험 ID ${trT.size}개 중 작업 없음 (점검 R12 = 제출 전 점검이라 제외, 배정표 5.4)`, [...trT].filter((x) => !allT.has(x) && x !== '점검 R12'));
  const rm = new Set(ALL.flatMap((t) => t.req)), pr = new Set(prd.match(/\b(?:FR|NFR)-\d\d\b/g));
  check(`요구 중 작업 없음 (추적표 ${trR.length}개, PRD ${pr.size}개)`, [...new Set([...pr, ...trR])].filter((x) => !rm.has(x)));
  const t43 = new Set(); for (const m of dg.split('### 4.3 ')[1].split('### 4.4')[0].matchAll(/^\| \d+ \| ([^|]*) \|/gm)) expand(m[1].replace(/·P14/, ', P14')).forEach((x) => t43.add(x));
  check(`개발 가이드 4.3 의 시험 ${t43.size}개 중 배정 없음`, [...t43].filter((x) => !allT.has(x)));
  const port = TASKS.reduce((a, t) => a + t.n[0], 0); check(`이식 49 + 재사용 17 = 66건과 다름 (배정 ${port}건)`, port === 66 ? [] : [port]);
  const re = ['CM4', 'CM8', 'CM10', 'CM11', 'H4', 'H11', '시험 D1', 'CM5', 'CM6', 'CM7', 'H7', '시험 D2', '시험 D3', '시험 D4']; check(`재작성 ${re.length}건 중 배정 없음`, re.filter((x) => !allT.has(x)));

  console.log('\n[3] 작업별 시간 h [추정]: 작업 | 시험 | 구현 | 리뷰 (재리뷰 포함) | 수정 | 통합과 21팀');
  const S = [0, 0, 0, 0, 0];
  for (const t of [...TASKS, ...REOPEN.filter((x) => x.base)]) { const h = hours(t), v = [h.T, h.D, h.R + h.R2, h.F, h.I]; v.forEach((x, i) => (S[i] += x)); row(t.id, ...v.map(f1)); }
  row('합계', ...S.map(f1)); row('팀장 채점, 검수 2회, 재작업 1회', '22.0');
  const tot = S.reduce((a, b) => a + b) + 22;
  row('총합', f1(tot), '6부서 351.1', `차이 ${f1(tot - 351.1)}`); row('항목별 차이', ...S.map((x, i) => f1(x - [93.1, 152.0, 47.7, 22.8, 13.5][i])));

  console.log('\n[4] 날짜 [계산]: 작업 | 시험 시작 | 시험 끝 | 구현 시작 | 종료 | 여유일');
  for (const { id } of PLAN.list) { const x = PLAN.rows[id]; row(id, x.T === null ? '-' : md(x.T), x.T === null ? '-' : md(x.Tend), md(x.D), md(x.E), slack(id)); }
  row('구현 종료', DAYS[PLAN.end], `${PLAN.end + 1}작업일`, `기준값 v6 = 2027-03-09, 24작업일, 차이 ${PLAN.end - at('03-09')}작업일`);

  row('여유 0 작업 (재개와 마무리 제외)', TASKS.filter((t) => slack(t.id) === 0).map((t) => t.id).join(', '));
  row('여유 1 작업', TASKS.filter((t) => slack(t.id) === 1).map((t) => t.id).join(', '));
  // 확인: 종료일 + 여유일이 뒤 작업의 가능한 가장 늦은 시작보다 앞. 가장 늦은 시작 = 앞 작업과 다투지 않고 뒤로만 이어 갈 때의 구현 시작일
  const latest = {}, lateStart = (k) => (latest[k] ??= (() => { const nx = PLAN.list.filter((t) => t.pre.includes(k)), end = nx.length ? Math.min(...nx.map((t) => lateStart(t.id))) - 1 : PLAN.end, t = PLAN.list.find((x) => x.id === k), h = t.plain ? t.D : (({ D, R, F, R2, I }) => D + R + F + R2 + I)(hours(t)) + (k === 'C-17' ? P.lead : 0); return end - Math.ceil(h / 8 - 1e-9) + 1; })());
  check('종료일 + 여유일이 뒤 작업의 가장 늦은 시작보다 앞이 아님', PLAN.list.flatMap(({ id }) => PLAN.list.filter((t) => t.pre.includes(id)).filter((t) => PLAN.rows[id].E + slack(id) >= lateStart(t.id)).map((t) => `${id} ${md(PLAN.rows[id].E + slack(id))} → ${t.id} ${md(lateStart(t.id))}`)));
  check('여유일만큼 늦은 일정에서 시작이 계획보다 이르거나 종료가 덜 늦음', PLAN.list.filter(({ id }) => slack(id) > 0).filter(({ id }) => { const s = slackPlan(id, slack(id)), a = s.rows[id], b = PLAN.rows[id]; return a.D < b.D || (b.T !== null && a.T < b.T) || a.E < b.E + slack(id) || s.end > PLAN.end; }).map((t) => t.id));

  console.log('\n[5] 7팀 schedule.mjs 의 종료일과 비교: 카드 | 7팀 | 21팀 | 차이 작업일 (음수 = 빠름)');
  const G = { 'C-01': ['C-01a', 'C-01b', 'C-01c'], 'C-04': ['C-04a', 'C-04b'], 'C-05': ['C-05a', 'C-05b'], 'C-08': ['C-08a', 'C-08b'], 'C-18': ['C-18a', 'C-18b', 'C-18c'], '13b': ['13b1', '13b2', '13b3', '13d'], '13c': ['13c1', '13c2'], 'C-14': ['C-05a r2', 'C-14', 'C-15'] };
  for (const m of read('tools/schedule-output.txt').split('\n[2]')[1].split('\n[3]')[0].matchAll(/^(\S+) \| (\S+) \| (\S+) \| (\S+) \| (\d+)/gm)) { const e = Math.max(...(G[m[1]] ?? [m[1]]).map((x) => PLAN.rows[x].E)); row(m[1], m[4], md(e), e - at(m[4])); }

  console.log('\n[6] 날짜별로 구현이 진행된 작업 (같은 순간은 팀당 2자리 이내, 하루 안에서 이어지면 3개 이상 보일 수 있음): 날 | 22팀 | 23팀 | 24팀 | 8팀 | 25팀 시험 담당 1 | 25팀 시험 담당 2');
  for (const [d, l] of Object.entries(PLAN.log)) row(md(+d), ...[22, 23, 24, 8, 'T1', 'T2'].map((k) => [...(l[k] ?? [])].join(' ') || '-'));

  console.log(`\n[7] K4(a) 완료 수 (중단선 4 미만, 검사일 = 착수일 포함 16작업일째 = ${md(checkDay(PLAN))})`);
  for (const d of ['02-15', '02-22', '02-23', '02-24', '02-25', '02-26', '03-02', '03-03', '03-04', '03-05']) row(d, k4(PLAN, at(d)));
  for (const [n, t] of K4) row(n, '예정일', md(Math.max(...t.map((x) => PLAN.rows[x].E))));

  console.log('\n[8] 처음부터 알고 순서를 다시 짤 때, 한 작업의 구현이 8 h 더 걸림: 작업 | 구현 종료 | K4(a) 검사일의 완료 수 | 그 작업의 종료');
  for (const { id } of [...TASKS, ...REOPEN.filter((t) => t.base)]) { const s = slackPlan(id, 1) ?? sim({ late: { [id]: 1 }, floor: { [id]: { T: PLAN.rows[id].T ?? 0, D: PLAN.rows[id].D } } }); row(id, md(s.end), k4c(s), md(s.rows[id].E)); }

  console.log('\n[9] 다른 경우: 경우 | 구현 종료 | 작업일 | K4(a) 검사일과 완료 수');
  for (const [n, o] of [['구현 팀당 1자리', { cap: 1 }], ['비교: 시험 담당 1명 (D23 전의 계획)', { testers: 1 }], ['비교: 시험 담당 2명이 작업을 나누지 않고 아무 일이나 맡을 때', { pool: true }], ['리뷰 담당도 2명', { reviewers: 2 }], ['시험 준비와 통합을 나눈 작업마다 1회씩 할 때', { solo: true }], ['비교: 3회차처럼 C-08, C-18, 13b 전체가 1회를 함께 쓸 때', { once: ONCE_R3 }], ['승인 02-18: C-11 과 O-08 포함', { c11: true }], ['최종 기호 교체 (C-05b r2) 포함', { extra: ['C-05b r2'] }], ['문제 판 교체 (C-03 r2, C-04a r2, C-16 r2) 포함', { extra: ['C-03 r2', 'C-04a r2', 'C-16 r2'] }], ['13d 2작업일 지연', { late: { '13d': 2 } }], ['13d 3작업일 지연', { late: { '13d': 3 } }], ['C-07 4작업일 지연', { late: { 'C-07': 4 } }], ['착수 1일 지연 (02-02)', { start: 1 }], ['착수 2일 지연 (02-03)', { start: 2 }],
    ['이름이나 처리방침 문안 확정 03-02 (r2b 03-03, 재측정 1 h 포함)', { from: { 'C-09 r2b': '03-03' }, xi: { 'C-09 r2b': 1 } }], ['이름이나 처리방침 문안 확정 03-03 (r2b 03-04, 재측정 1 h 포함)', { from: { 'C-09 r2b': '03-04' }, xi: { 'C-09 r2b': 1 } }],
    ['자산 1작업일 지연 (02-16 수령, r2a 02-17 부터)', { from: { 'C-09 r2a': '02-17' } }], ['자산 2작업일 이상 지연 (02-17 보고, 현행으로 r2a 02-18 부터)', { from: { 'C-09 r2a': '02-18' } }],
    ['지연 입력의 바른 예: C-06 만 1', { late: { 'C-06': 1 } }], ['지연 입력의 틀린 예: C-06 과 밀린 13b1, 13b2, 13b3, 13d 에 1씩', { late: { 'C-06': 1, '13b1': 1, '13b2': 1, '13b3': 1, '13d': 1 } }],
    ['비교: C-15 를 C-20 앞에 둔 1회차 계획', { order: ORDER_R1, pre: { 'C-15': ['13d'] } }], ['비교: 3회차의 순서 그대로', { order: ORDER_R3 }], ['비교: 3회차 재작업에서 더한 단언 20개와 연쇄 구현 0.5 h 를 뺄 때', { less: ADDED, D: { 'C-18a': 4.55, 'C-18b': 2 } }], ['비교: 6부서 답으로 더한 단언 27개와 구현 2.5 h 를 뺄 때', { less: Object.fromEntries(Object.entries(ANSWERED).map(([k, v]) => [k, v[0]])), D: Object.fromEntries(Object.entries(ANSWERED).map(([k, v]) => [k, TASKS.find((t) => t.id === k).D - v[1]])) }],
    ['비교: 검수 4회차로 더한 단언과 구현 시간을 뺄 때', { less: Object.fromEntries(Object.entries(ROUND4).map(([k, v]) => [k, v[0]])), D: Object.fromEntries(Object.entries(ROUND4).map(([k, v]) => [k, TASKS.find((t) => t.id === k).D - v[1]])) }],
    ['비교: D23 뒤 정정과 답으로 더한 단언 10개와 구현 0.25 h 를 뺄 때', { less: Object.fromEntries(Object.entries(D23ADD).map(([k, v]) => [k, v[0]])), D: Object.fromEntries(Object.entries(D23ADD).map(([k, v]) => [k, TASKS.find((t) => t.id === k).D - v[1]])) }],
    ['배율 예: 남은 작업의 시험과 구현이 1.1배', { ratio: { T: 1.1, D: 1.1, R: 1, F: 1 } }]]) {
    const s = sim(o); row(n, md(s.end), s.end - s.start + 1, k4t(s));
    if (n.startsWith('자산')) row('그때 C-09 r2a 시험 시작과 종료, C-20 종료', md(s.rows['C-09 r2a'].T), md(s.rows['C-09 r2a'].E), md(s.rows['C-20'].E));
    if (o.c11) row('C-11 의 시험 시작, 구현 시작, 종료, O-08, C-14 시작', md(s.rows['C-11'].T), md(s.rows['C-11'].D), md(s.rows['C-11'].E), md(s.rows['O-08'].E), md(s.rows['C-14'].D));
  }
  console.log('보안 승인일 (다음 작업일부터 C-11) | C-11 종료 | O-08 | 구현 종료 | K4(a)');
  for (const a of ['02-04', '02-10', '02-12', '02-15', '02-16', '02-17', '02-18', '02-19', '02-22', '02-23', '02-24', '02-25', '02-26', '03-02']) { let s; for (let b = at(a) + 1; b <= Math.max(at('02-23'), at(a) + 1); b++) { const x = sim({ c11: true, from: { 'C-11': md(b) } }); if (!s || x.end < s.end) s = x; } row(a, md(s.rows['C-11'].E), md(s.rows['O-08'].E), md(s.end), k4t(s)); }
  console.log('\n[10] 조건부 작업의 시간 h [추정]과 걸리는 작업일 [계산]: 작업 | 시험 | 구현 | 리뷰 | 수정 | 통합 | 합');
  for (const t of COND) { const h = hours(t), v = [h.T, h.D, h.R + h.R2, h.F, h.I]; row(t.id, ...v.map(f1), f1(v.reduce((a, b) => a + b))); }
  for (const g of [['C-11'], ['C-12'], ['C-12', 'C-19'], ['C-21a'], ['C-21a', 'C-21b']]) { const n = alone(g); row(g.join(' → '), `${n}작업일`, ...(g.includes('C-21b') ? [`03-09 에 끝내는 가장 늦은 시작 ${md(at('03-09') - n + 1)}`] : [])); }

  console.log('소유자 확인의 가장 이른 날 (앞 작업이 모두 끝난 다음 작업일)');
  for (const [o, p] of [['O-04', ['C-06']], ['O-05', ['C-06b', 'C-04b']], ['O-06', [...T13, 'C-05a r2']]]) row(o, md(Math.max(...p.map((x) => PLAN.rows[x].E)) + 1));

  console.log('\n[11] 진행 상태를 넣은 예상: 완료 | 구현 종료 | K4(a) 검사일과 완료 수');
  const show = (n, s) => row(n, md(s.end), k4t(s));
  row('실제 착수일', START, `계획보다 ${S0}작업일 늦음`);
  show(`${TASKS.filter((t) => STATUS[t.id]?.state === '완료').length}/${TASKS.length}`, NOW);
  row('축소용 지연 [제안, BR-12] (예상 종료일 − 계획 종료일)', cutLate(NOW));
  row('보고용 지연 (계획 종료일보다 늦은 작업일, 밀린 작업 포함)', lateOf(NOW).map((x) => x.join(' ')).join(', ') || '없음');

  console.log('\n[12] 실측 배율로 다시 계산 (남은 작업에만 곱함): 근거 | 시험 | 구현 | 리뷰 | 수정 | 구현 종료 | K4(a)');
  const C1 = ['C-01a', 'C-01b', 'C-01c'], arg = process.argv.find((x) => x.startsWith('--ratio='))?.slice(8).split(',').map(Number);
  if (arg && !(arg.length === 4 && arg.every((x) => x > 0))) throw new Error('--ratio=시험,구현,리뷰,수정 에 0 보다 큰 수 4개가 필요');
  for (const [n, q] of [['C-01 실측', ratioOf(C1)], ['C-01, C-02 실측', ratioOf([...C1, 'C-02'])], ...(arg ? [['직접 넣은 값', { T: arg[0], D: arg[1], R: arg[2], F: arg[3] }]] : [])])
    if (q) show([n, ...['T', 'D', 'R', 'F'].map((x) => q[x].toFixed(2))].join(' | '), forecast({ start: S0, status: STATUS, asof: ASOF, ratio: q })); else row(n, '실측 없음');
  console.log('\n[13] 시험 실행 범위의 예 (C-01 완료, C-02 통합, 미리 쓴 C-04b 시험은 제외)');
  console.log(testCmd(Object.fromEntries([...C1.map((k) => [k, { state: '완료' }]), ['C-02', { state: '통합' }], ['C-04b', { state: '시험 작성' }]])).join('\n'));
  { const st = Object.fromEntries([...TASKS, ...REOPEN.filter((t) => t.base)].map((t) => [t.id, { state: t.id === 'C-17' ? '시험 작성' : '완료' }])), g = globs(st), own = (x) => g.filter((y) => y.includes(x));
    row('C-14 때의 전체 시험 (C-17 은 시험 작성)', `폴더 ${g.length}개`, `C-14 의 폴더 ${own('tests/visual').length}개`, `C-17 의 폴더 ${own('/c17/').length}개`); check('C-14 의 전체 시험에 C-17 의 미리 쓴 시험이 섞임', own('/c17/'));
    const w = testCmd({ ...st, 'C-05a r2': { state: '대기' } }); check('C-20 뒤, 기준 갱신 전의 전체 시험에 V-a, V-b 가 섞임', w.slice(0, 2).filter((x) => x.includes('c05a')).concat(w.length === 3 ? [] : ['알림 없음'])); }
  console.log('진행 중에 1작업일 지연을 알 때 (계획 종료일 저녁, 나머지는 계획대로): 늦은 작업 | 안 날 | 여유일 | 구현 종료 | K4(a) | 축소용 지연');
  const twice = [], wait = [], crit = [], BASE = [...TASKS, ...REOPEN.filter((t) => t.base)];
  for (const { id } of BASE) { const s = inProgress(id), own = s.rows[id].E - PLAN.rows[id].E; row(id, md(PLAN.rows[id].E), slack(id), md(s.end), k4t(s), cutLate(s)); if (own !== 1) { // 다른 작업에 자리를 내줘 더 늦은 것인지, 같은 1일을 두 번 센 것인지 가름: 이 작업을 맨 앞에 두고 다시 계산
      const f = inProgress(id, 1, [id, ...ORDER.filter((x) => x !== id)]), o1 = f.rows[id].E - PLAN.rows[id].E; wait.push(`${id} ${own}작업일 (맨 앞에 두면 ${o1}작업일, 종료 ${md(f.end)})`); if (o1 !== 1) twice.push(`${id} ${o1}작업일`); } if (s.end > PLAN.end) crit.push(id); }
  row(`진행 중 1작업일 지연으로 종료일이 밀리는 작업 ${crit.length}개 = 임계 작업 (BR-12)`, crit.join(', '));
  row('밀리지 않는 작업', BASE.filter((t) => !crit.includes(t.id)).map((t) => t.id).join(', '));
  { // 배정표 8.1 의 예
    for (const o of [{ 'C-07': 4 }, { 'C-02': 2 }, { 'C-07': 4, 'C-02': 2 }]) { const d = md(Math.max(...Object.keys(o).map((k) => PLAN.rows[k].E))), st = asPlanned(0, d); for (const [k, n] of Object.entries(o)) st[k] = { state: '구현', late: n }; for (const k of Object.keys(st)) if (BASE.find((t) => t.id === k)?.pre.some((q) => st[q]?.state !== '완료')) delete st[k]; const s = forecast({ start: 0, status: st, asof: d }); row('8.1 의 예: ' + Object.entries(o).map((x) => x.join(' ')).join(', '), d, md(s.end), k4t(s), '축소용 ' + cutLate(s)); } }
  row('1작업일로 넣었으나 시험, 리뷰 담당을 다른 작업에 내줘 더 늦게 끝나는 작업', wait.join(', ') || '없음');
  check('1작업일로 넣은 지연이 맨 앞에 두어도 그 작업에서 1작업일로 나오지 않음 (두 번 셈)', twice);
  console.log('\n[14] 되짚는 시험: 계획대로 끝낸 상태를 출력 11 과 같은 함수에 넣음. 종료일과 완료 수가 착수일만 옮긴 일정과 같아야 통과');
  console.log('착수 | 상태를 적은 날 | 끝난 작업 | 구현 종료 | K4(a) | 가장 큰 보고용 지연 | 판정');
  const broken = [];
  for (const st of ['02-01', '02-02', '02-03']) for (const asof of ['02-05', '02-15', '02-23']) {
    const start = at(st), status = asPlanned(start, asof), s = forecast({ start, status, asof }), worst = Math.max(0, ...lateOf(s).map((x) => x[1]));
    const ok = s.end === PLAN.end + start && k4c(s) === k4c(PLAN) && checkDay(s) === start + 15 && worst === start;
    row(st, asof, Object.keys(status).length, md(s.end), k4t(s), worst, ok ? '통과' : '실패'); if (!ok) broken.push(st + '/' + asof);
  }
  check('되짚는 시험', broken);
  console.log(`\n결과: 실패한 검사 ${bad.length}건${bad.length ? ': ' + bad.join(' / ') : ''}`);
  process.exitCode = bad.length ? 1 : 0;
}
