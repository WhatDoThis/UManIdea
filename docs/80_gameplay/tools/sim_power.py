# -*- coding: utf-8 -*-
"""5명·10명 표본의 판별력 (질문 1·15 근거). 이항분포 정확 계산, 표준 라이브러리만.

실행: python docs/80_gameplay/tools/sim_power.py  → output/sim_power.txt
가정: 참가자(또는 판) 응답이 서로 독립이고 참 비율 p 가 같음. 실제 사람 응답은 이 가정을 어길 수 있음 [한계]
판정 절차: 03_concept 10.2.4 (1차 5명에서 해당 → 재시험, 누적 10명에서 해당 → 재시험, 재시험은 새 참가자로 같은 절차 1회)
"""
import os
import sys
from math import comb

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "sim_power.txt")
PS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)


def pmf(n, k, p):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def p_ge(n, k, p):
    return sum(pmf(n, j, p) for j in range(k, n + 1))


def two_stage_pass(p, bad5, bad10):
    """1차 5명 + 2차 5명. bad5(k)/bad10(k): 해당(불합격) 여부. 반환: 한 번의 절차로 합격할 확률"""
    tot = 0.0
    for a in range(6):
        if bad5(a):
            continue
        for b in range(6):
            if not bad10(a + b):
                tot += pmf(5, a, p) * pmf(5, b, p)
    return tot


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    L = ["# sim_power.py 출력 (명령: python docs/80_gameplay/tools/sim_power.py)", "",
         "## 1. 기준별 '해당' 확률 (참 비율 p 일 때)",
         "| 기준 | 표본 | 해당 조건 | " + " | ".join(f"p={p:.1f}" for p in PS) + " |"]
    crit = (("60% 이상 (E1-1)", 5, lambda k: k >= 3), ("60% 이상 (E1-1)", 10, lambda k: k >= 6),
            ("40% 이하 (E1-2, 문 3 예)", 5, lambda k: k <= 2), ("40% 이하 (E1-2, 문 3 예)", 10, lambda k: k <= 4),
            ("50% 이상 (E8-1, 조건 나 판)", 5, lambda k: k >= 3), ("50% 이상 (E8-1, 조건 나 판)", 10, lambda k: k >= 5),
            ("20% 이상 (E10)", 10, lambda k: k >= 2), ("40% 이상 (E11)", 10, lambda k: k >= 4),
            ("60% 이상 (E12-1, 일 3판 x 5명 = 15판)", 15, lambda k: k >= 9),
            ("40% 이하 (E12-2, 문 3 예 5명)", 5, lambda k: k <= 2))
    for name, n, f in crit:
        cond = [k for k in range(n + 1) if f(k)]
        rng = f"{min(cond)}~{max(cond)}명(판)"
        L.append(f"| {name} | {n} | {rng} | " + " | ".join(f"{sum(pmf(n, k, p) for k in cond) * 100:5.1f}%" for p in PS) + " |")
    L += ["", "## 2. E1 한 번의 절차(1차 5 + 누적 10)로 합격할 확률과 재시험 포함 최종 합격 확률",
          "| 기준 | p(해당 쪽 응답 비율) | 1회 절차 합격 | 재시험 1회 포함 합격 |"]
    for name, b5, b10 in (("E1-1 반복 해당 60% 이상", lambda k: k >= 3, lambda k: k >= 6),
                          ("E1-2 문 3 '아니오' 쪽 (예 40% 이하 = 아니오 60% 이상)", lambda k: k >= 3, lambda k: k >= 6)):
        for p in PS:
            one = two_stage_pass(p, b5, b10)
            L.append(f"| {name} | {p:.1f} | {one * 100:5.1f}% | {(one + (1 - one) * one) * 100:5.1f}% |")
    L += ["", "- 읽는 법: p = 0.4 는 '참으로 40% 가 해당'. 기준선 60% 바로 아래인데도 1차 5명에서 불합격이 나는 확률이 표 1 의 값"]
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))
