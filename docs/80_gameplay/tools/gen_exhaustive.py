# -*- coding: utf-8 -*-
"""깊이 2 필요 판의 전수 탐색: 작은 격자의 모든 (칸 조합 x 순서)를 만들어 '위치 유일 + 무추측 불통과' 판을 셈.
실행: python docs/80_gameplay/tools/gen_exhaustive.py > docs/80_gameplay/tools/output/gen_exhaustive.txt
같은 결과판은 한 번만 셈(중복 제거). 난수 없음.
색 c 는 칸 조합의 c 번째 칸에 고정하고 순서만 전수 -> 색 이름을 바꾼 판은 같은 판으로 봄(유일성·풀림은 색 이름과 무관)."""
import itertools
import sys
import time

sys.dont_write_bytecode = True
from gen_core import count_positions, paint, rows_of, solve_depth2, solve_noguess

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    T = time.perf_counter()
    for n, k in ((3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (4, 3), (4, 4), (4, 5), (4, 6), (5, 3), (5, 4), (5, 5)):
        t0 = time.perf_counter()
        seen = set()
        made = uniq = need = fail = d2 = 0
        for cells in itertools.combinations(range(n * n), k):
            for perm in itertools.permutations(range(k)):
                made += 1
                g = tuple(paint(n, [(c, cells[c]) for c in perm]))
                if g in seen:
                    continue
                seen.add(g)
                if len(set(v for v in g if v >= 0)) < k:
                    continue
                if count_positions(n, list(g), k, 2) != 1:
                    continue
                uniq += 1
                r = solve_noguess(n, list(g), k)
                need += r["need"] >= 1
                if not r["solved"]:
                    fail += 1
                    if solve_depth2(n, list(g), k):
                        d2 += 1
                    if fail <= 2:
                        print("  불통과 판:", " / ".join(rows_of(n, list(g))))
        print(f"{n}x{n}·{k}: (칸 조합 x 순서) {made} | 서로 다른 결과판 {len(seen)} | 전 색 노출 + 위치 유일 {uniq}"
              f" | 순서 추론 필요 {need} | 무추측 불통과 {fail} | 그중 가정 후 전파로 풀림 {d2}"
              f" | {time.perf_counter() - t0:.1f}초", flush=True)
    print(f"전체 소요 {time.perf_counter() - T:.1f}초")
