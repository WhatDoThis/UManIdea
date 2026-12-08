# -*- coding: utf-8 -*-
"""소거 0회 판 비율: 표본값(gen_quiet) ↔ 출하 묶음값 차이 원인 분해 (검수 1회차 Q6).
실행: python docs/80_gameplay/tools/gen_quiet_bundle.py > docs/80_gameplay/tools/output/gen_quiet_bundle.txt
소거 0회 = 후보 소거 0건 = steps == K (모양 규칙만으로 전 색 확정)
단계
1) 표본: gen_quiet 와 같은 시드·같은 걸러내기(위치 유일 + 무추측 + need 0), 덮인 비율 상한 없음
2) 1) + 덮인 비율 85% 이하 (출제 조건 A)
3) 묶음 후보 흐름: gen_boards.Stream 과 같은 시드(2027: 20262027+i)·순서, 기준 B·C·D 적용 전 후보
4) 출하 묶음: boards/daily_2027.json·daily_2028.json (기준 B·C·D 적용 후)
"""
import json
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_core import check_board, metrics, random_seq  # noqa: E402
from gen_boards import DAILY, Stream  # noqa: E402

SPECS = (("월·화", 5, 4, 20261901), ("수·목", 6, 6, 20261902))


def pct(a, b):
    return f"{a}/{b} ({a / b:.1%})"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("1)·2) 표본 (gen_quiet 시드, 통과 판 5000)")
    for name, n, k, seed in SPECS:
        rng = random.Random(seed)
        tot = q = capped = qc = 0
        while tot < 5000:
            seq = random_seq(n, k, rng)
            b = check_board(n, k, seq)
            if not b or not b["unique"] or not b["solved"] or b["need"] != 0:
                continue
            tot += 1
            m = metrics(n, b["g"], k, seq, res=b["res"])
            quiet = m["steps"] == k
            q += quiet
            if m["cover_ratio"] <= 0.85:
                capped += 1
                qc += quiet
        print(f"   {name} | 1) 상한 없음 소거0 {pct(q, tot)} | 2) 덮인 비율 ≤ 85% 소거0 {pct(qc, capped)}")
    print()
    print("3) 묶음 후보 흐름 (gen_boards 와 같은 시드, 기준 B·C·D 적용 전) ↔ 4) 출하 묶음")
    for year, base, ncand in ((2027, 20262027, {"월·화": 431, "수·목": 317}), (2028, 20262028, {"월·화": 584, "수·목": 236})):
        data = json.load(open(os.path.join(HERE, "..", "boards", f"daily_{year}.json"), encoding="utf-8"))["boards"]
        for i, (name, (n, k, S, cond)) in enumerate(DAILY.items()):
            if name not in ncand:
                continue
            st = Stream(n, k, base + i, cond)
            cq = sum(st.next()[2]["steps"] == k for _ in range(ncand[name]))
            sel = [b for b in data if b["spec"] == name]
            sq = sum(b["m"]["steps"] == b["k"] for b in sel)
            print(f"   {year} {name} | 3) 후보 {pct(cq, ncand[name])} | 4) 묶음 {pct(sq, len(sel))}")
    print()
    print("4') 묶음 전체 통계 (구 gen_boards.txt 71~80행 손 추가분을 이 스크립트로 대체)")
    for year in (2027, 2028):
        data = json.load(open(os.path.join(HERE, "..", "boards", f"daily_{year}.json"), encoding="utf-8"))["boards"]
        for name in DAILY:
            sel = [b for b in data if b["spec"] == name]
            print(f"   {year} {name} {len(sel)} 소거0 {sum(b['m']['steps'] == b['k'] for b in sel)} "
                  f"구조수 {len({b['m']['sig'] for b in sel})} 규칙구성수 {len({tuple(b['m']['prof']) for b in sel})}")
    print()
    print("5) 기준 C 연쇄: 전날과 '풀이 규칙 구성' 동일 금지 → 소거0 판(구성 0,0,0,0)은 이틀 연속 불가")
    for year in (2027, 2028):
        data = json.load(open(os.path.join(HERE, "..", "boards", f"daily_{year}.json"), encoding="utf-8"))["boards"]
        quiet = [b["m"]["steps"] == b["k"] for b in data]
        prof0 = [tuple(b["m"]["prof"]) == (0, 0, 0, 0) for b in data]
        twice = sum(a and b for a, b in zip(prof0, prof0[1:]))
        print(f"   {year} | 소거0 {sum(quiet)} | 구성 (0,0,0,0) {sum(prof0)} | 이틀 연속 (0,0,0,0) {twice}")
    print()
    print("6) 원인 확인: 수·목 판의 전날 구성 ↔ 그날 소거0 여부 (2027 묶음)")
    import collections
    data = json.load(open(os.path.join(HERE, "..", "boards", "daily_2027.json"), encoding="utf-8"))["boards"]
    for sp in ("월·화", "수·목"):
        cnt = collections.Counter(tuple(b["m"]["prof"]) for b in data if b["spec"] == sp)
        print(f"   {sp} 구성 분포 {dict(cnt)}")
    c = collections.Counter((tuple(a["m"]["prof"]), b["m"]["steps"] == b["k"]) for a, b in zip(data, data[1:]) if b["spec"] == "수·목")
    for (prev, quiet), v in sorted(c.items()):
        print(f"   전날 구성 {prev} → 수·목 소거0 {'예' if quiet else '아니오'} {v}일")
    print("   해석: need 0 판의 규칙 구성은 4종뿐이고 소거0 아닌 판의 다수가 (1,0,0,0) → 기준 C 가 (0,0,0,0)↔(1,0,0,0) 교대를 강제")
