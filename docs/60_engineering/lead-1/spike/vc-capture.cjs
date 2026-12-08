// 스파이크 전용 — 제품 코드 아님 (재사용 금지)
// V-c 캡처 재현 스크립트 (검수 2회차 Q8 보존). 설치 0: 기존 설치 Edge + node 내장 모듈만, 외부 접속 0
// 실행 (작업 폴더 무관): node docs/60_engineering/lead-1/spike/vc-capture.cjs <스크래치 폴더, Windows 경로>
// 산출: 콘솔 출력 → out-vc-capture.txt 로 보존 (PNG 는 스크래치, sha256 만 기록)
'use strict';
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), crypto = require('crypto'), os = require('os');
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const out = process.argv[2] || os.tmpdir();
const harness = 'file:///' + path.join(__dirname, 'vc-harness.html').split(path.sep).join('/');
console.log('node ' + process.version + ' / harness = lead-1/spike/vc-harness.html (iframe 360x800 -> 80_gameplay/prototypes/overpaint-order.html)');
// 검수 3회차 Q9 규칙: Edge 실행 경로 없음 → skip + 출력 기록 후 종료 코드 0 (V-c 미실행 = 실패 아님, C-14 규칙과 맞춤 대상)
// 검수 3회차 Q12: 아래 Edge 인자에 백그라운드 통신 차단 옵션 없음 → [미확인: 백그라운드 통신 차단 미적용]
if (!fs.existsSync(EDGE)) {
  console.log('skip: Edge 실행 경로 없음 (' + EDGE + ') -> V-c 캡처 미실행');
  console.log('same_sha256=skip');
  process.exit(0);
}
const hashes = [];
for (let i = 1; i <= 2; i++) {
  const png = path.join(out, 'vc-run' + i + '.png');
  const prof = path.join(out, 'vc-prof' + i);
  try { fs.unlinkSync(png); } catch (e) { /* 없음 */ }
  const args = ['--headless=new', '--disable-gpu', '--no-first-run', '--user-data-dir=' + prof,
    '--window-size=600,800', '--screenshot=' + png, harness];
  console.log('run ' + i + ': msedge ' + args.map((a) => a.split(out).join('<scratch>')).join(' '));
  try { execFileSync(EDGE, args, { stdio: 'ignore', timeout: 60000 }); } catch (e) { console.log('  exit: ' + (e.status ?? e.message)); }
  // msedge.exe 런처가 먼저 끝나고 PNG 는 뒤에 기록됨 → 최대 30초 대기 (구 m5 "산출 0" 원인 후보)
  const t0 = Date.now(); let last = -1;
  while (Date.now() - t0 < 30000) {
    const sz = fs.existsSync(png) ? fs.statSync(png).size : -1;
    if (sz > 0 && sz === last) break;
    last = sz; execFileSync(process.execPath, ['-e', 'setTimeout(()=>{},500)']);
  }
  if (!fs.existsSync(png)) { console.log('  png: none'); hashes.push(null); continue; }
  console.log('  wait_ms=' + (Date.now() - t0));
  const buf = fs.readFileSync(png);
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const sha = crypto.createHash('sha256').update(buf).digest('hex');
  console.log('  png bytes=' + buf.length + ' size=' + w + 'x' + h + ' sha256=' + sha);
  hashes.push(sha);
}
console.log('same_sha256=' + (hashes[0] !== null && hashes[0] === hashes[1]));
