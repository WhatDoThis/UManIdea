// 검수 3회차: 견본 용량 (바이트, fs.statSync = wc -c 동등). 출력 = sizes_bytes_output.txt
import fs from 'node:fs';
const D = 'C:/Project/UmanIdea/docs/40_design/';
const L = ['# 견본 용량 (바이트) ' + new Date().toISOString(), '파일\t바이트\tKiB'];
let tot = 0;
for (const dir of ['adopted/samples/', 'lead-1/samples/']) for (const f of fs.readdirSync(D + dir).sort()) {
  if (dir === 'lead-1/samples/' && !f.endsWith('.html')) continue;
  const st = fs.statSync(D + dir + f); if (!st.isFile()) continue;
  tot += st.size; L.push(dir + f + '\t' + st.size + '\t' + (st.size / 1024).toFixed(1));
}
L.push('합계\t' + tot + '\t' + (tot / 1024).toFixed(1));
fs.writeFileSync(D + 'adopted/tools/sizes_bytes_output.txt', L.join('\n') + '\n', 'utf8'); console.log(L.join('\n'));
