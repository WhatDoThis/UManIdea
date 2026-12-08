# -*- coding: utf-8 -*-
"""사양별 수율과 생성 시간 실측 (질문 2·6·12).
실행: python docs/80_gameplay/tools/gen_yield.py > docs/80_gameplay/tools/output/gen_yield.txt
통과 = 전 색 노출 + 위치 유일(전수 탐색) + 무추측 풀이기 통과 + 사양 조건 (+ 덮인 칸 비율 상한 85% 를 건 경우와 뺀 경우)
분모 2종: 무작위 판 수, 위치 유일 판 수. 시드 2개. 95% 구간 = 윌슨 구간(무작위 대비)
시간 = 그 사양·시드의 무작위 판 생성 + 전체 판별에 든 벽시계 시간 / 통과 판 수 (단일 프로세스)
"""
import math
import random
import sys
import time

sys.dont_write_bytecode = True
from gen_core import check_board, random_seq

SEEDS = (20261401, 20261402)
SPECS = [  # (n, k, 시드당 무작위 판 수)
    (3, 1, 20000), (3, 2, 20000), (4, 2, 20000), (4, 3, 20000), (4, 4, 50000), (4, 5, 100000), (4, 6, 100000),
    (5, 3, 50000), (5, 4, 100000), (5, 5, 150000), (5, 6, 150000), (6, 5, 100000), (6, 6, 150000), (7, 6, 100000),
]
CONDS = [
    ("기본(조건 없음)", lambda need, d: True),
    ("필요 0", lambda need, d: need == 0),
    ("필요 1 이상", lambda need, d: need >= 1),
    ("필요 1 이상 + 층 4 이상", lambda need, d: need >= 1 and d >= 4),
    ("필요 2 이상", lambda need, d: need >= 2),
    ("필요 3 이상", lambda need, d: need >= 3),
]
CAP = 0.85


def wilson(x, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = x / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), c + h


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    T = time.perf_counter()
    print("# 줄 형식: 사양 | 시드 | 무작위 | 전 색 노출 | 위치 유일 | 무추측 불통과 | 소요(초) | 조건별 통과(상한 없음 / 상한 85%)")
    pooled = {}
    for n, k, trials in SPECS:
        for seed in SEEDS:
            rng = random.Random(seed * 100 + n * 10 + k)
            t0 = time.perf_counter()
            vis = uniq = fail = 0
            cnt = [[0, 0] for _ in CONDS]
            for _ in range(trials):
                seq = random_seq(n, k, rng)
                b = check_board(n, k, seq)
                if not b:
                    continue
                vis += 1
                if not b["unique"]:
                    continue
                uniq += 1
                if not b["solved"]:
                    fail += 1
                    continue
                capped = b["covered"] / (n * n) <= CAP
                for i, (_, f) in enumerate(CONDS):
                    if f(b["need"], b["depth"]):
                        cnt[i][0] += 1
                        cnt[i][1] += capped
            el = time.perf_counter() - t0
            print(f"{n}x{n}·{k} | {seed} | {trials} | {vis} | {uniq} | {fail} | {el:.1f} | "
                  + " ; ".join(f"{name} {a}/{c}" for (name, _), (a, c) in zip(CONDS, cnt)), flush=True)
            P = pooled.setdefault((n, k), {"trials": 0, "uniq": 0, "fail": 0, "sec": 0.0, "cnt": [[0, 0] for _ in CONDS]})
            P["trials"] += trials
            P["uniq"] += uniq
            P["fail"] += fail
            P["sec"] += el
            for i in range(len(CONDS)):
                P["cnt"][i][0] += cnt[i][0]
                P["cnt"][i][1] += cnt[i][1]
    print()
    print("# 두 시드 합산. 칸: 통과 판 수 | 무작위 대비 % [95% 구간] | 유일 대비 % | 1판당 초(상한 없음) | 상한 85% 건 통과 수")
    for (n, k), P in pooled.items():
        print(f"== {n}x{n}·{k}: 무작위 {P['trials']} | 위치 유일 {P['uniq']} ({P['uniq'] / P['trials']:.1%}) | 무추측 불통과 {P['fail']}"
              f" | 소요 {P['sec']:.1f}초 | 무작위 1판 판별 {P['sec'] / P['trials'] * 1e6:.0f}µs")
        for (name, _), (a, c) in zip(CONDS, P["cnt"]):
            lo, hi = wilson(a, P["trials"])
            per = P["sec"] / a if a else float("inf")
            print(f"   {name}: {a} | {a / P['trials']:.3%} [{lo:.3%}, {hi:.3%}] | {a / P['uniq'] if P['uniq'] else 0:.2%}"
                  f" | {per:.4f}초/판 | 상한 85%: {c} ({c / P['trials']:.3%}, 빠짐 {a - c})")
    print(f"전체 소요 {time.perf_counter() - T:.1f}초")
