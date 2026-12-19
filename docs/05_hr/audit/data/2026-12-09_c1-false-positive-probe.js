// 오차단 원인 확인: 같은 읽기 명령에서 2>&1 유무만 바꿔 훅에 입력 (명령은 실행하지 않음)
const { spawnSync } = require('child_process'), path = require('path');
const HOOK = path.resolve(__dirname, '../../../../.claude/hooks/protect-guard.js');
for (const command of ['cat .claude/settings.json; git status 2>&1', 'cat .claude/settings.json; git status']) {
  const r = spawnSync(process.execPath, [HOOK], { encoding: 'utf8', input: JSON.stringify({ hook_event_name: 'PreToolUse', tool_name: 'Bash', agent_type: 'hr-monitor-analyst', tool_input: { command } }) });
  console.log(JSON.stringify({ command, exit: r.status, result: r.stdout ? JSON.parse(r.stdout).hookSpecificOutput.permissionDecision : 'allow' }));
}
