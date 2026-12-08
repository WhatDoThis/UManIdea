# -*- coding: utf-8 -*-
"""깊이 2 이상이 필요한 판(유일해인데 무추측 풀이기 불통과) 탐색.
실행: python docs/80_gameplay/tools/gen_depth2.py > docs/80_gameplay/tools/output/gen_depth2.txt
시드 고정. 사양별 무작위 판을 만들어 '위치 유일 + 무추측 불통과' 판을 찾고, solve_depth2 로 풀리는지 분류."""
import os
import random
import sys
import time

sys.dont_write_bytecode = True
from gen_core import (check_board, fog_full_boards, apply_mask, random_seq, rows_of, seq_text, solve_depth2,
                      solve_noguess)

SEED = 20261231
SPECS = [(4, 5, 300000), (4, 6, 400000), (5, 6, 300000), (5, 5, 150000), (6, 6, 150000), (3, 4, 100000), (4, 4, 100000), (3, 5, 100000)]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.perf_counter()
    tot_need = tot_fail = 0
    for n, k, trials in SPECS:
        rng = random.Random(SEED + n * 10 + k)
        uniq = need = fail = 0
        shown = 0
        d2 = 0
        for no in range(1, trials + 1):
            seq = random_seq(n, k, rng)
            b = check_board(n, k, seq)
            if not b or not b["unique"]:
                continue
            uniq += 1
            if b["need"] >= 1:
                need += 1
                if not b["solved"]:
                    fail += 1
                    ok2 = solve_depth2(n, b["g"], k)
                    d2 += ok2
                    if shown < 3:
                        shown += 1
                        print(f"  불통과 판 {n}x{n}·{k} 시드 {SEED + n * 10 + k} #{no} | need {b['need']} | 최대 층 {b['depth']}"
                              f" | 가정 후 전파(깊이 2 이상)로 풀림: {ok2}")
                        for row in rows_of(n, b["g"]):
                            print("    " + row)
                        print("    정답(한 예):", seq_text(n, seq))
        tot_need += need
        tot_fail += fail
        print(f"{n}x{n}·{k}: 무작위 {trials} | 위치 유일 {uniq} | 순서 추론 필요 {need} | 무추측 불통과 {fail}"
              f" ({(fail / need if need else 0):.2%} of 필요 판) | 그중 가정 후 전파로 풀림 {d2}")
    print(f"합계: 순서 추론 필요 {tot_need} | 무추측 불통과 {tot_fail} | 소요 {time.perf_counter() - t0:.1f}초")
    # 2부: 안개 판에서 탐색. 전체 결과판이 유일한데 무추측 위치 확정 실패 -> 가정 후 전파로 풀리면 '깊이 2 필요' 사례
    print("--- 2부: 안개 판 (6x6·6, 5x5·6 유일해 판 x 무작위 마스크 25~45%)")
    rng = random.Random(SEED + 1)
    tried = fail = d2 = 0
    case = None
    t1 = time.perf_counter()
    for n, k in ((6, 6), (5, 6)):
        boards = 0
        while boards < 1500:
            seq = random_seq(n, k, rng)
            b = check_board(n, k, seq)
            if not b or not b["unique"]:
                continue
            boards += 1
            for _ in range(4):
                cells = rng.sample(range(n * n), round(n * n * rng.uniform(0.25, 0.45)))
                h = apply_mask(b["g"], cells)
                tried += 1
                full, _, capped = fog_full_boards(n, h, k, 2)
                if len(full) != 1 or capped:
                    continue
                if solve_noguess(n, h, k)["solved"]:
                    continue
                fail += 1
                if solve_depth2(n, h, k):
                    d2 += 1
                    if case is None:
                        case = (n, h, seq)
    print(f"안개 마스크 {tried}개 | 전체 결과판 유일 + 무추측 위치 확정 실패 {fail} | 그중 가정 후 전파로 풀림(깊이 2 이상 필요) {d2}"
          f" | 소요 {time.perf_counter() - t1:.1f}초")
    if case:
        n, h, seq = case
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "gen_depth2_case.txt"), "w", encoding="utf-8") as f:
            f.write("# 깊이 2 이상이 필요한 안개 판 (? = 안개). gen_depth2.py 2부의 첫 사례. 정답(한 예): " + seq_text(n, seq) + chr(10))
            for row in rows_of(n, h):
                f.write(row + chr(10))
        print("첫 사례 (? = 안개), 정답(한 예):", seq_text(n, seq))
        for row in rows_of(n, h):
            print("    " + row)
