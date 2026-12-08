# 목적: 디자인 토큰 대비비(WCAG 2.x) + 색각 모의(Machado 2009, 심도 1.0) + CIEDE2000 색차 계산
# 실행: python -I -X utf8 contrast_cvd.py > output/contrast_cvd.txt  (외부 의존 0, 표준 라이브러리만)
import math, itertools, sys

def s2l(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def l2s(v):
    v = min(1, max(0, v))
    return round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
def rgb(h): return [int(h[i:i+2], 16) for i in (1, 3, 5)]
def lin(h): return [s2l(c) for c in rgb(h)]
def lum_lin(v): return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
def lum(h): return lum_lin(lin(h))
def cr(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)

# Machado, Oliveira, Fernandes 2009, severity 1.0 (선형 RGB에 적용)
M = {
 'P': [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
 'D': [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
 'T': [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}
def sim(h, k):
    if k == 'N': return h
    v = lin(h); m = M[k]
    o = [sum(m[i][j] * v[j] for j in range(3)) for i in range(3)]
    return '#%02x%02x%02x' % tuple(l2s(x) for x in o)

def lab(h):
    r, g, b = lin(h)
    X = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    Y = (0.2126 * r + 0.7152 * g + 0.0722 * b)
    Z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1/3) if t > 216/24389 else (24389/27 * t + 16) / 116
    fx, fy, fz = f(X), f(Y), f(Z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)
def de2000(h1, h2):
    L1, a1, b1 = lab(h1); L2, a2, b2 = lab(h2)
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2); Cm = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cm**7 / (Cm**7 + 25**7)))
    a1p, a2p = a1 * (1 + G), a2 * (1 + G)
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360; h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dL = L2 - L1; dC = C2p - C1p
    dh = 0 if C1p * C2p == 0 else (h2p - h1p if abs(h2p - h1p) <= 180 else h2p - h1p - 360 if h2p > h1p else h2p - h1p + 360)
    dH = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dh / 2))
    Lm = (L1 + L2) / 2; Cmp = (C1p + C2p) / 2
    if C1p * C2p == 0: hm = h1p + h2p
    elif abs(h1p - h2p) <= 180: hm = (h1p + h2p) / 2
    else: hm = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    T = 1 - 0.17*math.cos(math.radians(hm-30)) + 0.24*math.cos(math.radians(2*hm)) + 0.32*math.cos(math.radians(3*hm+6)) - 0.20*math.cos(math.radians(4*hm-63))
    dth = 30 * math.exp(-((hm - 275) / 25) ** 2)
    Rc = 2 * math.sqrt(Cmp**7 / (Cmp**7 + 25**7))
    Sl = 1 + 0.015 * (Lm - 50)**2 / math.sqrt(20 + (Lm - 50)**2); Sc = 1 + 0.045 * Cmp; Sh = 1 + 0.015 * Cmp * T
    Rt = -math.sin(math.radians(2 * dth)) * Rc
    return math.sqrt((dL/Sl)**2 + (dC/Sc)**2 + (dH/Sh)**2 + Rt*(dC/Sc)*(dH/Sh))

PAL = {
 # 안 A = 동결 프로토타입 값 그대로 (overpaint-order-e00-712770.html :root·COLOR)
 'A_frozen': dict(R='#d6453a', B='#2c6bd6', Y='#e9b720', G='#2a9a63', P='#8552c4', O='#ee8427',
                  page='#f4efe4', surface='#ffffff', tray='#cfc6b2', blank='#ece5d4', ink='#1d1b18', soft='#6b6457',
                  line='#cfc6b2', warn='#b3261e', ok='#1f6f43', note='#feedba'),
 # 안 B = 촉감 장난감 (권장). 잉크 6색 = 후보 격자 탐색으로 색각 3형 최소 ΔE00 최대화 + 기호/숫자 글자 4.5 이상 조건
 'B_toy':    dict(R='#b8322a', B='#2450b8', Y='#f7cf2a', G='#11866a', P='#d06fd0', O='#e86a1c',
                  page='#e8ecf1', surface='#ffffff', tray='#d5dce5', blank='#f8f9fb', ink='#1a1c24', soft='#4a5263',
                  line='#7d8696', warn='#b3261e', ok='#1f6f43', note='#fff1b8'),
}
WHITE = '#ffffff'
TEXT_PAIRS = [  # (용도, 전경 키, 배경 키, 기준)
 ('본문', 'ink', 'page', 4.5), ('본문(판넬)', 'ink', 'surface', 4.5), ('본문(판 받침)', 'ink', 'tray', 4.5),
 ('보조 글자', 'soft', 'page', 4.5), ('보조 글자(판넬)', 'soft', 'surface', 4.5), ('보조 글자(판 받침)', 'soft', 'tray', 4.5),
 ('주 버튼 글자', WHITE, 'ink', 4.5), ('빈칸 위 불일치 기호', 'ink', 'blank', 4.5),
 ('경고 글자', 'warn', 'page', 4.5), ('경고 글자(판넬)', 'warn', 'surface', 4.5),
 ('성공 글자', 'ok', 'page', 4.5), ('성공 글자(판넬)', 'ok', 'surface', 4.5), ('알림 상자 글자', 'ink', 'note', 4.5),
]
def col(p, k): return k if k.startswith('#') else p[k]
def on(bg, ink):  # 칸 색 위 글자·기호색: 흰색·잉크 중 대비 큰 쪽 (symbols.js inkOn 과 같은 규칙)
    return (WHITE, cr(bg, WHITE)) if cr(bg, WHITE) >= cr(bg, ink) else (ink, cr(bg, ink))
INKS = 'RBYGPO'
def report(name):
    p = PAL[name]
    print('==', name)
    print('[글자 대비] 용도 | 전경 | 배경 | 대비 | 판정')
    for u, f, b, th in TEXT_PAIRS:
        v = cr(col(p, f), col(p, b))
        print(f"  {u} | {col(p,f)} | {col(p,b)} | {v:.2f} | {'통과' if v >= th else '미달'}")
    print('[잉크 6색] 색 | hex | 칸↔빈칸 | 칸↔잉크 외곽선 | 칸↔판 받침 | 기호·숫자색 | 기호·숫자 대비')
    for k in INKS:
        fg, v = on(p[k], p['ink'])
        print(f"  {k} | {p[k]} | {cr(p[k],p['blank']):.2f} | {cr(p[k],p['ink']):.2f} | {cr(p[k],p['tray']):.2f} | {fg} | {v:.2f}")
    print(f"  잉크↔빈칸 {cr(p['ink'],p['blank']):.2f} / 외곽선(line)↔page {cr(p['line'],p['page']):.2f} / 빈칸↔판 받침 {cr(p['blank'],p['tray']):.2f}")
    print('칸↔칸 대비비 (최소 3쌍)')
    pairs = sorted(((cr(p[a], p[b]), a+b) for a, b in itertools.combinations(INKS, 2)))
    print('  ', ', '.join(f'{n} {v:.2f}' for v, n in pairs[:5]))
    for k in 'NPDT':
        s = {c: sim(p[c], k) for c in INKS}
        d = sorted(((de2000(s[a], s[b]), a+b) for a, b in itertools.combinations(INKS, 2)))
        n_lt = sum(1 for v, _ in d if v < 10)
        print(f"  {k} 모의색 {' '.join(c+s[c] for c in INKS)}")
        print(f"     ΔE00 최소 {d[0][1]} {d[0][0]:.1f} / {d[1][1]} {d[1][0]:.1f} / {d[2][1]} {d[2][0]:.1f} / 10 미만 쌍 {n_lt}")
        bl = sim(p['blank'], k)
        print(f"     칸↔빈칸 대비(모의) {' '.join(f'{c}{cr(s[c], bl):.2f}' for c in INKS)}")

if __name__ == '__main__':
    for name in (sys.argv[1:] or PAL): report(name)
