# -*- coding: utf-8 -*-
"""6색 견본의 명도 대비와 색각 모의 변환 뒤 색 간 거리 계산 (표준 라이브러리만 사용).
실행: python color_check.py
- 대비: WCAG 2.x 상대 휘도 식 (L1+0.05)/(L2+0.05)
- 색각 모의: Machado·Oliveira·Fernandes(2009) 심도 1.0 행렬을 선형 RGB 에 적용
  (행렬 값은 기억에 의존해 옮긴 것. 원문 재열람 없음 → 문서에 [미확인] 표기)
- 거리: CIE76 dE (CIELAB, D65)
"""
import itertools, json, sys

PALETTE = {
    "R": "#D62839", "B": "#17408A", "Y": "#FBE066",
    "G": "#4FBF7F", "P": "#C48AE0", "O": "#EE7B1E", "K": "#2A2D34",
}
INK_DARK, INK_LIGHT, PAPER = "#1B1E28", "#FFFFFF", "#F6F7F3"
SIM = {
    "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "tritan": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}

def hex2rgb(h):
    h = h.lstrip("#"); return [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
def lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def unlin(c):
    c = min(1, max(0, c)); return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
def rgb2hex(rgb): return "#" + "".join("%02X" % round(unlin(c) * 255) for c in rgb)
def lum(h): r, g, b = [lin(c) for c in hex2rgb(h)]; return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b):
    la, lb = lum(a), lum(b); return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)
def simulate(h, kind):
    v = [lin(c) for c in hex2rgb(h)]
    if kind == "normal": return h.upper()
    if kind == "gray":
        y = lum(h); return rgb2hex([y, y, y])
    m = SIM[kind]; return rgb2hex([sum(m[i][j] * v[j] for j in range(3)) for i in range(3)])
def lab(h):
    r, g, b = [lin(c) for c in hex2rgb(h)]
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = (0.2126729 * r + 0.7151522 * g + 0.0721750 * b)
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return (116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z)))
def de(a, b): return sum((p - q) ** 2 for p, q in zip(lab(a), lab(b))) ** 0.5

def report(keys):
    out = {"contrast": {}, "sim": {}, "pairs": {}}
    for k in keys:
        h = PALETTE[k]
        cd, cl = contrast(h, INK_DARK), contrast(h, INK_LIGHT)
        out["contrast"][k] = {"hex": h, "dark": round(cd, 2), "light": round(cl, 2),
                              "use": "dark" if cd >= cl else "light", "paper": round(contrast(h, PAPER), 2)}
    for kind in ["normal", "protan", "deutan", "tritan", "gray"]:
        sim = {k: simulate(PALETTE[k], kind) for k in keys}
        out["sim"][kind] = sim
        ds = sorted((round(de(sim[a], sim[b]), 1), a + "-" + b) for a, b in itertools.combinations(keys, 2))
        out["pairs"][kind] = {"min": ds[0], "all": ds}
    return out

if __name__ == "__main__":
    keys = sys.argv[1] if len(sys.argv) > 1 else "RBYGPO"
    r = report(list(keys))
    print("== 대비 (기호색 대비 / 종이 대비) ==")
    for k, v in r["contrast"].items(): print(k, v)
    for kind, sim in r["sim"].items():
        print("==", kind, sim)
        print("   최소 dE76:", r["pairs"][kind]["min"], "| 하위 4쌍:", r["pairs"][kind]["all"][:4])
