// 미해결 목록과 착수 관문의 전수 대조 (문서용). 실행: node docs/71_build/calc/gate-check.mjs > docs/71_build/calc/gate-check-output.txt
// 실패 조건: 빠진 차단 항목, 영향 카드와 다른 행, 틀린 필요한 날, 5.1 에 없는 늦은 기한, 5.1 의 남는 행, 열린 질문의 주인 작업이나 날짜 빠짐. 실패가 있으면 종료 코드 1
// 선택 인자: --gate=<파일> (다른 관문 파일로 대조. 검사가 빠짐을 잡는지 볼 때 사용)
import { readFileSync } from 'node:fs';
import { TASKS, COND, REOPEN, QUESTIONS, CLOSED } from './plan-data.mjs';
import { PLAN, DAYS, at, md } from './plan.mjs';

const arg = process.argv.find((x) => x.startsWith('--gate='))?.slice(7);
const issues = readFileSync(new URL('../../70_prd_adr/open-issues.md', import.meta.url), 'utf8');
const gate = readFileSync(arg ?? new URL('../03_start-gate.md', import.meta.url), 'utf8');
const cells = (l) => l.trim().replace(/^\||\|$/g, '').split(' | ').map((x) => x.replace(/^\|?\s*|\s*\|?$/g, ''));
const part = (head) => { const a = gate.indexOf('\n' + head); if (a < 0) return ''; const b = gate.slice(a + 5).search(/\n#{2,3} /); return b < 0 ? gate.slice(a) : gate.slice(a, a + 5 + b); };
const table = (text) => text.split('\n').filter((l) => /^\|/.test(l) && !/^\|[-: |]+\|$/.test(l)).slice(1).map(cells);
const ids = (s) => [...new Set(s.match(/\b(?:OI|DX)-\d+\b/g) ?? [])];
const bad = [], check = (n, l) => { console.log(`${n} | ${l.length ? `실패 ${l.length}건` : '통과'}${l.length ? ' | ' + l.join(' / ') : ''}`); if (l.length) bad.push(n); };

// 미해결 목록: OI = [번호, 내용, 출처, 담당과 기한, 영향, 기본 처리, 등급], DX = [번호, 주제, A, B, 적용할 값, 담당과 기한, 막는 대상]
const rows = issues.split('\n').filter((l) => /^\| (OI|DX)-\d+ \|/.test(l)).map(cells);
const seen = new Map();
for (const r of rows) if (!seen.has(r[0]) && r.length === 7) seen.set(r[0], r[0][0] === 'O' ? { who: r[3], hits: r[4], def: r[5], grade: r[6] } : { who: r[5], hits: r[6], def: r[4], grade: /^해소/.test(r[4]) ? '해소' : 'DX' });
// 카드 번호: "C-01~C-17" 같은 범위도 펼침
const cards = (s) => { const out = new Set(); for (const m of s.matchAll(/C-(\d\d)(?:\s*~\s*C-(\d\d))?/g)) for (let i = +m[1]; i <= +(m[2] ?? m[1]); i++) out.add('C-' + String(i).padStart(2, '0')); return out; };
const all = [...TASKS, ...COND, ...REOPEN], cardOf = (id) => all.find((t) => t.id === id)?.card;

const ch4 = table(part('## 4. ')), ch5 = table(part('## 5. ')), early = table(part('### 5.1')), out = table(part('### 5.2'));
const in4 = new Set(ids(part('## 4. '))), in5 = new Map(), outIds = new Set(out.flatMap((r) => ids(r[0])));
for (const r of ch5) for (const k of ids(r[2])) in5.set(k, [...(in5.get(k) ?? []), r]);
const tasksOf = (cell) => all.map((t) => t.id).sort((a, b) => b.length - a.length).reduce((a, id) => (a.s.split(/,\s*/).includes(id) ? { s: a.s, l: [...a.l, id] } : a), { s: cell, l: [] }).l;

console.log('[1] 미해결 목록의 등급별 수');
const count = {}; for (const v of seen.values()) count[v.grade] = (count[v.grade] ?? 0) + 1;
for (const [k, n] of Object.entries(count)) console.log(`${k} | ${n}`);
const CARD = /C-\d\d/, want = (g) => [...seen].filter(([, v]) => v.grade === g && (g === '착수 차단' || CARD.test(v.hits))).map(([k]) => k);

console.log('\n[2] 관문 4, 5장과 대조: 항목마다 행이 있거나 5.2 에 제외 이유가 있어야 통과');
const start = want('착수 차단'), freeze = want('동결 차단'), submit = want('제출 차단'), dx = want('DX');
for (const [n, l] of [['착수 차단', start], ['카드를 막는 동결 차단', freeze], ['카드를 막는 제출 차단', submit], ['카드를 막는 열린 DX', dx]]) {
  console.log(`${n} ${l.length}건 | 4장 ${l.filter((k) => in4.has(k)).length} | 5장 ${l.filter((k) => in5.has(k)).length} | 5.2 제외 ${l.filter((k) => outIds.has(k)).length}`);
  check(`${n} 중 빠짐`, l.filter((k) => !in4.has(k) && !in5.has(k) && !outIds.has(k)));
}
check('5.2 의 제외 이유가 빈칸', out.filter((r) => !r[1] || r[1].length < 5).map((r) => r[0]));
check('관문에만 있고 미해결 목록에 없는 번호', [...in4, ...in5.keys(), ...outIds].filter((k) => !seen.has(k)));

console.log('\n[3] 영향 카드마다 5장에 행이 있는지 (동결 차단)');
check('영향 카드의 행이 빠짐', freeze.filter((k) => in5.has(k)).flatMap((k) => {
  const have = new Set(in5.get(k).flatMap((r) => tasksOf(r[0]).map(cardOf))), text = out.filter((r) => ids(r[0]).includes(k)).map((r) => r[1]).join(' ');
  return [...cards(seen.get(k).hits)].filter((c) => !have.has(c) && !text.includes(c)).map((c) => `${k} 의 ${c}`);
}));

console.log('\n[4] 필요한 날 = 시험 시작의 전 작업일 (시험을 쓰지 않는 작업과 "구현 전" 행 = 구현 시작의 전 작업일)');
const before = (n) => (n > 0 ? DAYS[n - 1] : '2027-01-29'), wrong = [], needOf = new Map(), skip = [];
for (const r of ch5) {
  const t = tasksOf(r[0]).filter((x) => PLAN.rows[x]), day = r[1].match(/2027-\d\d-\d\d/)?.[0];
  if (!t.length) { skip.push(r[0]); continue; }
  if (/마감/.test(r[1])) { skip.push(`${r[0]} (마감일 행)`); continue; }
  const impl = /구현 전/.test(r[1]), calc = before(Math.min(...t.map((x) => (impl ? null : PLAN.rows[x].T) ?? PLAN.rows[x].D)));
  if (day !== calc) wrong.push(`${r[0]}: 적힌 날 ${day}, 계산 ${calc}`);
  if (!impl) for (const k of ids(r[2])) if (!needOf.has(k) || calc < needOf.get(k)[0]) needOf.set(k, [calc, r[0]]);
}
check('필요한 날이 계산과 다름', wrong);
console.log('계산하지 않은 행 | ' + skip.join(' / '));

console.log('\n[5] 미해결 목록의 답 기한 (적힌 날짜 중 가장 이른 날)이 필요한 날보다 늦은 항목: 번호 | 답 기한 | 필요한 날 | 작업');
const late = [];
for (const [k, [need, task]] of [...needOf].sort()) {
  const v = seen.get(k), due = v && v.grade !== '해소' && v.who.match(/20\d\d-\d\d-\d\d/g)?.sort()[0];
  if (due && due > need) { late.push([k, due, need]); console.log([k, due, need, task].join(' | ')); }
}
check('늦은 기한인데 5.1 에 없음', late.filter(([k]) => !early.some((r) => ids(r[0]).includes(k))).map((x) => x[0]));
check('5.1 의 날짜가 다르거나 남는 행', early.filter((r) => !late.some(([k, due, need]) => ids(r[0]).includes(k) && r[1].includes(due) && r[2].includes(need))).map((r) => r[0]));
console.log('\n[6] 열린 질문: 답이 바꿀 파일의 주인 작업과 그 답을 쓰는 작업마다 관문 행, 필요한 날, 선행, 명세의 막는 작업, 요청의 날짜를 대조');
console.log('질문 | 바뀔 파일 | 주인 작업 | 쓰는 작업 | 가장 이른 필요한 날');
const spec = readFileSync(new URL('../02_interface-spec.md', import.meta.url), 'utf8').split('\n### 5.2 ')[1].split('\n### 5.3 ')[0], board = readFileSync(new URL('../01_task-board.md', import.meta.url), 'utf8');
const has = (text, q) => new RegExp(q + '(?!\\d)').test(text), noRow = [], noPre = [], noSpec = [], noAsk = [];
const open = [...spec.matchAll(/^\| (Q\d+) \|[^\n]*\*\*열림\*\*/gm)].map((m) => m[1]);
for (const [q, v] of Object.entries(QUESTIONS)) {
  const owner = TASKS.filter((t) => v.files.some((f) => t.files.includes(f))).map((t) => t.id), need = [...new Set([...owner, ...v.use])];
  if (!owner.length) noRow.push(`${q}: 파일의 주인 작업 없음`);
  const days = need.map((id) => [id, before(PLAN.rows[id].T ?? PLAN.rows[id].D)]), first = days.map((x) => x[1]).sort()[0];
  console.log([q, v.files.join(', '), owner.join(', '), v.use.join(', ') || '-', first].join(' | '));
  for (const [id, day] of days) {
    const r = ch5.filter((x) => tasksOf(x[0]).includes(id) && /열림/.test(x[2]) && has(x[2], q));
    if (!r.length) noRow.push(`${q} 의 ${id}: 관문에 행 없음 (필요한 날 ${day})`);
    // 두 작업을 묶은 행은 더 이른 쪽의 날 (관문 5장의 규칙)
    else if (!r.some((x) => x[1].includes(days.filter(([k]) => tasksOf(x[0]).includes(k)).map((y) => y[1]).sort()[0]) && /시작 불가/.test(x[3]))) noRow.push(`${q} 의 ${id}: 날짜나 "시작 불가"가 다름 (필요한 날 ${day})`);
    if (!TASKS.find((t) => t.id === id).ext.some((e) => /열린 질문/.test(e) && has(e, q))) noPre.push(`${id} ← ${q}`);
  }
  const line = cells(spec.split('\n').find((l) => l.startsWith(`| ${q} |`)) ?? ''), block = (line.at(-1) ?? '').split(/,\s*/);
  if ([...need].sort().join() !== [...block].sort().join()) noSpec.push(`${q}: 명세 ${block.join(', ')} / 계산 ${need.join(', ')}`);
  const ask = cells(board.split('\n').find((l) => l.startsWith(`| ${v.br} |`)) ?? '')[3] ?? '';
  if (!ask.split('<br>').some((x) => has(x, q) && x.includes(first))) noAsk.push(`${v.br} 의 필요한 날에 "${q} = ${first}" 없음`);
}
check('열린 질문의 행이나 날짜가 관문에 없음', noRow);
// 닫힌 질문 (CLOSED)이 관문 5장의 열림 행, 작업의 선행, 명세 5.2 의 열림에 남으면 실패: 답이 왔는데도 작업을 막는 경우
check('닫힌 질문이 아직 작업을 막음', Object.keys(CLOSED).flatMap((q) => [...ch5.filter((x) => /열림/.test(x[2]) && has(x[2], q)).map((x) => `관문 5장 ${x[0]} ← ${q}`), ...[...TASKS, ...COND].filter((t) => t.ext.some((e) => /열린 질문/.test(e) && has(e, q))).map((t) => `선행 ${t.id} ← ${q}`), ...(open.includes(q) ? [`명세 5.2 ${q}`] : [])]));
check('열린 질문이 배정표의 선행에 없음', noPre);
check('명세 5.2 의 막는 작업과 다름', noSpec);
check('변경 요청의 필요한 날과 다름', noAsk);
check('명세 5.2 의 열림과 질문 자료가 다름', [...open.filter((q) => !QUESTIONS[q]), ...Object.keys(QUESTIONS).filter((q) => !open.includes(q))]);
console.log(`\n결과: 실패한 검사 ${bad.length}건${bad.length ? ': ' + bad.join(' / ') : ''}`);
process.exitCode = bad.length ? 1 : 0;
