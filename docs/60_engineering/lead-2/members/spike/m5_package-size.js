// m5 설치 없는 패키지 크기 측정 (node 내장 zlib만 사용, 파일 쓰기 없음)
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const root = path.resolve(__dirname, '../../../../80_gameplay');
const files = ['prototypes/overpaint-order.html','prototypes/engine/overpaint-engine.js','prototypes/engine/symbols.js','boards/daily_2027.json','boards/campaign_v1.json'];
let all = [];
console.log('# m5 package-size | node ' + process.version);
for (const f of files) {
  const b = fs.readFileSync(path.join(root, f)); all.push(b);
  console.log(`${f}: 원본 ${b.length} B | gzip-9 ${zlib.gzipSync(b,{level:9}).length} B | brotli-11 ${zlib.brotliCompressSync(b).length} B`);
}
const cat = Buffer.concat(all);
console.log(`합계(단순 연결, 엔진 제외): 원본 ${cat.length} B | gzip-9 ${zlib.gzipSync(cat,{level:9}).length} B | brotli-11 ${zlib.brotliCompressSync(cat).length} B`);
const PHASER_KB = 290, PIXI_KB = 130; // Poki 엔진 가이드 빈 프로젝트 크기
const g = zlib.gzipSync(cat,{level:9}).length/1024;
console.log(`+Phaser 290KB 추정 합계: ${(g+PHASER_KB).toFixed(1)} KB | +PixiJS 130KB 추정 합계: ${(g+PIXI_KB).toFixed(1)} KB | Poki 권장 초기 5MB = 5120 KB 대비`);
