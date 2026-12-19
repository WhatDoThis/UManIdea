// 21팀 작업 순서 찾기 (문서용). 실행: node docs/71_build/calc/order-search.mjs <시드> <횟수> <목표> [now]   예: 11 4000 all
// 목표 all = 기본과 여러 경우를 함께 봄. 목표 base = 기본 경우의 C-14 와 C-15 종료만 앞당김 (더 이른 구현 종료가 있는지 확인). 목표 13d = 13d 의 종료만 앞당김 (검사일 전에 끝나는 순서가 있는지 확인)
// 선행, 시간, 인원은 그대로 두고 자리를 다툴 때의 순서만 바꿈. 시드 고정 난수라 다시 실행해도 같은 결과
// 방법: 순서를 조금씩 바꾸고, 초반에는 나빠져도 가끔 받아들임 (담금질). 못 찾은 것은 불가능의 증명이 아님
import { TASKS, REOPEN, ORDER, ORDER_R3, ORDER_R2, ORDER_ALT } from './plan-data.mjs';
import { sim, md, k4t } from './plan.mjs';
const seed0 = +(process.argv[2] ?? 11), N = +(process.argv[3] ?? 4000), goal = process.argv[4] ?? 'all';
const C13 = ['13a', '13b1', '13b2', '13b3', '13c1', '13c2'];
const CASES = [['기본', {}], ['승인 02-18, C-11 과 O-08 포함', { c11: true }], ['최종 기호 교체', { extra: ['C-05b r2'] }], ['문제 판 교체', { extra: ['C-03 r2', 'C-04a r2', 'C-16 r2'] }]];
// 점수 (작을수록 좋음): 구현 종료일 → 13d → C-20 → 13a, C-09 → 전체 종료일 합
const one = (s) => { const e = (k) => s.rows[k].E; return s.end * 100 + e('13d') * 60 + e('C-20') * 10 + e('13a') * 8 + e('C-09') * 4 + TASKS.reduce((a, t) => a + e(t.id), 0) * 0.3; };
const score = goal === '13d'
  ? (o) => { const s = sim({ order: o, goal: '13d' }); return s.rows['13d'].E * 1000 + s.rows['13d'].D * 300 + C13.reduce((a, k) => a + s.rows[k].tickE / 8, 0); }
  : goal === 'base' ? (o) => { const s = sim({ order: o, goal: 'O-07' }); return s.end * 1000 + (s.rows['C-14'].tickE + s.rows['C-15'].tickE + s.rows['C-20'].tickE + s.rows['13d'].tickE) / 4; }
  : (o) => CASES.reduce((a, [, c], i) => a + (i ? sim({ order: o, ...c }).end * 60 : one(sim({ order: o }))), 0);
let seed = seed0; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const from = process.argv[5] === 'now' ? ORDER : [ORDER_R3, ORDER_R2, ORDER_ALT][seed0 % 3]; // 넷째 인자 now = 지금 채택한 순서에서 출발
let cur = [...from, ...[...TASKS, ...REOPEN].map((t) => t.id).concat('O-08').filter((k) => !from.includes(k))], cs = score(cur), best = cur, bs = cs;
for (let n = 0; n < N; n++) {
  const x = [...cur];
  for (let q = rnd() < 0.3 ? 2 : 1; q > 0; q--) { const [k] = x.splice(Math.floor(rnd() * x.length), 1); x.splice(Math.floor(rnd() * (x.length + 1)), 0, k); }
  const s = score(x), heat = (goal === 'all' ? 20 : 60) * (1 - n / N) + 0.05;
  if (s <= cs || rnd() < Math.exp((cs - s) / heat)) { cur = x; cs = s; if (s < bs) { best = x; bs = s; } }
}
console.log(`목표 ${goal}, 시드 ${seed0}, ${N}회: 점수 ${bs.toFixed(1)}`);
for (const [n, c] of CASES) { const s = sim({ order: best, ...c }), e = (k) => md(s.rows[k].E); console.log(`  ${n} | 구현 종료 ${md(s.end)} | K4(a) ${k4t(s)} | 13a ${e('13a')}, 13d ${e('13d')}, C-20 ${e('C-20')}, C-15 ${e('C-15')}, C-14 ${e('C-14')}, C-16 ${e('C-16')}`); }
console.log('  ' + JSON.stringify(best));
