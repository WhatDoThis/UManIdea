#!/usr/bin/env node
// 하네스 점검기 — 팀 × 하네스 8종 점수 계산 (인사팀 전용)
// 사용: node .claude/skills/hr-harness-management/scripts/harness-audit.js [--json <저장 경로>]
// 출력: 마크다운 표(팀별 점수, 실행 지표, 최저 항목). 점수는 파일 증거만 사용, 네트워크 없음
// 산식: 항목 점수 = 5 × (통과 가중치 합 ÷ 해당 가중치 합), 팀 점수 = 100 × (항목 점수 합 ÷ (5 × 해당 항목 수))
//       미가동(standby) 팀은 실행 증거 점검(run)을 계산에서 제외
// 품질 지표 4종(총점과 별도, 변경안 2026-12-24_001): 1회차 통과율, 재작업 회차, 오차단률, 14일 미사용 에이전트·스킬
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..', '..', '..');
const C = p => path.join(ROOT, p);
const exists = p => { try { fs.accessSync(C(p)); return true; } catch { return false; } };
const read = p => { try { return fs.readFileSync(C(p), 'utf8'); } catch { return ''; } };
const ls = p => { try { return fs.readdirSync(C(p)); } catch { return []; } };

const reg = JSON.parse(read('.claude/teams.json'));
const claudeMd = read('CLAUDE.md');
const progress = read('docs/00_foundation/PROGRESS.md');
const baseline = read('.claude/rules/company-harness-baseline.md');
const settings = read('.claude/settings.json');
const isGit = exists('.git');
const agentFm = n => { const t = read(`.claude/agents/${n}.md`); const m = t.match(/^---\r?\n([\s\S]*?)\r?\n---/); return t ? (m ? m[1] : '') : null; };
const baseHas = n => new RegExp(`^${n}\\) `, 'm').test(baseline);

function auditTeam(t) {
  const rules = read(`.claude/rules/${t.rules}`);
  const live = t.status === 'active';
  const docFolders = t.folders.filter(f => f.startsWith('docs/'));
  const anyFile = names => docFolders.some(f => names.some(n => exists(`${f}/${n}`)));
  const memoText = docFolders.map(f => read(`${f}/_summary.md`) + read(`${f}/_progress.md`)).join('\n');
  const rounds = t.review.reduce((s, r) => s + ls(`docs/90_review/${r}`).filter(x => /^round-\d+\.md$/.test(x)).length, 0);
  const reviewed = t.selfReview ? ls('docs/90_review').length > 0 : rounds > 0;
  const all = [...new Set([...t.makers, ...t.checkers])];
  const fms = all.map(agentFm);
  const limited = fms.filter(f => f !== null && /^(tools|disallowedTools):/m.test(f)).length;
  const skillOk = t.skills.map(s => read(`.claude/skills/${s}/SKILL.md`));
  // [항목, 점검명, 가중치, 통과, 실행 증거 여부]
  const checks = [
    [1, '팀 규칙 파일과 적용 경로', 2, !!rules && /^paths:/m.test(rules), false],
    [1, 'CLAUDE.md 폴더 표에 등재', 1, t.folders.some(f => claudeMd.includes(f)), false],
    [1, '상황판에 팀 상태 등재', 2, progress.includes(t.name), false],
    [2, '배정 스킬 전부 존재', 3, skillOk.every(Boolean), false],
    [2, '스킬 본문 500줄 미만과 설명', 2, skillOk.every(s => s && s.split('\n').length < 500 && /^description:/m.test(s)), false],
    [3, '요약 또는 진행 기록 파일', 3, anyFile(['_summary.md', '_progress.md']) || (t.selfReview && reviewed), true],
    [3, '다음 입력 또는 남은 일 기재', 2, /다음|남은 일|미해결/.test(memoText) || (t.selfReview && reviewed), true],
    [4, '배정 에이전트 전부 존재', 2, fms.every(f => f !== null), false],
    [4, '제작자와 검토자 분리', 2, t.checkers.length > 0 && t.checkers.some(c => !t.makers.includes(c)), false],
    [4, '직렬 병렬 방식 명시', 1, !!t.mode && /병렬|직렬|단독/.test(rules + t.mode), false],
    [5, '규칙에 체크리스트 또는 테스트 요구', 1, /체크리스트|테스트 먼저|시험|채점/.test(rules), false],
    [5, '체크리스트 파일', 2, anyFile(['_checklist.md', '_adoption-checklist.md']) || (t.selfReview && ls('docs/90_review').some(d => exists(`docs/90_review/${d}/validity-checklist.md`))), true],
    [5, '점수표 파일', 2, anyFile(['_scorecard.md', '_adoption.md']) || (t.selfReview && reviewed), true],
    [6, 'git 저장소(체크포인트 가능)', 3, isGit, false],
    [6, '체크포인트 규칙', 2, baseHas(6) || /체크포인트/.test(rules), false],
    [7, '에이전트 도구 제한 비율 50% 이상', 2, all.length > 0 && limited / all.length >= 0.5, false],
    [7, '보호 훅 등록', 2, settings.includes('protect-guard.js'), false],
    [7, '보안 규칙 명시', 1, /## 4\. 보안/.test(claudeMd), false],
    [8, '결재 경로 명시', 2, /^- (품질과 )?결재:/m.test(rules) || /검수자 5인/.test(rules), false],
    [8, '검수 회차 기록', 2, reviewed, true],
    [8, '상황판에 결재 상태', 1, /H1/.test(progress) && /H2/.test(progress), false]
  ];
  const items = {};
  const failed = [];
  for (const [id, name, w, ok, run] of checks) {
    if (run && !live) continue;
    const it = items[id] || (items[id] = { got: 0, max: 0 });
    it.max += w; if (ok) it.got += w; else failed.push(`${id}:${name}`);
  }
  const scores = {};
  let sum = 0, n = 0;
  for (const h of reg.harnessItems) {
    const it = items[h.id];
    if (!it || !it.max) { scores[h.id] = null; continue; }
    scores[h.id] = Math.round(50 * it.got / it.max) / 10; sum += scores[h.id]; n++;
  }
  return { id: t.id, name: t.name, phase: t.phase, status: t.status, scores, total: n ? Math.round(1000 * sum / (5 * n)) / 10 : null, rounds, failed };
}

// 실행 지표
const logLines = p => read(p).split(/\r?\n/).filter(Boolean);
const blocks = logLines('.claude/hooks/read-guard.log').map(l => (l.split('\t')[3] || '').replace(/\\/g, '/'));
const acts = logLines('.claude/hooks/logs/activity.jsonl').map(l => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
const guard = logLines('.claude/hooks/logs/protect-guard.log').length;
const relOf = file => path.relative(ROOT, String(file || '')).replace(/\\/g, '/');
const inFolder = (file, t) => { const r = relOf(file); return t.folders.some(f => r === f || r.startsWith(f + '/') || (/\/main$/.test(f) && r.startsWith(f))); };

const teams = reg.teams.filter(t => t.status !== 'retired');
const res = teams.map(t => Object.assign(auditTeam(t), {
  readBlocks: blocks.filter(b => inFolder(b, t)).length,
  writes: acts.filter(a => a.kind === 'write' && (a.team ? a.team === t.id : inFolder(a.file, t))).length
}));
const dispatch = {};
for (const a of acts) if (a.kind === 'dispatch') dispatch[a.agent] = (dispatch[a.agent] || 0) + 1;
// 한계: 에이전트 호출은 팀 식별자가 없어 에이전트 종류별로만 집계 (team-lead, team-member 는 여러 팀 공용)

const itemAvg = reg.harnessItems.map(h => {
  const v = res.map(r => r.scores[h.id]).filter(x => x !== null);
  return { id: h.id, name: h.name, tier: h.tier, avg: v.length ? Math.round(10 * v.reduce((a, b) => a + b, 0) / v.length) / 10 : null };
});
const fmt = v => v === null ? '제외' : v.toFixed(1);
const out = [];
out.push(`점검일: ${new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10)} / 팀 ${res.length}개 / git 저장소: ${isGit ? '있음' : '없음'}`);
out.push('');
out.push('| 팀 | 단계 | 상태 | ' + reg.harnessItems.map(h => `${h.id} ${h.name}`).join(' | ') + ' | 총점(100) | 검수 회차 | 읽기 차단 | 쓰기 기록 |');
out.push('|---|---|---|' + reg.harnessItems.map(() => '---:').join('|') + '|---:|---:|---:|---:|');
for (const r of res) out.push(`| ${r.id} ${r.name} | ${r.phase} | ${r.status} | ` + reg.harnessItems.map(h => fmt(r.scores[h.id])).join(' | ') + ` | ${fmt(r.total)} | ${r.rounds} | ${r.readBlocks} | ${r.writes} |`);
out.push('');
out.push('| 항목 | 등급 | 전사 평균(5) |');
out.push('|---|---|---:|');
for (const a of itemAvg) out.push(`| ${a.id} ${a.name} | ${a.tier} | ${fmt(a.avg)} |`);
out.push('');
const fc = {};
for (const r of res) for (const f of r.failed) fc[f] = (fc[f] || 0) + 1;
out.push('| 미통과 점검 | 해당 팀 수 |');
out.push('|---|---:|');
for (const [k, v] of Object.entries(fc).sort((a, b) => b[1] - a[1])) out.push(`| ${k} | ${v} |`);
out.push('');
out.push(`실행 지표: 읽기 차단 ${blocks.length}건 / 보호 차단 ${guard}건 / 활동 기록 ${acts.length}건 / 에이전트 호출 ${JSON.stringify(dispatch)}`);
// 품질 지표 (총점과 별도로 계산, 총점에 넣지 않음)
const DAY = 864e5, now = Date.now(), WINDOW = 14;
const roundsOf = d => ls(`docs/90_review/${d}`).filter(x => /^round-\d+\.md$/.test(x)).length;
const qTeams = res.map(r => {
  const t = teams.find(x => x.id === r.id);
  const dirs = t.review.map(d => ({ dir: d, rounds: roundsOf(d) })).filter(x => x.rounds > 0);
  return { id: r.id, name: r.name, reviewed: dirs.length, firstPass: dirs.filter(x => x.rounds === 1).length, rework: dirs.reduce((s, x) => s + x.rounds - 1, 0) };
});
const allDirs = ls('docs/90_review').map(d => roundsOf(d)).filter(n => n > 0);
const firstPassRate = allDirs.length ? Math.round(1000 * allDirs.filter(n => n === 1).length / allDirs.length) / 10 : null;
// 오차단률: 이의 기록(docs/05_hr/guard-disputes.tsv)에서 판정이 '오차단' 인 건 ÷ 이의 추적 시작(식별자가 붙은 기록) 이후 차단 건
const guardRows = logLines('.claude/hooks/logs/protect-guard.log').map(l => l.split('\t'));
const trackedBlocks = guardRows.filter(c => c[4]).length;
const disputes = read('docs/05_hr/guard-disputes.tsv').split(/\r?\n/).slice(1).filter(Boolean).map(l => l.split('\t'));
const falseBlocks = disputes.filter(c => (c[4] || '').trim() === '오차단').length;
const falseRate = trackedBlocks ? Math.round(1000 * falseBlocks / trackedBlocks) / 10 : null;
// 14일 미사용: 기록 기간이 14일을 넘을 때만 판정 (스킬 기록은 2026-12-24 부터)
const recent = acts.filter(a => now - Date.parse(a.t) <= WINDOW * DAY);
const since = kind => { const v = acts.filter(a => a.kind === kind).map(a => Date.parse(a.t)); return v.length ? Math.min(...v) : null; };
const agentNames = ls('.claude/agents').filter(x => x.endsWith('.md')).map(x => x.slice(0, -3));
const usedAgents = new Set(recent.filter(a => a.kind === 'dispatch' || a.kind === 'stop').map(a => a.agent));
const liveAgents = new Set(teams.filter(t => t.status === 'active').flatMap(t => [...t.makers, ...t.checkers]));
const aSince = since('dispatch');
const unusedAgents = aSince && now - aSince >= WINDOW * DAY ? agentNames.filter(n => !usedAgents.has(n)) : null;
const skillNames = ls('.claude/skills').filter(x => exists(`.claude/skills/${x}/SKILL.md`));
const usedSkills = new Set(recent.filter(a => a.kind === 'skill').map(a => String(a.skill).split(':').pop()));
const sSince = since('skill');
const unusedSkills = sSince && now - sSince >= WINDOW * DAY ? skillNames.filter(n => !usedSkills.has(n)) : null;
const day = v => v ? new Date(v).toISOString().slice(0, 10) : '기록 없음';
const quality = { firstPassRate, reviewDirs: allDirs.length, falseBlocks, disputes: disputes.length, trackedBlocks, falseRate,
  unusedAgents, unusedAgentsLive: unusedAgents && unusedAgents.filter(n => liveAgents.has(n)), agentSince: day(aSince),
  unusedSkills, skillSince: day(sSince), teams: qTeams };
out.push('');
out.push('품질 지표 (총점과 별도, 총점에 넣지 않음)');
out.push('');
out.push('| 팀 | 검수 대상 | 1회차 통과 | 재작업 회차 |');
out.push('|---|---:|---:|---:|');
for (const q of qTeams) if (q.reviewed) out.push(`| ${q.id} ${q.name} | ${q.reviewed} | ${q.firstPass} | ${q.rework} |`);
out.push('');
const list = (v, from) => v === null ? `판정 전 (기록 시작 ${from}, ${WINDOW}일 경과 후 판정)` : `${v.length}개${v.length ? ' (' + v.join(', ') + ')' : ''}`;
out.push(`- 1회차 통과율: ${firstPassRate === null ? '검수 기록 없음' : firstPassRate + '%'} (검수 폴더 ${allDirs.length}개, 1회차만 있는 폴더를 통과로 셈)`);
out.push(`- 오차단률: ${falseRate === null ? '추적 중 차단 0건' : falseRate + '%'} (오차단 판정 ${falseBlocks} / 이의 ${disputes.length} / 식별자 붙은 차단 ${trackedBlocks})`);
out.push(`- ${WINDOW}일 미사용 에이전트: ${list(unusedAgents, day(aSince))}${unusedAgents ? `, 그중 가동 팀 배정 ${quality.unusedAgentsLive.length}개` : ''}`);
out.push(`- ${WINDOW}일 미사용 스킬: ${list(unusedSkills, day(sSince))}`);
console.log(out.join('\n'));

const ji = process.argv.indexOf('--json');
if (ji > 0 && process.argv[ji + 1]) {
  const p = path.resolve(process.argv[ji + 1]);
  fs.mkdirSync(path.dirname(p), { recursive: true });
  fs.writeFileSync(p, JSON.stringify({ date: new Date().toISOString(), isGit, teams: res, itemAvg, failedCounts: fc,
    runtime: { readBlocks: blocks.length, protectBlocks: guard, activity: acts.length, dispatch }, quality }, null, 2));
}
