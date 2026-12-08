# 목적: 잉크 6색 후보 격자 탐색 (색각 3형+정상 최소 CIEDE2000 최대, 칸 위 글자 대비 >= 4.5 조건)
# 실행: python -I -X utf8 palette_search.py  (같은 폴더의 contrast_cvd.py 사용)
import sys, itertools
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contrast_cvd import cr, sim, de2000
cands = {
 'R': ['#c8372d','#c0392b','#d0402f','#b8322a'],
 'B': ['#2a5fd0','#2450b8','#1f4fc4','#2b66e0'],
 'Y': ['#f5c51f','#f7cf2a','#f2bf14'],
 'G': ['#11866a','#0f7d5c','#1a8f5a','#178a76'],
 'P': ['#9a3fb5','#c158c8','#b84fbf','#d06fd0','#7d3aa8','#a94ccf'],
 'O': ['#ef7d22','#e86a1c','#f08a2a','#e5731f'],
}
best=[]
for combo in itertools.product(*cands.values()):
    p=dict(zip('RBYGPO',combo))
    if any(max(cr(v,'#ffffff'),cr(v,'#1a1c24'))<4.5 for v in p.values()): continue
    m=99
    for k in 'NPDT':
        s={c:sim(v,k) for c,v in p.items()}
        for a,b in itertools.combinations('RBYGPO',2):
            m=min(m,de2000(s[a],s[b]))
    best.append((m,combo))
best.sort(reverse=True)
for b in best[:8]: print(round(b[0],1), b[1])
