// local-code-mode 상시 적용 훅 (PreToolUse: Read)
// 규칙: 200줄 이상 텍스트 파일을 offset/limit 없이 읽으면 차단 → 목차·검색 선확인 후 범위 읽기
// 우회: offset 또는 limit 지정 (전체가 꼭 필요하면 limit 2000)
// 기록: .claude/hooks/read-guard.log (차단 건수 측정용, 경로·줄 수만 기록)
const fs = require('fs'), path = require('path');
let raw = '';
process.stdin.on('data', d => raw += d);
process.stdin.on('end', () => {
  let j; try { j = JSON.parse(raw); } catch { process.exit(0); }
  const i = (j && j.tool_input) || {};
  if (i.offset !== undefined || i.limit !== undefined || i.pages !== undefined) process.exit(0);
  const f = i.file_path; if (!f) process.exit(0);
  if (/\.(png|jpe?g|gif|webp|bmp|ico|pdf|ipynb|svgz|zip)$/i.test(f)) process.exit(0);
  let n = 0;
  try {
    const st = fs.statSync(f); if (!st.isFile() || st.size > 50e6) process.exit(0);
    const buf = fs.readFileSync(f); for (const b of buf) if (b === 10) n++;
  } catch { process.exit(0); }
  if (n < 200) process.exit(0);
  try {
    fs.appendFileSync(path.join(process.env.CLAUDE_PROJECT_DIR || __dirname, '.claude', 'hooks', 'read-guard.log'),
      `${new Date().toISOString()}\tblock\t${n}\t${f}\n`);
  } catch {}
  const msg = `[local-code-mode] ${f} = ${n}줄(200줄 이상). 통째 읽기 차단.\n` +
    `1) 목차 먼저: Bash "bash .claude/skills/local-code-mode/scripts/doc-outline.sh <파일> 2" 또는 Grep(pattern "^#{1,3} ", output_mode content, -n)\n` +
    `   코드 파일: Grep 으로 함수·키워드 줄 번호 확인\n` +
    `2) Read 에 offset/limit 지정해 필요한 범위만 읽기\n` +
    `3) 전체가 꼭 필요하면 limit 2000 을 명시해 다시 Read`;
  process.stdout.write(JSON.stringify({ hookSpecificOutput: {
    hookEventName: 'PreToolUse', permissionDecision: 'deny', permissionDecisionReason: msg } }));
});
