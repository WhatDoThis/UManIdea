// 배정표의 표를 계산 자료에서 채움. 실행: node docs/71_build/calc/render-board.mjs
// 01_task-board.md 의 <!-- 표:이름 --> 와 <!-- 끝 --> 사이만 바꿈
import { readFileSync, writeFileSync } from 'node:fs';
import { TASKS, COND, REOPEN, STATUS, BUNDLES } from './plan-data.mjs';
import { PLAN, NOW, hours, md, slack, alone, inProgress, cutLate } from './plan.mjs';

const F = new URL('../01_task-board.md', import.meta.url), by = Object.fromEntries([...TASKS, ...COND].map((t) => [t.id, t]));
const br = (a) => a.join('<br>'), code = (a) => br(a.map((x) => '`' + x + '`')), f1 = (x) => x.toFixed(1);
const table = (h, rows) => [`| ${h.join(' | ')} |`, `|${h.map(() => '---').join('|')}|`, ...rows.map((r) => `| ${r.join(' | ')} |`)].join('\n');
const teamOf = (t) => `${t.team}팀` + (t.team === 25 || t.team === 8 ? ' (예외)' : '');

// 이어지는 번호는 범위로 줄임: R1, R2, R3 → R1~R3
export const short = (tests) => {
  const out = []; let run = null;
  const flush = () => { if (run) out.push(run.b === run.a ? run.p + run.a : run.b === run.a + 1 ? `${run.p}${run.a}, ${run.p}${run.b}` : `${run.p}${run.a}~${run.p.replace(/^(팩|점검|시험|병합) /, '')}${run.b}`); run = null; };
  for (const x of tests) {
    const m = x.match(/^(.*?)(\d+)$/);
    if (m && run && run.p === m[1] && +m[2] === run.b + 1) { run.b++; continue; }
    flush(); if (m) run = { p: m[1], a: +m[2], b: +m[2] }; else out.push(x);
  }
  flush(); return out.join(', ');
};
const six = (ids) => table(['작업 ID', '완료 기준', '소유 파일', '선행', '담당 팀', '상태'], ids.map((k) => { const t = by[k]; return [`**${k}**<br>${t.title}`, t.done, code(t.files), br([...t.pre, ...t.ext]) || '-', teamOf(t), STATUS[k]?.state ?? '대기']; }));
const sum = (t) => { const h = hours(t); return [h.T, h.D, h.R + h.R2, h.F, h.I]; }, add = (v) => v.reduce((a, b) => a + b, 0);
const T = {};
BUNDLES.forEach(([n, ids]) => { T[n] = six(ids); });
T['조건부'] = six(COND.map((t) => t.id));
T['묶음'] = table(['구간', '작업', '구현 기간', '단독인 이유'], BUNDLES.map(([n, ids, why]) => [n, ids.join(', '), `${md(Math.min(...ids.map((k) => PLAN.rows[k].D)))} ~ ${md(Math.max(...ids.map((k) => PLAN.rows[k].E)))}`, why ?? '-']));
T['시험'] = table(['작업', '먼저 쓸 시험', '시험 파일과 자료 (25팀 작성, 이 작업만 소유)', '명령 이름'], [...TASKS, ...COND].map((t) => [t.id, short(t.tests), t.tfiles.length ? code(t.tfiles) : '소유 파일과 같음', `시험(${t.cmd === '**' ? '전체' : t.cmd})`]));
T['요구'] = table(['요구', '작업'], [...new Set([...TASKS, ...COND].flatMap((t) => t.req))].sort((a, b) => { const o = ['FR', 'NFR', 'CON', 'EXP', 'GATE'], g = (x) => o.indexOf(x.split('-')[0]); return g(a) - g(b) || a.localeCompare(b); }).map((r) => [r, [...TASKS, ...COND].filter((t) => t.req.includes(r)).map((t) => t.id).join(', ')]));
const S = [0, 0, 0, 0, 0, 0];
const rows = [...TASKS, ...REOPEN.filter((t) => t.base)].map((t) => {
  const h = hours(t), v = [h.T, h.D, h.R + h.R2, h.F, h.I], x = PLAN.rows[t.id]; v.push(v.reduce((a, b) => a + b)); v.forEach((y, i) => (S[i] += y));
  return [t.id, ...v.map(f1), x.T === null ? '-' : md(x.T), md(x.D), md(x.E), slack(t.id)];
});
T['날짜'] = table(['작업', '시험 h', '구현 h', '리뷰 h', '수정 h', '통합 h', '합 h', '시험 시작', '구현 시작', '종료', '여유일'], [...rows, ['**합계**', ...S.map(f1), '-', '-', '-', '-']]);

T['재개'] = table(['재개와 담당 팀', '할 일과 파일', '여는 때', '새 시험 (폴더와 내용)', '재실행만', '합 h', '날짜'], REOPEN.map((t) => [`**${t.id}** (${t.team}팀)<br>${t.title}`, t.what, t.when, [code(t.tfiles), t.fresh].filter(Boolean).join('<br>'), short(t.tests), f1(add(sum(t))), t.base ? `${md(PLAN.rows[t.id].T ?? PLAN.rows[t.id].D)} ~ ${md(PLAN.rows[t.id].E)}` : '일이 생길 때만']));
// 직접 선행을 거꾸로 모은 표: 한 작업이 끝나면 무엇이 열리는지
const after = (k, l) => l.filter((t) => t.pre.includes(k)).map((t) => t.id).join(', ') || '-', BASE = [...TASKS, ...REOPEN.filter((t) => t.base)];
T['뒤 작업'] = table(['끝난 작업', '기본 일정의 뒤 작업', '조건이 있을 때만'], BASE.map((t) => [t.id, [after(t.id, BASE), ['C-14', 'C-15'].includes(t.id) && 'O-07'].filter(Boolean).join(', '), after(t.id, [...COND, ...REOPEN.filter((x) => !x.base)])]));
const DAYS = { 'C-11': ['C-11'], 'C-12': ['C-12'], 'C-19': ['C-19'], 'C-21a': ['C-21a'], 'C-21b': ['C-21a', 'C-21b'] };
T['조건부 시간'] = table(['작업', '시험 h', '구현 h', '리뷰 h', '수정 h', '통합 h', '합 h', '끝나는 날'], COND.map((t) => { const v = sum(t), n = alone(DAYS[t.id]); return [t.id, ...v.map(f1), f1(add(v)), `조건 성립일의 다음 작업일부터 ${n}작업일` + (t.id === 'C-21b' ? ' (C-21a 포함)' : t.id === 'C-19' ? ' (C-12 뒤)' : '')]; }));
const real = Object.entries(STATUS).filter(([, v]) => v.h);
T['실측'] = table(['작업', '상태', '실측 h (시험, 구현, 리뷰, 수정)', '예상 h (같은 순서)', '실제 종료', '보고용 지연 작업일'], real.length ? real.map(([k, v]) => { const t = [...TASKS, ...COND, ...REOPEN].find((x) => x.id === k); return [k, v.state, ['T', 'D', 'R', 'F'].map((x) => v.h[x] ?? '-').join(', '), sum(t).slice(0, 4).map(f1).join(', '), v.end ?? '-', NOW.rows[k] && PLAN.rows[k] ? Math.max(0, NOW.rows[k].E - PLAN.rows[k].E) : '-']; }) : [['없음 (착수 전)', '-', '-', '-', '-', '-']]);

T['진행 중 지연'] = table(['늦은 작업', '안 날', '7.1 의 여유일', '다시 계산한 종료', '축소용 [제안]'], BASE.map(({ id }) => { const s = inProgress(id), e = md(s.end); return [id, md(PLAN.rows[id].E), slack(id), s.end > PLAN.end ? `**${e}**` : e, cutLate(s)]; }));
let doc = readFileSync(F, 'utf8'), n = 0;
// 4.2 의 표들을 작업별로 다시 모음. 4.2 가 정본이고 이 표는 사본
{
  const ids = [...TASKS, ...REOPEN, ...COND].map((t) => t.id), got = {}, odd = [];
  for (const line of doc.slice(doc.indexOf('### 4.2 '), doc.indexOf('작업별로 모은 몫 (')).split(/\r?\n/)) {
    const c = line.split(' | ').map((x) => x.replace(/^\| | \|$/g, '').trim()); if (!line.startsWith('| ') || c[0] === '시험') continue;
    for (const p of c[1].split('<br>')) { const i = p.indexOf(' = '), who = p.slice(0, i).split(', '); if (who.every((w) => ids.includes(w))) who.forEach((w) => ((got[w] ??= new Map()).set(c[0], [...(got[w].get(c[0]) ?? []), p.slice(i + 3)]))); else odd.push(p); }
  }
  T['작업별 몫'] = table(['작업', '시험마다 확인할 것'], ids.filter((k) => got[k]).map((k) => [k, br([...got[k]].map(([t, v]) => `**${t}**: ${v.map((x, i) => (v.length > 1 ? `(${i + 1}) ` : '') + x).join('; ')}`))]));
  console.log(`작업별 몫: 작업 ${Object.keys(got).length}개, 작업 ID 로 읽지 못한 칸 ${odd.length}개 ${odd.join(' ; ')}`);
}
doc = doc.replace(/<!-- 표:(.*?) -->[\s\S]*?<!-- 끝 -->/g, (_, k) => { if (!T[k]) throw new Error('표 없음: ' + k); n++; return `<!-- 표:${k} -->\n\n${T[k]}\n\n<!-- 끝 -->`; });
writeFileSync(F, doc);
const miss = Object.keys(T).filter((k) => !doc.includes(`<!-- 표:${k} -->`));
console.log(`표 ${n}개 채움, 문서에 자리가 없는 표: ${miss.join(', ') || '없음'}`);
