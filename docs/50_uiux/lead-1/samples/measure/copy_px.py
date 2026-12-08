# 문구 폭 측정 (검수 2회차 Q8, UI/UX 부서장 2026-12-08)
# 방법: PIL ImageFont.getlength, 한 = Malgun Gothic (malgun.ttf), 영 = Segoe UI (segoeui.ttf)
# 형식별 크기·상한: 본문 16 = 16px/328, 본문 2줄 = 16px/590, 보조 14 = 14px/328, 제목 18 = 18px/328, 반폭 버튼 = 16px/142, 전폭 버튼 = 16px/296
# 자리표시자 최악값: 숫자 = "10", {color} = 보라/purple, {sym} = 점 네 개/four dots
# 실행: python -I copy_px.py <ux-copy.md>  → 키별 "한 / 영 ≤ 상한" 출력 (표 열 = 한국어·영어·형식 자동 판별)
import re, sys
from PIL import ImageFont
FK = 'C:/Windows/Fonts/malgun.ttf'; FE = 'C:/Windows/Fonts/segoeui.ttf'
FMT = {'본문 16': (16, 328), '본문 2줄': (16, 590), '보조 14': (14, 328), '제목 18': (18, 328), '반폭 버튼': (16, 142), '전폭 버튼': (16, 296)}
SUBK = {'{color}': '보라', '{sym}': '점 네 개'}; SUBE = {'{color}': 'purple', '{sym}': 'four dots'}
_f = {}
def font(p, z):
    if (p, z) not in _f: _f[(p, z)] = ImageFont.truetype(p, z)
    return _f[(p, z)]
def fill(t, sub):
    for a, b in sub.items(): t = t.replace(a, b)
    return re.sub(r'\{[a-zA-Z]+\}', '10', t)
def measure(ko, en, fmt='본문 16'):
    z, lim = FMT.get(fmt, (16, 328))
    return round(font(FK, z).getlength(fill(ko, SUBK))), round(font(FE, z).getlength(fill(en, SUBE))), lim
if __name__ == '__main__':
    for ln in open(sys.argv[1], encoding='utf-8'):
        m = re.match(r'^\| `([a-z][\w.]+)` \|(.*)$', ln)
        if not m: continue
        c = [x.strip() for x in m.group(2).strip('|').split('|')]
        fmt = next((x for x in c if x in FMT), '본문 16')
        hangul = [x for x in c if re.search('[가-힣]', x) and x not in FMT]
        if len(hangul) < 1 or len(c) < 3: continue
        ko = hangul[-1] if len(hangul) > 1 and '·' in hangul[0] else hangul[0]
        en = c[c.index(ko) + 1] if c.index(ko) + 1 < len(c) else ''
        a, b, lim = measure(ko, en, fmt)
        print(f'{m.group(1)}\t{a} / {b} <= {lim}\t{"OK" if max(a, b) <= lim else "OVER"}')
