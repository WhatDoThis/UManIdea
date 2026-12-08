// 상태 주입 훅 (SessionStart) — 하네스 표준 1번 "현재 상황판 전달"
// 동작: docs/00_foundation/PROGRESS.md 의 "한눈에 보기"와 "1. 현재 단계" 장만 컨텍스트에 넣음 (최대 40줄)
const fs = require('fs'), path = require('path');
try {
  const root = process.env.CLAUDE_PROJECT_DIR || path.join(__dirname, '..', '..');
  const lines = fs.readFileSync(path.join(root, 'docs', '00_foundation', 'PROGRESS.md'), 'utf8').split(/\r?\n/);
  const s = lines.findIndex(l => /^## 한눈에 보기/.test(l));
  const e = lines.findIndex(l => /^## 2\. /.test(l));
  const cut = lines.slice(s < 0 ? 0 : s, e < 0 ? undefined : e).slice(0, 40);
  process.stdout.write('[회사 상황판: docs/00_foundation/PROGRESS.md]\n' + cut.join('\n') + '\n');
} catch {}
process.exit(0);
