# -*- coding: utf-8 -*-
"""안개 마스크 검증기 실행 (질문 5, E7b 준비).
실행: python docs/80_gameplay/tools/gen_fog.py > docs/80_gameplay/tools/output/gen_fog.txt
바탕 판: 1팀 experiment_boards_output.txt 의 E7b 바탕 판 9개 (6x6·6, 읽기 전용)
판정(gen_core.fog_check): (1) 공개 칸과 모순 없는 전체 결과판이 정확히 1개이고 원판과 같음
                          (2) 열지 않고 무추측 풀이기로 전 색 위치 확정 + 안개 칸마다 맨 위 색이 드러난 순서로 정해짐
비율: 36칸 중 10% = 4칸, 20% = 7칸, 30% = 11칸 (반올림). 가릴 칸은 전체 칸에서 고르게 뽑음(빈칸 포함)
1) 비율별 성공률: 바탕 판마다 무작위 마스크 300개 (시드 고정)
2) E7b 판 9개: 바탕 1~3번 -> 10%, 4~6번 -> 20%, 7~9번 -> 30%. 시드 순으로 처음 통과한 마스크
   추가로 9판 전부 x 3비율의 통과 마스크도 boards/fog_e7b.json 에 보존(대체용)
"""
import json
import os
import random
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
from gen_core import COLS, fog_check, load_fixed26, rows_of, seq_text

SEED = 20261701
RATIOS = ((0.10, 4), (0.20, 7), (0.30, 11))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    T = time.perf_counter()
    base = [b for b in load_fixed26(os.path.join(HERE, "..", "..", "10_idea", "tools", "experiment_boards_output.txt"))
            if b["group"].startswith("E7b")]
    assert len(base) == 9
    print("1) 비율별 마스크 성공률 (바탕 판 9개 x 무작위 마스크 300개)")
    print("   비율 | 가린 칸 | 마스크 수 | 전체 결과판 유일 | 무추측 통과 | 둘 다(성공) | 성공률 | 바탕 판별 성공률 최소~최대")
    for ratio, m in RATIOS:
        tot = u = ng = ok = 0
        per = []
        for bi, b in enumerate(base):
            rng = random.Random(SEED + bi * 100 + m)
            okb = 0
            for _ in range(300):
                cells = rng.sample(range(36), m)
                r = fog_check(6, b["g"], 6, cells)
                tot += 1
                u += r["unique_full"]
                ng += r["noguess"]
                ok += r["ok"]
                okb += r["ok"]
            per.append(okb / 300)
        print(f"   {ratio:.0%} | {m} | {tot} | {u} | {ng} | {ok} | {ok / tot:.1%} | {min(per):.1%}~{max(per):.1%}")
    print()
    print("2) E7b 안개 판 (? = 안개)")
    out = []
    for bi, b in enumerate(base):
        for ratio, m in RATIOS:
            rng = random.Random(SEED + 7 + bi * 100 + m)
            for attempt in range(1, 5001):
                cells = sorted(rng.sample(range(36), m))
                r = fog_check(6, b["g"], 6, cells)
                if r["ok"]:
                    break
            else:
                cells, attempt = None, 5000
            rec = {"base": b["name"], "ratio": ratio, "fog_cells": cells, "attempt": attempt,
                   "seed": SEED + 7 + bi * 100 + m, "rows_fog": rows_of(6, r["h"]) if cells else None,
                   "rows_full": rows_of(6, b["g"]), "answer": seq_text(6, b["seq"]),
                   "e7b_set": (bi // 3) == [x[1] for x in RATIOS].index(m)}
            out.append(rec)
            if rec["e7b_set"]:
                print(f"   [{len(out)}] {b['name']} | 안개 {ratio:.0%} ({m}칸) | 시도 {attempt}번째 통과 | 시드 {rec['seed']}")
                for row in rec["rows_fog"]:
                    print("      " + row)
                print("      정답(한 예):", rec["answer"])
    path = os.path.join(HERE, "..", "boards", "fog_e7b.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"format": "overpaint-fog-v1", "colors": COLS, "n": 6, "k": 6,
                   "note": "? = 안개. e7b_set=true 9판이 E7b 시험용, 나머지는 대체용. 생성: gen_fog.py",
                   "boards": out}, f, ensure_ascii=False, indent=1)
    print(f"   저장: boards/fog_e7b.json ({len(out)}판, E7b용 {sum(r['e7b_set'] for r in out)}판)")
    print(f"전체 소요 {time.perf_counter() - T:.1f}초")
