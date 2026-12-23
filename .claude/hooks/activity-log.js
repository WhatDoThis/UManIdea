// 인사팀 모니터링용 활동 기록 훅 (PreToolUse: Agent|Task|Skill / PostToolUse: Write|Edit / SubagentStop)
// 기록: .claude/hooks/logs/activity.jsonl — 시각·이벤트·호출자·에이전트 또는 스킬 이름·파일 경로·agent_id 만 (본문·프롬프트·인자 미기록)
// agent_id: 하위 에이전트 안에서 일어난 기록만 가짐 → 같은 agent_id 의 쓰기 기록으로 그 에이전트의 팀을 추정 (변경안 2026-12-24_001)
// 추가: 표준 형식 패키지의 .md 를 쓰면 doc-lint 결과를 되돌려 줌 (차단 아님, 수정 안내)
// 원칙: 어떤 오류에도 작업을 막지 않음 (항상 exit 0, lint 안내만 exit 2)
const fs = require('fs'), path = require('path');
const LOG = path.join(__dirname, 'logs', 'activity.jsonl');
// 형식 점검 대상: 표준 패키지 폴더의 .md 전부 + 그 밖의 폴더라도 문서 정보 표(문서 ID)를 가진 새 골격 문서
const LINT_SCOPE = /[\\/]docs[\\/](01_agent_info|05_hr|71_build|72_release|73_liveops)[\\/].*\.md$/i;
const ROOT = path.resolve(__dirname, '..', '..');
function teamOf(file) {
  try {
    const rel = path.relative(ROOT, file).replace(/\\/g, '/');
    if (rel.startsWith('..')) return 'outside';
    const reg = JSON.parse(fs.readFileSync(path.join(ROOT, '.claude', 'teams.json'), 'utf8'));
    let best = null, len = -1;
    for (const t of reg.teams) for (const f of t.folders || []) if ((rel === f || rel.startsWith(f + '/') || (/\/main$/.test(f) && rel.startsWith(f))) && f.length > len) { best = t.id; len = f.length; }
    return best || (rel.startsWith('.claude/') ? 'HR' : 'main');
  } catch { return ''; }
}
let raw = '';
process.stdin.on('data', d => raw += d);
process.stdin.on('end', () => {
  let j; try { j = JSON.parse(raw); } catch { process.exit(0); }
  const ev = j.hook_event_name || '';
  const ti = j.tool_input || {};
  const rec = { t: new Date().toISOString(), ev };
  rec.by = j.agent_type || 'main';
  if (j.agent_id) rec.aid = String(j.agent_id).slice(0, 40);
  if (ev === 'PreToolUse' && j.tool_name === 'Skill') { rec.kind = 'skill'; rec.skill = String(ti.skill || ti.name || '').slice(0, 80); }
  else if (ev === 'PreToolUse') { rec.kind = 'dispatch'; rec.agent = ti.subagent_type || 'default'; }
  else if (ev === 'PostToolUse') { rec.kind = 'write'; rec.file = ti.file_path || ''; rec.team = teamOf(rec.file); if (rec.team === 'outside') process.exit(0); }
  else if (ev === 'SubagentStop') { rec.kind = 'stop'; rec.agent = j.agent_type || ''; }
  try { fs.mkdirSync(path.dirname(LOG), { recursive: true }); fs.appendFileSync(LOG, JSON.stringify(rec) + '\n'); } catch {}
  if (ev === 'PostToolUse' && /\.md$/i.test(rec.file)) {
    try {
      const text = fs.readFileSync(rec.file, 'utf8');
      if (!LINT_SCOPE.test(rec.file) && !/^\| 문서 ID \|/m.test(text.split(/\r?\n/).slice(0, 14).join('\n'))) process.exit(0);
      const r = require('./lib/doc-lint').lint(text);
      if (r.fails.length) {
        const ids = r.fails.slice(0, 8).map(x => `${x.id}${x.line ? ' L' + x.line : ''}: ${x.msg}`).join('\n');
        process.stderr.write(`[doc-lint] ${rec.file} ${r.score}/${r.total} — 표준 골격 위반, 수정 필요\n${ids}\n`);
        process.exit(2);
      }
    } catch {}
  }
  process.exit(0);
});
