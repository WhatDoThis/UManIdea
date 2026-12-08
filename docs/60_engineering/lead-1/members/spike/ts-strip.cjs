// 스파이크 S1 보조: 'vanilla TS' 가 빌드 도구 없이 실행·변환되는지 확인 (node 내장 node:module stripTypeScriptTypes, node .ts 직접 실행)
// 실행: node docs/60_engineering/lead-1/members/spike/ts-strip.cjs   (작업 폴더 C:\Project\UmanIdea)
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const { execFileSync } = require('node:child_process');
const mod = require('node:module');

const src = fs.readFileSync(path.join(__dirname, 'sample-cross.ts'), 'utf8');
console.log('# ts-strip  node ' + process.version);
console.log('stripTypeScriptTypes 존재: ' + (typeof mod.stripTypeScriptTypes === 'function'));
let js = null;
try {
  js = mod.stripTypeScriptTypes(src);
  const a = Buffer.byteLength(src), b = Buffer.byteLength(js);
  console.log('TS 원본 ' + a + ' B → 타입 제거 ' + b + ' B (gzip ' + zlib.gzipSync(Buffer.from(src), { level: 9 }).length +
    ' → ' + zlib.gzipSync(Buffer.from(js), { level: 9 }).length + ' B)');
  console.log('타입 제거 후 남은 \':\\s*number\' 수: ' + (js.match(/:\s*number/g) || []).length);
} catch (e) { console.log('stripTypeScriptTypes 실패: ' + e.message); }
try {
  const out = execFileSync(process.execPath, [path.join(__dirname, 'sample-cross.ts')], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
  console.log('node sample-cross.ts 직접 실행 출력: ' + out.trim());
} catch (e) { console.log('node .ts 직접 실행 실패: ' + (e.stderr || e.message).toString().split('\n')[0]); }
