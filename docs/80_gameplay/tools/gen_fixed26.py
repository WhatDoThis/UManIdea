# -*- coding: utf-8 -*-
"""1팀 고정 판 26개 판별 결과표 (팀원 1 JS 풀이기와 팀장 대조용).
실행: python docs/80_gameplay/tools/gen_fixed26.py > docs/80_gameplay/tools/output/gen_fixed26.txt
입력(읽기 전용): docs/10_idea/tools/experiment_boards_output.txt

열 정의
- 유일: 목표판을 만드는 (색 -> 칸) 조합 수가 1 이면 Y (전수 탐색, 상한 2)
- 필요: 순서 추론 필요 색 수 = 모양·빈칸·점유를 고정점까지 적용한 뒤 후보가 2개 이상인 색 수
- 층: 정답 한 예의 최대 층(한 칸에 떨어진 십자 수의 최댓값)
- 단계: 풀이 단계 수 = 후보 소거 횟수(빈칸 + 점유 + 순서) + 위치 확정 색 수(K)
- 모양확정: 모양 규칙만으로 후보 1개인 색 수 / 빈칸·점유·순서: 그 규칙으로 지운 후보 수 / 추이: 순서 소거 중 추이 관계를 쓴 수
- 회전: 순서 규칙을 돌린 횟수(소거가 일어난 회전만)
- 통과: 무추측 풀이기(03 6장 허용 추론 전부)로 전 색 확정
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
from gen_core import count_positions, depth, load_fixed26, solve_noguess

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    path = os.path.join(HERE, "..", "..", "10_idea", "tools", "experiment_boards_output.txt")
    boards = load_fixed26(path)
    print("판 이름 | 격자·K | 유일 | 필요 | 층 | 덮인 칸 | 단계 | 모양확정 | 빈칸 | 점유 | 순서 | 추이 | 회전 | 통과 | 1팀 값(필요/층/덮인) 일치")
    bad = 0
    for b in boards:
        n, k, g = b["n"], b["k"], b["g"]
        u = count_positions(n, g, k, 2) == 1
        r = solve_noguess(n, g, k)
        d = depth(n, b["seq"])
        cov = sum(v >= 0 for v in g)
        same = (r["need"], d, cov) == (b["need"], b["depth"], b["covered"])
        bad += not (same and u and r["solved"])
        print(f"{b['name']} | {n}x{n}·{k} | {'Y' if u else 'N'} | {r['need']} | {d} | {cov}/{n * n} | {r['steps']}"
              f" | {r['shape_fixed']} | {r['elim_blank']} | {r['elim_occ']} | {r['elim_order']} | {r['elim_trans']}"
              f" | {r['rounds']} | {'Y' if r['solved'] else 'N'} | {'일치' if same else '불일치'}")
    print(f"판 {len(boards)}개 | 불일치·불통과 {bad}")
