# -*- coding: utf-8 -*-
"""'후보 소거 0회 판'(모양 규칙만으로 전 색 확정, 풀이 규칙 구성 (0,0,0,0)) 비율 실측 -> 재발 방지 기준 E 의 비용.
실행: python docs/80_gameplay/tools/gen_quiet.py > docs/80_gameplay/tools/output/gen_quiet.txt"""
import random
import sys

sys.dont_write_bytecode = True
from gen_core import check_board, random_seq

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for name, n, k, seed in (("월·화 5x5·4 필요 0", 5, 4, 20261901), ("수·목 6x6·6 필요 0", 6, 6, 20261902)):
        rng = random.Random(seed)
        tot = zero = blank1 = 0
        while tot < 5000:
            b = check_board(n, k, random_seq(n, k, rng))
            if not b or not b["unique"] or not b["solved"] or b["need"] != 0:
                continue
            tot += 1
            r = b["res"]
            zero += r["elim_total"] == 0
            blank1 += r["elim_blank"] >= 1
        print(f"{name} | 시드 {seed} | 통과 판 {tot} | 후보 소거 0회 {zero} ({zero / tot:.1%}) | 빈칸 소거 1회 이상 {blank1} ({blank1 / tot:.1%})")
