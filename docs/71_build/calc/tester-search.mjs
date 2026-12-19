// 21팀 시험 담당 2명의 작업 나누기 찾기 (문서용, D23-1). 실행: node docs/71_build/calc/tester-search.mjs <시드> <횟수> > docs/71_build/calc/tester-search-output.txt
// 작업마다 담당 1명 (1 또는 2). 그 담당이 시험 작성, 통합, 25팀 작업을 함. 시간, 선행, 순서 후보는 plan.mjs 그대로
// 점수 (작을수록 좋음): 구현 종료일 → K4(a) 검사일의 완료 수 (많을수록) → 작업 종료일 합. 출발점 3개 (팀별, 번갈아, 모두 1)
// 묶인 담당: 25팀 재개 작업이 다른 작업의 시험 폴더를 고치면 그 작업과 같은 담당 (C-05a r2 → C-05a). 다르면 같은 파일을 두 담당이 씀
// 방법: 작업 1~2개의 담당을 바꾸고 초반에는 나빠져도 가끔 받아들임 (담금질). 시드 고정이라 다시 실행해도 같은 결과. 못 찾은 것은 불가능의 증명이 아님
import { TASKS, REOPEN, COND } from './plan-data.mjs';
import { sim, md, k4t, k4c } from './plan.mjs';
const seed0 = +(process.argv[2] ?? 7), N = +(process.argv[3] ?? 600);
const IDS = [...TASKS, ...REOPEN, ...COND].map((t) => t.id), BASE = [...TASKS, ...REOPEN.filter((t) => t.base)].map((t) => t.id);
const TIE = { 'C-05a r2': 'C-05a' }, tie = (a) => { for (const [k, v] of Object.entries(TIE)) a[k] = a[v]; return a; };
const score = (a) => { const s = sim({ tester: a }); return [s.end * 1000 - k4c(s) * 100 + BASE.reduce((x, k) => x + s.rows[k].E, 0) / 10, s]; };
let seed = seed0; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const starts = [
  ['팀별 (22팀 = 1, 나머지 = 2)', Object.fromEntries(IDS.map((k) => [k, [...TASKS, ...REOPEN, ...COND].find((t) => t.id === k).team === 22 ? 1 : 2]))],
  ['번갈아', Object.fromEntries(IDS.map((k, i) => [k, (i % 2) + 1]))],
  ['모두 1', Object.fromEntries(IDS.map((k) => [k, 1]))],
];
let best = null;
for (const [name, a0] of starts) {
  let cur = tie({ ...a0 }), [cs] = score(cur), loc = cur, ls = cs;
  for (let n = 0; n < N; n++) {
    const x = { ...cur };
    for (let q = rnd() < 0.3 ? 2 : 1; q > 0; q--) { const k = BASE[Math.floor(rnd() * BASE.length)]; x[k] = 3 - x[k]; } tie(x);
    const [s] = score(x), heat = 80 * (1 - n / N) + 0.05;
    if (s <= cs || rnd() < Math.exp((cs - s) / heat)) { cur = x; cs = s; if (s < ls) { loc = x; ls = s; } }
  }
  const [, s] = score(loc);
  console.log(`출발 ${name}: 구현 종료 ${md(s.end)} | K4(a) ${k4t(s)} | 점수 ${ls.toFixed(1)}`);
  if (!best || ls < best[0]) best = [ls, loc, name];
}
// 조건부 작업 (C-11, C-12, C-19, C-21a, C-21b)과 일이 생길 때만 여는 재개 작업: 기본 일정에 없어 점수에 영향 0. 담당 = 같은 카드의 기본 작업 쪽, 없으면 1
const card = (k) => [...TASKS, ...REOPEN, ...COND].find((t) => t.id === k).card;
for (const k of IDS.filter((x) => !BASE.includes(x))) best[1][k] = best[1][[...BASE].find((b) => card(b) === card(k))] ?? 1;
const [, s] = score(best[1]);
console.log(`\n채택 = 출발 ${best[2]}: 구현 종료 ${md(s.end)} | K4(a) ${k4t(s)}`);
for (const n of [1, 2]) console.log(`시험 담당 ${n} | ${IDS.filter((k) => best[1][k] === n).join(', ')}`);
console.log('\nplan-data.mjs 의 TESTER 에 넣을 값');
console.log(JSON.stringify(Object.fromEntries(IDS.map((k) => [k, best[1][k]]))));
