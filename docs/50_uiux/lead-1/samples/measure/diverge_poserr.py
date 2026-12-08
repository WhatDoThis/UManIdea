# -*- coding: utf-8 -*-
"""변형 A 참 여부 보조 검사: 위치 오류가 섞인 첫 시도에서 k(갈린 지점) < fw 가 생기는지 (UI/UX 5부서, 검수 2회차)
실행: python -I docs/50_uiux/lead-1/samples/measure/diverge_poserr.py [판당 표본=200] [위치 오류 확률=0.3]
입력: docs/80_gameplay/tools/sim_engine.py·sim_bots.py (읽기만, 수정 0)
표본: 판마다 정답 순서를 섞고, 방울마다 확률 p 로 무작위 칸에 놓음 (r4Test 와 같은 오류 모형, 봇 나·라와 다름)
지표: k-fw < 0 = 변형 A 문구 "k번째 방울이나 그 앞에서 갈렸어요" 가 거짓인 경우
"""
import os, random, sys
from collections import Counter
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "docs", "80_gameplay", "tools"))
import sim_engine as E  # noqa: E402
import sim_bots as B  # noqa: E402
SEED = 20261208

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    perr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
    rng = random.Random(SEED)
    stat = {}
    for b in B.boards_all():
        n, t = b["n"], b["target"]
        pos = E.solution_positions(n, t)
        if pos is None:
            continue
        cons = E.order_constraints(n, t, pos)
        cols = sorted(pos)
        for _ in range(trials):
            order = cols[:]
            rng.shuffle(order)
            seq, used = [], set()
            for c in order:
                p = pos[c]
                if rng.random() < perr:
                    p = (rng.randrange(n), rng.randrange(n))
                if p in used:
                    p = pos[c] if pos[c] not in used else None
                if p is None:
                    break
                used.add(p)
                seq.append((c, p))
            if len(seq) != len(cols) or E.paint(n, seq) == t:
                continue
            fw = E.first_wrong(seq, pos, cons)
            d = E.diverge(n, t, seq)[0]
            for key in ("전체", b["spec"]):
                s = stat.setdefault(key, Counter())
                s["mis"] += 1
                s["neg"] += (d < fw)
                s["eq"] += (d == fw)
                s["pos_only"] += all(pp == pos[c] for c, pp in seq)
    print(f"# diverge_poserr.py 출력 (판당 {trials}회, 위치 오류 확률 {perr}, 시드 {SEED})")
    print("| 사양 | 불일치 | k<fw (문구 거짓) | 비율 | k=fw | 위치 오류 0 표본 |")
    for spec in ("월화", "수목", "금", "토", "일", "전체"):
        s = stat.get(spec)
        if s:
            print(f"| {spec} | {s['mis']} | {s['neg']} | {s['neg'] / s['mis'] * 100:.1f}% | {s['eq'] / s['mis'] * 100:.1f}% | {s['pos_only']} |")

if __name__ == "__main__":
    main()
