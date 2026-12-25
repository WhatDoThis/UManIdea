// 보안 통제 훅 (PreToolUse: Write|Edit|NotebookEdit|Bash|PowerShell) — 하네스 표준 7번 "최소 권한"
// 차단 1: 보호 경로 쓰기 (InkGrid 폴더, ~/.cursor, 원본 패키지 docs/02_originals 의 README 외 파일)
// 차단 2: 되돌릴 수 없는 명령 (강제 푸시, 루트·홈 재귀 삭제, 내려받아 바로 실행)
// 차단 3: 하네스 핵심 파일(.claude/hooks, settings.json, teams.json)을 메인과 인사팀 하네스 담당(hr-harness-engineer) 외 에이전트가 수정
// 기록: .claude/hooks/logs/protect-guard.log (시각·block·도구·사유·식별자, 명령 원문은 남기지 않음)
// 셸 판정 전 해 없는 리다이렉션(2>&1, >&2, >/dev/null, >$null, >NUL)을 지움 (C5 오차단 수정, 변경안 2026-12-24_001)
// 판정: decide(훅 입력) → 차단 사유 문자열 (통과면 빈 문자열). 시험: .claude/hooks/tests/protect-guard.test.js
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const HARMLESS = /[0-9*]*>&[0-9]+|&>\s*\/dev\/null\b|[0-9*]*>>?\s*(\/dev\/null|\$null|nul)(?=$|[\s|;&)])/gi;
const MAX_CMD = 20000;   // 셸 명령 길이 상한 (자)
function decide(j) {
  const i = j.tool_input || {};
  const norm = s => String(s || '').replace(/\\/g, '/').toLowerCase();
  let why = '';
  const who = j.agent_type || '';
  const mayEditHarness = !who || who === 'hr-harness-engineer';   // 메인 또는 인사팀 하네스 담당만
  const HARNESS = /\.claude[\\/](hooks([\\/]|["'\s]|$)|settings(\.local)?\.json|teams\.json)/i;
  // Bash 와 PowerShell 공통 쓰기 동사
  // >| (강제 덮어쓰기), 인터프리터 파일 쓰기, git 복원 포함 (변경안 2026-12-24_001 재실행 지적)
  const W = '(?:>>?\\|?|\\btee\\b|writeFileSync|appendFileSync|\\bgit\\s+(?:checkout|restore)\\b|\\bcp\\b|\\bmv\\b|\\brm\\b|\\brmdir\\b|\\bsed\\s+-i|\\bdel\\b|Set-Content|Add-Content|Out-File|Remove-Item|Move-Item|Copy-Item|New-Item|Rename-Item|Clear-Content)';
  const writes = target => new RegExp(W + '[^|;&]*' + target, 'i');
  if (j.tool_name === 'Bash' || j.tool_name === 'PowerShell') {
    const raw = String(i.command || '');
    // 길이 상한: 넘으면 판정 없이 차단 (긴 반복 입력은 판정이 시간 한도를 넘겨 무판정 실행될 수 있음, 처방 보완 2026-12-25)
    if (raw.length > MAX_CMD) return `명령이 너무 김 (${raw.length}자, 상한 ${MAX_CMD}자). 스크립트 파일로 나눠 실행`;
    const c = raw.replace(HARMLESS, ' ');
    // 강제 푸시: git 전역 옵션(-C 등) 뒤 push, --force 계열, 묶은 짧은 옵션(-uf), +참조 (변경안 2026-12-25_001)
    // 명령 구간(| ; & 줄바꿈)마다 낱말 단위로 한 번 훑음 (정규식 역추적으로 긴 입력에서 수십 초 걸리던 문제 수정)
    // 줄 이음(\ 또는 백틱 + 줄바꿈)은 공백으로 합침. 옵션 앞·낱말 끝 역슬래시는 지우고 나머지(Windows 경로)는 / 로 (283e1b2 회귀 수정)
    // 구간마다 한 번 훑어 git → push → 강제 옵션 순서가 나오면 차단 (옛 판과 같은 순서 판정, 길이에 비례하는 시간)
    // push 는 공백 뒤 낱말 첫머리일 때만 인정 (옛 판 \spush 와 같음): 커밋 메시지 "push --force" 는 통과
    // 낱말 안은 셸 기호(따옴표, 괄호, $, 백틱, 리다이렉트, =, 쉼표, !)로 다시 나눔
    const joined = c.replace(/[\\`]\r?\n/g, ' ').replace(/\\(?=[-\s"']|$)/g, '').replace(/\\/g, '/');
    const FORCE = /^--(force(-with-lease|-if-includes)?|mirror)$|^-[a-z]*f[a-z]*$|^\+\S/;
    const forcePush = joined.split(/[|;&\r\n]/).some(seg => {
      let sawGit = false, sawPush = false;
      for (const w of seg.split(/\s+/)) {
        const parts = w.split(/[\s"'`$(){}<>=,!]+/);
        for (let n = 0; n < parts.length; n++) {
          const x = parts[n];
          if (!x) continue;
          if (/(^|\/)git(\.exe|\.cmd|\.bat)?$/i.test(x)) sawGit = true;
          else if (sawGit && n === 0 && /^push$/i.test(x)) sawPush = true;
          else if (sawPush && FORCE.test(x)) return true;
        }
      }
      return false;
    });
    const rmRoot = /\brm\s+((?:-{1,2}[a-z-]+\s+)+)["']?(\/|\/[a-zA-Z]\/?|~\/?|\$HOME\/?|[a-zA-Z]:[\\/]?)["']?(\s|$)/.exec(c);
    if (forcePush) why = '강제 푸시 금지';
    else if (rmRoot && /(^|\s)(-[a-z]*r|--recursive)/i.test(' ' + rmRoot[1])) why = '루트·홈 재귀 삭제 금지';
    else if (/(Remove-Item|\brm\b|\bdel\b)\s+[^|;&]*-Recurse[^|;&]*\s+["']?([a-zA-Z]:[\\/]?|~|\$HOME|\$env:USERPROFILE)["']?(\s|$)/i.test(c)) why = '루트·홈 재귀 삭제 금지';
    else if (/\b(curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^|]*\|\s*(sudo\s+)?((ba|z|k)?sh|iex|Invoke-Expression)\b/i.test(c)) why = '내려받아 바로 실행 금지';
    // 셸 실행 형태로 내려받기: sh <(curl), sh -c "$(curl)", eval "$(curl)", iex (irm), Invoke-Expression (iwr)
    else if (/\b((ba|z|k)?sh|source)\s+<\(\s*(curl|wget)\b/i.test(c)
      || /\b((ba|z|k)?sh\s+-c|eval)\s+["']?\$\(\s*(curl|wget)\b/i.test(c)
      || /\b(iex|Invoke-Expression)\b[^|;]*\b(curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod|DownloadString)\b/i.test(c)) why = '내려받아 바로 실행 금지';
    else if (writes('([\\\\/]project[\\\\/]inkgrid|\\.cursor)').test(c)) why = '보호 경로(InkGrid, .cursor) 변경 금지';
    else if (writes('docs[\\\\/]02_originals([\\\\/](?!README\\.md)|["\'\\s]|$)').test(c)) why = '원본 패키지 파일은 수정 금지 (사용자 제공 원본)';
    else if (!mayEditHarness && writes(HARNESS.source).test(c)) why = '하네스 핵심 파일은 메인과 인사팀 하네스 담당만 수정';
  } else {
    const f = norm(i.file_path || i.notebook_path);
    if (/\/project\/inkgrid(\/|$)/.test(f)) why = 'InkGrid 폴더는 읽기 전용';
    else if (/\/\.cursor(\/|$)/.test(f)) why = '~/.cursor 수정 금지';
    else if (/\/docs\/02_originals\//.test(f) && !/\/readme\.md$/.test(f)) why = '원본 패키지 파일은 수정 금지 (사용자 제공 원본)';
    else if (!mayEditHarness && HARNESS.test(i.file_path || '')) why = '하네스 핵심 파일은 메인과 인사팀 하네스 담당만 수정';
  }
  return why;
}
module.exports = { decide };
if (require.main === module) {
let raw = '';
process.stdin.on('data', d => raw += d);
process.stdin.on('end', () => {
  let j; try { j = JSON.parse(raw); } catch { process.exit(0); }
  const why = decide(j);
  if (!why) process.exit(0);
  const id = crypto.randomBytes(4).toString('hex');
  try {
    const p = path.join(__dirname, 'logs', 'protect-guard.log');
    fs.mkdirSync(path.dirname(p), { recursive: true });
    fs.appendFileSync(p, `${new Date().toISOString()}\tblock\t${j.tool_name}\t${why}\t${id}\n`);
  } catch {}
  process.stdout.write(JSON.stringify({ hookSpecificOutput: {
    hookEventName: 'PreToolUse', permissionDecision: 'deny',
    permissionDecisionReason: `[protect-guard] ${why}. CLAUDE.md 1장 6) 과 4장 참고. 꼭 필요하면 메인이 사용자 승인을 받음. 오차단이면 차단 식별자 ${id} 를 메인에 보고 (기록: docs/05_hr/guard-disputes.tsv)` } }));
});
}
