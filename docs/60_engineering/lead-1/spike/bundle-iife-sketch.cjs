// 스파이크 전용 — 제품 코드 아님 (재사용 금지)
// 빌드 5단계 '형 제거 → 모듈 결합' 스케치 — 설계 검증용, 제품 코드 아님 (D6)
// 실행: node docs/60_engineering/lead-1/spike/bundle-iife-sketch.cjs
// 방식: 모듈별 IIFE 래핑 + 모듈 표(__m) — import/export 문을 표 조회·반환 객체로 기계 치환 (설치 0)
'use strict';
const { stripTypeScriptTypes } = require('node:module');
const vm = require('node:vm');

// 허용 문법 (X6): 이름 있는 import/export 만. 금지 = default·export *·동적 import()·import.meta·부수효과 전용 import
const FORBIDDEN = [
  [/^\s*export\s+default\b/m, 'export default'],
  [/^\s*export\s*\*/m, 'export *'],
  [/\bimport\s*\(/, '동적 import()'],
  [/\bimport\.meta\b/, 'import.meta'],
  [/^\s*import\s+['"]/m, '부수효과 전용 import'],
  [/^\s*import\s+[A-Za-z_$][\w$]*\s*(,|from)/m, 'default import']
];
function lint(id, src) { return FORBIDDEN.filter(([re]) => re.test(src)).map(([, n]) => id + ': ' + n); }

function wrap(id, ts) {
  let js = stripTypeScriptTypes(ts); // 지울 수 있는 형 문법만 (enum 등 = 오류 → X3)
  const deps = []; const exps = [];
  js = js.replace(/^\s*import\s*\{([^}]*)\}\s*from\s*['"]\.\/([\w-]+)\.ts['"];?/gm, (_, names, dep) => {
    deps.push(dep);
    const binds = names.split(',').map((s) => s.trim()).filter(Boolean).map((s) => s.replace(/\s+as\s+/, ': '));
    return 'const { ' + binds.join(', ') + ' } = __m["' + dep + '"];';
  });
  js = js.replace(/^\s*import\s*\*\s*as\s+([\w$]+)\s+from\s*['"]\.\/([\w-]+)\.ts['"];?/gm, (_, ns, dep) => {
    deps.push(dep); return 'const ' + ns + ' = __m["' + dep + '"];';
  });
  js = js.replace(/^(\s*)export\s+(function|const|let|class)\s+([\w$]+)/gm, (_, sp, kw, name) => { exps.push(name); return sp + kw + ' ' + name; });
  js = js.replace(/^\s*export\s*\{([^}]*)\};?/gm, (_, names) => {
    names.split(',').map((s) => s.trim()).filter(Boolean).forEach((s) => exps.push(s.replace(/\s+as\s+/, ': ').split(': ').reverse().join(': ')));
    return '';
  });
  const body = '__m["' + id + '"] = (function () { "use strict";\n' + js + '\nreturn { ' + exps.join(', ') + ' };\n})();';
  return { id, deps, body, exps };
}
function topo(mods) {
  const out = []; const seen = {}; const map = Object.fromEntries(mods.map((m) => [m.id, m]));
  function visit(id, stack) {
    if (seen[id] === 2) return; if (seen[id] === 1) throw new Error('순환 의존: ' + stack.concat(id).join(' → '));
    seen[id] = 1; map[id].deps.forEach((d) => visit(d, stack.concat(id))); seen[id] = 2; out.push(map[id]);
  }
  mods.forEach((m) => visit(m.id, [])); return out;
}
function bundle(sources) {
  const errs = Object.entries(sources).flatMap(([id, s]) => lint(id, s));
  if (errs.length) return { errs };
  const mods = topo(Object.entries(sources).map(([id, s]) => wrap(id, s)));
  const code = '(function () { "use strict"; const __m = {};\n' + mods.map((m) => m.body).join('\n') + '\n})();';
  // X7: 결합 후 import/export 문 잔존 0
  const left = code.split('\n').filter((l) => /^\s*(import|export)\b/.test(l));
  return { errs: left.map((l) => '잔존: ' + l), code, order: mods.map((m) => m.id) };
}

// 표본 모듈 3개 (L0 형 → L1 규칙 → L4 셸, 같은 최상위 이름 `n` 을 일부러 두 모듈에 둠 = 이름 충돌 시험)
const SRC = {
  main: "import { paint } from './rules.ts';\nimport type { Drop } from './types.ts';\nconst n: number = 2;\nconst drops: Drop[] = [{ color: 'R', r: 0, c: 0 }];\nglobalThis.__out = paint(n, drops).join('');\n",
  rules: "import type { Cell, Drop } from './types.ts';\nconst n = 'rules-local';\nexport function paint(size: number, drops: Drop[]): Cell[] {\n  const g: Cell[] = new Array(size * size).fill('.');\n  for (const d of drops) for (const [dr, dc] of [[0,0],[-1,0],[1,0],[0,-1],[0,1]]) {\n    const r = d.r + dr, c = d.c + dc; if (r >= 0 && r < size && c >= 0 && c < size) g[r * size + c] = d.color;\n  }\n  return g;\n}\nexport { n as tag };\n",
  types: "export type Color = 'R' | 'B';\nexport type Cell = Color | '.';\nexport interface Drop { color: Color; r: number; c: number; }\n"
};
console.log('node ' + process.version);
const b = bundle(SRC); // import type 은 형 제거로 사라져 의존 0 → types 모듈 = 빈 반환
console.log('결합 순서: ' + b.order.join(' → ') + ' | 오류 ' + b.errs.length + ' | 결합 바이트 ' + Buffer.byteLength(b.code));
const ctx = { console }; vm.createContext(ctx); vm.runInContext(b.code, ctx);
console.log('실행 결과 paint(2, R@0,0) = "' + ctx.__out + '" (기대 "RRR." = 2×2 칸 중 십자 3칸)');
console.log('판정: ' + (ctx.__out === 'RRR.' ? 'PASS' : 'FAIL') + ' / 같은 최상위 이름 n 2개 → 모듈 IIFE 범위 분리로 충돌 0');
const bad = bundle({ a: "export default function f() {}\n", b: "import x from './a.ts';\n" });
console.log('금지 문법 시험: 오류 ' + bad.errs.length + ' → ' + bad.errs.join(' / '));
let cyc = '없음'; try { bundle({ p: "import { q } from './q.ts';\nexport const p = 1;\n", q: "import { p } from './p.ts';\nexport const q = 1;\n" }); } catch (e) { cyc = e.message; }
console.log('순환 의존 시험: ' + cyc);
