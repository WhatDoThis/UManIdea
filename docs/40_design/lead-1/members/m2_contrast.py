# -*- coding: utf-8 -*-
"""m2 디자인 토큰 대비·색각 계산 (표준 라이브러리만)
- WCAG 2.x 상대 휘도·대비비: https://www.w3.org/TR/WCAG21/#dfn-relative-luminance
- 색각 시뮬레이션: Machado, Oliveira, Fernandes 2009 심각도 1.0 행렬
  https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html (선형 RGB 적용)
- 색차: CIEDE2000 (Sharma 2005 식) http://www2.ece.rochester.edu/~gsharma/ciede2000/
실행: python m2_contrast.py > m2_contrast_output.txt
"""
import math, itertools, sys
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

def hex2rgb(h):
    h = h.lstrip('#'); return [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
def lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def delin(c):
    c = min(1.0, max(0.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
def lum(h):
    r, g, b = [lin(c) for c in hex2rgb(h)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
def cr(a, b):
    x, y = lum(a), lum(b); return (max(x, y) + 0.05) / (min(x, y) + 0.05)

M = {
    'protan': [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    'deutan': [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    'tritan': [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}
def sim(h, kind):
    v = [lin(c) for c in hex2rgb(h)]
    if kind == 'normal': return v
    m = M[kind]
    return [min(1, max(0, sum(m[i][j] * v[j] for j in range(3)))) for i in range(3)]
def lab(v):  # 선형 sRGB → CIELAB (D65)
    r, g, b = v
    X = 0.4124564 * r + 0.3575761 * g + 0.1804375 * b
    Y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    Z = 0.0193339 * r + 0.1191920 * g + 0.9503041 * b
    def f(t): return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116
    fx, fy, fz = f(X / 0.95047), f(Y / 1.0), f(Z / 1.08883)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))
def de2000(l1, l2):
    L1, a1, b1 = l1; L2, a2, b2 = l2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2); Cb = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360; h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    if C1p * C2p == 0: dhp = 0
    else:
        dhp = h2p - h1p
        if dhp > 180: dhp -= 360
        elif dhp < -180: dhp += 360
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))
    Lbp, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0: hbp = h1p + h2p
    elif abs(h1p - h2p) <= 180: hbp = (h1p + h2p) / 2
    elif h1p + h2p < 360: hbp = (h1p + h2p + 360) / 2
    else: hbp = (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hbp - 30)) + 0.24 * math.cos(math.radians(2 * hbp))
         + 0.32 * math.cos(math.radians(3 * hbp + 6)) - 0.20 * math.cos(math.radians(4 * hbp - 63)))
    dth = 30 * math.exp(-((hbp - 275) / 25) ** 2)
    Rc = 2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lbp - 50) ** 2 / math.sqrt(20 + (Lbp - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cbp, 1 + 0.015 * Cbp * T
    Rt = -math.sin(math.radians(2 * dth)) * Rc
    return math.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh))

def selftest():
    # Sharma 2005 검증 자료 1번 쌍: (50, 2.6772, -79.7751) vs (50, 0, -82.7485) = 2.0425
    d = de2000((50, 2.6772, -79.7751), (50, 0, -82.7485))
    print('CIEDE2000 자가검증 (Sharma 쌍1 기대 2.0425): %.4f' % d)
    print('WCAG 자가검증 흑백 대비 (기대 21.00): %.2f' % cr('#000000', '#FFFFFF'))

KEYS = ['R', 'B', 'Y', 'G', 'P', 'O']
PALETTES = {
    '현행(동결본 712770)': dict(
        inks=dict(R='#d6453a', B='#2c6bd6', Y='#e9b720', G='#2a9a63', P='#8552c4', O='#ee8427'),
        blank='#ece5d4', outline='#1d1b18', sym_light='#FFFFFF', sym_dark='#1B1E28', sym_rule='inkOn'),
    '안A 종이판 공판잉크': dict(
        inks=dict(R='#e8344e', B='#2a7ae0', Y='#ffd21f', G='#18b07a', P='#6a2fa0', O='#ff7a1a'),
        blank='#efe8d6', outline='#1d1b18', sym_light='#FFFFFF', sym_dark='#1d1b18', sym_rule='inkOn'),
    '안B 먹판 형광 (추천)': dict(
        inks=dict(R='#ff3d6e', B='#4a86ff', Y='#fff04a', G='#2fd6b0', P='#e9a6ff', O='#ff8f1f'),
        blank='#2b2824', outline='#1d1b18', sym_light='#FFFFFF', sym_dark='#1d1b18', sym_rule='dark'),
}
TEXT = {  # 글자색: 배경 목록 (B안 기준 토큰)
    'fg': '#1d1b18', 'fg-soft': '#5e574b', 'warn': '#b3261e', 'ok': '#1f6f43', 'on-ink': '#fbf7ee',
}
BGS = {'paper': '#f4efe4', 'surface': '#fffdf8', 'note': '#fff3c4', 'ink(버튼)': '#1d1b18'}
PLATE = {'plate(판 바탕·틈)': '#1d1b18', 'blank': '#2b2824', 'plate-line(빈칸 점선)': '#8f877a'}

def palette_report(name, p):
    print('\n== 팔레트: %s ==' % name)
    print('색  hex      휘도    ↔빈칸  ↔외곽선  기호색   ↔기호  판정(≥3)')
    worst = 99
    for k in KEYS:
        h = p['inks'][k]
        if p['sym_rule'] == 'dark': s = p['sym_dark']
        else: s = p['sym_light'] if cr(h, p['sym_light']) >= cr(h, p['sym_dark']) else p['sym_dark']
        a, b, c = cr(h, p['blank']), cr(h, p['outline']), cr(h, s)
        ok = min(a, b, c) >= 3
        worst = min(worst, a, b, c)
        print('%s  %s  %.3f  %6.2f  %7.2f  %s  %6.2f  %s' % (k, h, lum(h), a, b, s, c, '통과' if ok else '미달'))
    print('최소 대비: %.2f' % worst)
    res = {}
    for kind in ['normal', 'protan', 'deutan', 'tritan']:
        labs = {k: lab(sim(p['inks'][k], kind)) for k in KEYS}
        pairs = []
        for a, b in itertools.combinations(KEYS, 2):
            pairs.append((de2000(labs[a], labs[b]), a + b))
        pairs.sort()
        res[kind] = pairs
        print('[%s] ΔE00 최소 %.1f (%s), 2번째 %.1f (%s), 3번째 %.1f (%s)' % (
            kind, pairs[0][0], pairs[0][1], pairs[1][0], pairs[1][1], pairs[2][0], pairs[2][1]))
    return res

def pair_table(name, res):
    print('\n== 15쌍 ΔE00 전표: %s ==' % name)
    print('쌍   정상   제1색각 제2색각 제3색각  최소')
    d = {k: dict((pp, v) for v, pp in res[k]) for k in res}
    for a, b in itertools.combinations(KEYS, 2):
        pp = a + b; vals = [d[k][pp] for k in ['normal', 'protan', 'deutan', 'tritan']]
        print('%s  %6.1f %7.1f %7.1f %7.1f %6.1f' % (pp, *vals, min(vals)))

def overprint_check(p, alpha=0.72):
    # 장식 가장자리 반투명 곱하기(multiply) 겹침 → 결과 = 아랫색 × (1-α + α·윗색) (선형 근사, 채널별)
    print('\n== 장식 오버프린트(곱하기, 불투명도 %.2f) 겹침색 ↔ 윗색·아랫색 ΔE00 (정상 시각) ==' % alpha)
    print('윗/아래  겹침색    ↔윗색  ↔아랫색  가장 가까운 잉크(ΔE)')
    worst = 99
    for top, bot in itertools.permutations(KEYS, 2):
        t, b = hex2rgb(p['inks'][top]), hex2rgb(p['inks'][bot])
        mix = [bb * (1 - alpha + alpha * tt) for tt, bb in zip(t, b)]
        mh = '#%02x%02x%02x' % tuple(round(c * 255) for c in mix)
        lm = lab([lin(c) for c in mix])
        dt = de2000(lm, lab([lin(c) for c in t])); db = de2000(lm, lab([lin(c) for c in b]))
        near = min(((de2000(lm, lab([lin(c) for c in hex2rgb(p['inks'][k])])), k) for k in KEYS))
        worst = min(worst, dt)
        print('%s/%s   %s  %6.1f  %6.1f   %s(%.1f)' % (top, bot, mh, dt, db, near[1], near[0]))
    print('겹침색 ↔ 윗색 ΔE 최소 %.1f → 겹침색은 칸 중앙(윗색 불투명)과 구별됨, 판독 기준은 중앙면' % worst)

def edge_area(cell=44, edge=3):
    inner = (cell - 2 * edge) ** 2
    print('\n== 가장자리 띠 면적: 칸 %dpx, 띠 %dpx → 중앙 불투명 면 %.1f%%, 띠 %.1f%% ==' % (
        cell, edge, inner / cell ** 2 * 100, 100 - inner / cell ** 2 * 100))

def text_report():
    print('\n== 글자/배경 전 조합 WCAG 대비 (본문 ≥ 4.5, 큰 글자·UI ≥ 3) ==')
    print('글자 \\ 배경  ' + '  '.join('%-10s' % b for b in BGS))
    for t, th in TEXT.items():
        row = []
        for b, bh in BGS.items():
            if th == bh: row.append('%-10s' % '-'); continue
            v = cr(th, bh); row.append('%-10s' % ('%.2f%s' % (v, '' if v >= 4.5 else ' 미달')))
        print('%-11s ' % t + '  '.join(row))
    print('※ 미달 = 4.5 미만 = 해당 조합 사용 금지 (토큰 문서 표에 명기)')
    print('\n== 판 내부 (안B) ==')
    for a, b in [('plate(판 바탕·틈)', 'blank'), ('blank', 'plate-line(빈칸 점선)'), ('plate(판 바탕·틈)', 'plate-line(빈칸 점선)')]:
        print('%s ↔ %s: %.2f' % (a, b, cr(PLATE[a], PLATE[b])))
    print('paper ↔ plate (판 외곽 경계): %.2f' % cr(BGS['paper'], PLATE['plate(판 바탕·틈)']))
    print('강조 노랑 #ffd54a ↔ plate: %.2f / ↔ paper: %.2f' % (cr('#ffd54a', PLATE['plate(판 바탕·틈)']), cr('#ffd54a', BGS['paper'])))
    print('열쇠 강조 이중 고리(안B): 바깥 surface #fffdf8 ↔ plate %.2f / 안쪽 ink 고리 ↔ 6색 최소 %.2f' % (cr('#fffdf8', PLATE['plate(판 바탕·틈)']), min(cr('#1d1b18', h) for h in PALETTES['안B 먹판 형광 (추천)']['inks'].values())))
    print('포커스 링 #1f64d8 ↔ paper: %.2f / ↔ surface: %.2f' % (cr('#1f64d8', BGS['paper']), cr('#1f64d8', BGS['surface'])))

def chain_bloom_copy():
    print('\n== 대조군 사본 chain-bloom-tokens.html 판 위 요소 ↔ 빈칸 #2b2824 (기준 3) ==')
    items = [('먹물 알 K #f4efe4', '#f4efe4'), ('누른 칸 표식 --tap-mark #f4efe4', '#f4efe4'), ('빈칸 축소 표식 #8f877a', '#8f877a'),
             ('R #ff3d6e', '#ff3d6e'), ('B #4a86ff', '#4a86ff'), ('Y #fff04a', '#fff04a'), ('G #2fd6b0', '#2fd6b0'),
             ('(원본) 누른 칸 표식 ink #1d1b18', '#1d1b18')]
    for n, h in items:
        v = cr(h, '#2b2824'); print('%-34s %.2f %s' % (n, v, '통과' if v >= 3 else '미달'))
    print('(원본 대비) 원본 빈칸 #e9e1cf ↔ ink 표식 %.2f / ↔ 원본 Y #e9b720 %.2f' % (cr('#1d1b18', '#e9e1cf'), cr('#e9b720', '#e9e1cf')))


def ring_check(p, thr_cr=3.0, thr_de=10.0):
    # 방울 링(덮인 방울 색 = 링색) ↔ 윗색(칸 면) 30 순서쌍: WCAG 대비 + 정상·제1·제2·제3색각 ΔE00
    print('\n== 방울 링 색 ↔ 윗색 30 순서쌍 (안B, 대비 기준 %.1f / ΔE00 주의 기준 %.1f) ==' % (thr_cr, thr_de))
    print('링/윗색  대비    정상   제1   제2   제3   최소ΔE  판정')
    kinds = ['normal', 'protan', 'deutan', 'tritan']
    labs = {kd: {k: lab(sim(p['inks'][k], kd)) for k in KEYS} for kd in kinds}
    mins = {'cr': (99, ''), 'normal': (99, ''), 'protan': (99, ''), 'deutan': (99, ''), 'tritan': (99, '')}
    risky = []
    n = 0
    for ring, top in itertools.permutations(KEYS, 2):
        n += 1
        c = cr(p['inks'][ring], p['inks'][top])
        ds = [de2000(labs[kd][ring], labs[kd][top]) for kd in kinds]
        if c < mins['cr'][0]: mins['cr'] = (c, ring + '/' + top)
        for kd, d in zip(kinds, ds):
            if d < mins[kd][0]: mins[kd] = (d, ring + '/' + top)
        flag = []
        if c < thr_cr: flag.append('대비<%.0f' % thr_cr)
        if min(ds[1:]) < thr_de: flag.append('ΔE<%.0f' % thr_de)
        if flag: risky.append((ring + '/' + top, c, min(ds[1:]), ','.join(flag)))
        print('%s/%s    %5.2f  %5.1f %5.1f %5.1f %5.1f  %5.1f   %s' % (ring, top, c, *ds, min(ds[1:]), ' '.join(flag) if flag else '양호'))
    print('순서쌍 수: %d (대비·ΔE00 은 대칭 → 고유값 15쌍)' % n)
    print('최소: 대비 %.2f (%s) / 정상 %.1f (%s) / 제1 %.1f (%s) / 제2 %.1f (%s) / 제3 %.1f (%s)' % (
        mins['cr'][0], mins['cr'][1], mins['normal'][0], mins['normal'][1], mins['protan'][0], mins['protan'][1],
        mins['deutan'][0], mins['deutan'][1], mins['tritan'][0], mins['tritan'][1]))
    print('위험 순서쌍 %d개:' % len(risky))
    for r in risky: print('  %s  대비 %.2f  색각최소ΔE %.1f  %s' % r)
    print('보완 분리선: 링과 칸 면 사이 --outline #1d1b18 1px → 6색 ↔ 분리선 최소 %.2f' % min(cr('#1d1b18', h) for h in p['inks'].values()))
    print('링 ↔ 판 바탕 plate #1d1b18 최소 %.2f / ↔ 빈칸 #2b2824 최소 %.2f' % (
        min(cr('#1d1b18', h) for h in p['inks'].values()), min(cr('#2b2824', h) for h in p['inks'].values())))
    print('아이콘 판 --icon-plate #aab4bd ↔ fg #1d1b18 %.2f / ↔ paper #f4efe4 %.2f / ↔ plate %.2f' % (
        cr('#aab4bd', '#1d1b18'), cr('#aab4bd', '#f4efe4'), cr('#aab4bd', '#1d1b18')))

if __name__ == '__main__':
    print('m2_contrast.py 실행 출력 (2026-12-08)')
    selftest()
    allres = {}
    for n, p in PALETTES.items():
        allres[n] = palette_report(n, p)
    for n in PALETTES:
        pair_table(n, allres[n])
    print('\n== 팔레트 비교 요약 (15쌍 ΔE00 최소) ==')
    print('팔레트                 정상  제1  제2  제3  대비최소')
    for n, p in PALETTES.items():
        r = allres[n]
        wc = 99
        for k in KEYS:
            h = p['inks'][k]
            s = p['sym_dark'] if p['sym_rule'] == 'dark' else (p['sym_light'] if cr(h, p['sym_light']) >= cr(h, p['sym_dark']) else p['sym_dark'])
            wc = min(wc, cr(h, p['blank']), cr(h, p['outline']), cr(h, s))
        print('%-20s %5.1f %4.1f %4.1f %4.1f  %.2f' % (n, *[r[k][0][0] for k in ['normal', 'protan', 'deutan', 'tritan']], wc))
    overprint_check(PALETTES['안B 먹판 형광 (추천)'])
    edge_area(44, 3)
    edge_area(44, 2)
    text_report()
    chain_bloom_copy()
    ring_check(PALETTES['안B 먹판 형광 (추천)'])
