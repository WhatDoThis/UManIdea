# -*- coding: utf-8 -*-
"""8팀 수치 대표값 재실행 대조 (팀원 m06). gen_yield.py 와 같은 시드·난수 순서로 5×5·4·5×5·6 한 시드만 재계산.
실행: python docs/10_idea/fun-audit/members/tools/rerun_check.py > docs/10_idea/fun-audit/members/tools/output/rerun_check.txt
대조 대상: docs/80_gameplay/tools/output/gen_yield.txt 의 '5x5·4 | 20261401' 줄, '5x5·6 | 20261401' 줄
"""
import os, random, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "80_gameplay", "tools")))
import gen_core as G  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
for n, k, trials in ((5, 4, 100000), (5, 6, 150000)):
    seed = 20261401
    rng = random.Random(seed * 100 + n * 10 + k)
    t0 = time.perf_counter()
    vis = uniq = need0 = need1 = 0
    for _ in range(trials):
        b = G.check_board(n, k, G.random_seq(n, k, rng))
        if not b:
            continue
        vis += 1
        if not b["unique"]:
            continue
        uniq += 1
        need0 += b["need"] == 0
        need1 += b["need"] >= 1
    print(f"{n}x{n}·{k} | {seed} | 무작위 {trials} | 전 색 노출 {vis} | 위치 유일 {uniq} | need 0 {need0} | need≥1 {need1}"
          f" | 유일 중 need 0 비율 {need0 / uniq:.2%} | {time.perf_counter() - t0:.1f}초")
