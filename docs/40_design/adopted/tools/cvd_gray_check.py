# -*- coding: utf-8 -*-
"""검수 1회차 Q5 대응: 안B 6색 회색조(전색맹 근사) 동일 명도 쌍 + 색각 3유형 최소 쌍 재계산 (표준 라이브러리만)
- 함수 원본: ../../lead-1/members/m2_contrast.py 1~72행 (WCAG 상대 휘도, Machado 2009 심도 1.0 행렬, 선형 sRGB 적용, CIELAB D65, CIEDE2000)
  - WCAG 상대 휘도: https://www.w3.org/TR/WCAG21/#dfn-relative-luminance
  - Machado 2009: https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html
  - CIEDE2000: http://www2.ece.rochester.edu/~gsharma/ciede2000/
- 회색조 = 선형 sRGB → 상대 휘도 Y → (Y,Y,Y) → CIELAB D65 (L* 만 남음)
실행: python cvd_gray_check.py > cvd_gray_check_output.txt
"""
import itertools, os, sys
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lead-1', 'members', 'm2_contrast.py')
ns = {}
with open(SRC, encoding='utf-8') as f:
    lines = f.read().split('\n')
exec('\n'.join(lines[:72]), ns)
lin, lum, cr, sim, lab, de = ns['lin'], ns['lum'], ns['cr'], ns['sim'], ns['lab'], ns['de2000']
hex2rgb = ns['hex2rgb']
INK = {'R': '#ff3d6e', 'B': '#4a86ff', 'Y': '#fff04a', 'G': '#2fd6b0', 'P': '#e9a6ff', 'O': '#ff8f1f'}
BLANK, SYM = '#2b2824', '#1d1b18'
KEYS = list(INK)

def gray_lab(h):
    y = lum(h)
    return lab([y, y, y])

print('== 조건: Machado 2009 심도 1.0 / 선형 sRGB 적용 / CIELAB D65 / CIEDE2000 ==')
print('\n== 1. 6색 상대 휘도·회색조 L* ==')
print('색  hex      휘도Y   L*     ↔빈칸')
for k in KEYS:
    print('%s  %s  %.4f  %5.1f  %5.2f' % (k, INK[k], lum(INK[k]), gray_lab(INK[k])[0], cr(INK[k], BLANK)))

print('\n== 2. 회색조 15쌍 (명도 대비비 · ΔE00) 작은 순 ==')
rows = []
for a, b in itertools.combinations(KEYS, 2):
    rows.append((de(gray_lab(INK[a]), gray_lab(INK[b])), cr(INK[a], INK[b]), a + b))
rows.sort()
for d, c, p in rows:
    flag = '동일 명도 (구분 불가)' if d < 1.0 else ('근접 (ΔE00<10)' if d < 10 else '')
    print('%s  대비 %.2f  ΔE00 %5.1f  %s' % (p, c, d, flag))

print('\n== 3. 유형별 최소 3쌍 (ΔE00) ==')
for kind in ['normal', 'protan', 'deutan', 'tritan', 'gray']:
    labs = {k: (gray_lab(INK[k]) if kind == 'gray' else lab(sim(INK[k], kind))) for k in KEYS}
    pr = sorted((de(labs[a], labs[b]), a + b) for a, b in itertools.combinations(KEYS, 2))
    print('%-6s 1) %s %.1f  2) %s %.1f  3) %s %.1f' % (kind, pr[0][1], pr[0][0], pr[1][1], pr[1][0], pr[2][1], pr[2][0]))

print('\n== 4. 기호 병기 시 구분 단서 (기호 = 먹 %s, 기호 대비 = 칸색 ↔ 먹) ==' % SYM)
for k in KEYS:
    print('%s  기호 대비 %.2f  (≥3 = 비글자 기준 통과)' % (k, cr(INK[k], SYM)))
