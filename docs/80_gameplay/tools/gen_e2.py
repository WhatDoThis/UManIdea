# -*- coding: utf-8 -*-
"""E2 재현 확인 (03 10.2.1): 5x5·방울 6 무작위 6,000판, 1팀과 다른 시드 3개.
실행: python docs/80_gameplay/tools/gen_e2.py > docs/80_gameplay/tools/output/gen_e2.txt
(가) 1팀 스크립트 board_check.survey 를 수정 없이 import 해 새 시드로 실행 (같은 스크립트, 다른 시드)
(나) 8팀 구현(gen_core, 무추측 풀이기 전체)으로 같은 시드 재계산 -> 두 구현 값 대조
값 1 = 조건 통과(순서 추론 필요 색 1 이상) / 위치 유일, 값 2 = 깊이 1 귀류(무추측)로 안 풀림 / 조건 통과,
값 3 = 필요 색 2 이상 / 조건 통과. 참고선: 값 1 >= 1%, 값 2 < 20%, 값 3 > 0%
"""
import io
import os
import random
import sys
import time
from contextlib import redirect_stdout

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(1, os.path.join(HERE, "..", "..", "10_idea", "tools"))
import board_check as BC  # noqa: E402
from gen_core import check_board, random_seq  # noqa: E402

SEEDS = (20261301, 20261302, 20261303)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("시드 | 구현 | 무작위 | 위치 유일 | 조건 통과 | 2 이상 | 무추측 불통과 | 값 1 | 값 2 | 값 3 | 판정 | 소요(초)")
    for seed in SEEDS:
        t0 = time.perf_counter()
        buf = io.StringIO()
        with redirect_stdout(buf):
            BC.survey(5, 6, 6000, random.Random(seed))
        t1 = time.perf_counter() - t0
        line = buf.getvalue().strip()
        print(f"# 1팀 survey 원출력 (시드 {seed}): {line}")
        t0 = time.perf_counter()
        rng = random.Random(seed)
        uniq = need1 = need2 = fail = 0
        for _ in range(6000):
            b = check_board(5, 6, random_seq(5, 6, rng))
            if not b or not b["unique"]:
                continue
            uniq += 1
            if b["need"] >= 1:
                need1 += 1
                need2 += b["need"] >= 2
                fail += not b["solved"]
        v1, v2, v3 = need1 / uniq, fail / need1, need2 / need1
        ok = v1 >= 0.01 and v2 < 0.20 and v3 > 0
        print(f"{seed} | 8팀 gen_core | 6000 | {uniq} | {need1} | {need2} | {fail} | {v1:.1%} | {v2:.1%} | {v3:.1%}"
              f" | {'참고선 안' if ok else '참고선 밖'} | 1팀 {t1:.1f} / 8팀 {time.perf_counter() - t0:.1f}")
