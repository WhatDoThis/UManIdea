# -*- coding: utf-8 -*-
"""확산 모양별 수율 (질문 9): 십자(cross), 십자 2칸(cross2), 3x3 블록(block3).
실행: python docs/80_gameplay/tools/gen_shapes.py > docs/80_gameplay/tools/output/gen_shapes.txt
한 판에는 한 모양만(03 3.2). 판별은 모양을 인자로 받는 같은 함수(gen_core) -> 모양별 대조 테스트는 gen_test.py
"""
import random
import sys
import time

sys.dont_write_bytecode = True
from gen_core import check_board, random_seq

SEED = 20261801
N = 30000

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("모양 | 격자·K | 무작위 | 전 색 노출 | 위치 유일 | 무추측 불통과 | 필요 0 | 필요 1 이상 | 필요 2 이상 | 덮인 비율 평균(유일) | 1만 판당 초")
    for shape in ("cross", "cross2", "block3"):
        for n, k in ((5, 6), (6, 6), (7, 6), (8, 6)):
            rng = random.Random(SEED + n * 10 + k)
            t0 = time.perf_counter()
            vis = uniq = fail = n0 = n1 = n2 = 0
            cov = 0.0
            for _ in range(N):
                b = check_board(n, k, random_seq(n, k, rng), shape)
                if not b:
                    continue
                vis += 1
                if not b["unique"]:
                    continue
                uniq += 1
                cov += b["covered"] / (n * n)
                if not b["solved"]:
                    fail += 1
                    continue
                n0 += b["need"] == 0
                n1 += b["need"] >= 1
                n2 += b["need"] >= 2
            el = time.perf_counter() - t0
            print(f"{shape} | {n}x{n}·{k} | {N} | {vis} | {uniq} ({uniq / N:.1%}) | {fail} | {n0} | {n1} ({n1 / N:.2%} of 무작위, "
                  f"{n1 / max(1, uniq):.1%} of 유일) | {n2} | {cov / max(1, uniq):.0%} | {el / N * 10000:.1f}", flush=True)
