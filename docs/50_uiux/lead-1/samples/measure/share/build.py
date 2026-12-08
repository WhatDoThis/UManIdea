import sys; sys.path.insert(0,'.')
from data import *
from err import ERR
D={r[0]:r for r in rows()}
L=['| 키 | 상황 | 원인 | 한글 | 영어 | 해결 행동 |','|---|---|---|---|---|---|']
for keys,sit,cause,fix in ERR:
    ks=keys.split('+')
    ko=' / '.join(D[k][3] for k in ks); en=' / '.join(D[k][4] for k in ks)
    L.append(f"| {'<br>'.join('`'+k+'`' for k in ks)} | {sit} | {cause} | {ko} | {en} | {fix} |")
err='\n'.join(L)
tab=open('table.md',encoding='utf-8').read()
doc=open('skeleton.md',encoding='utf-8').read().replace('{{TABLE}}',tab.strip()).replace('{{ERR}}',err)
open(sys.argv[1],'w',encoding='utf-8').write(doc)
print('rows',len(rows()),'err',len(ERR))
