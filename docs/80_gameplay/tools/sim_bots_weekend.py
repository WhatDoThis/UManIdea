# -*- coding: utf-8 -*-
"""토·일 생성 판 판별 봇 성공률 분포 (검수 2회차 Q6, 04 질문 15 근거).

실행: python docs/80_gameplay/tools/sim_bots_weekend.py  → output/sim_bots_weekend.txt
sim_bots.py 와 같은 판 목록·같은 시드(20261205 + 판 순번)·같은 시행 수(200)로 토·일 판만 다시 돌림
→ 판별 값이 sim_bots.py 전체 실행 때와 같은 난수열 (판마다 독립 rng). 판 합계를 sim_bots.txt 3장 값과 대조해 일치 확인
봇: 나 = 기호 추종 (추론 없음), 라 = 위치 추론 + 순서 찍기 (부분 추론). 자기 사양 S (토 2, 일 1)
"""
import os
import sys
import time
from multiprocessing import Pool

sys.dont_write_bytecode = True
import sim_bots as SBOT  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output", "sim_bots_weekend.txt")
TRIALS = 200


def quart(v):
    v = sorted(v)
    q = lambda p: v[min(len(v) - 1, int(p * len(v)))]   # sim_bots.py 5장과 같은 사분위 식
    return v[0], q(.25), q(.5), q(.75), v[-1]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    bs = SBOT.boards_all()
    jobs = [(b, TRIALS, SBOT.SEED + i) for i, b in enumerate(bs) if b["spec"] in ("토", "일")]
    with Pool() as pool:
        res = pool.map(SBOT.run_board, jobs, chunksize=2)
    f = SBOT.fmt_pct
    L = ["# sim_bots_weekend.py 출력 (명령: python docs/80_gameplay/tools/sim_bots_weekend.py)",
         f"# 판 {len(jobs)}개 (토·일, 고정 + 생성), 판당 {TRIALS}회, 시드 {SBOT.SEED}+판 순번 (sim_bots.py 와 같음)", ""]
    for spec in ("토", "일"):
        S = SBOT.SPEC_S[spec]
        gen = [r for r in res if r[1] == spec and r[0].startswith("생성")]
        fix = [r for r in res if r[1] == spec and not r[0].startswith("생성")]
        L.append(f"## {spec} 사양 (S = {S}): 생성 {len(gen)}판 판별 성공률 분포 / 고정 {len(fix)}판 값")
        L.append("| 봇 | 최소 | 1사분위 | 중앙 | 3사분위 | 최대 | 생성 판 합계 | 고정+생성 합계 | 고정 판 (판별) |")
        for kind in ("나", "라"):
            v = [SBOT.summarize(r[2][(kind, S)])["succ"] for r in gen]
            allrec = [x for r in gen + fix for x in r[2][(kind, S)]]
            genrec = [x for r in gen for x in r[2][(kind, S)]]
            fx = ", ".join(f"{r[0]} {f(SBOT.summarize(r[2][(kind, S)])['succ']).strip()}" for r in fix)
            L.append(f"| {kind} {SBOT.BOT_NAME[kind]} | " + " | ".join(f(x) for x in quart(v)) +
                     f" | {f(SBOT.summarize(genrec)['succ'])} | {f(SBOT.summarize(allrec)['succ'])} | {fx} |")
        # 고정 판이 생성 판 분포의 몇 번째 위치인지
        for kind in ("나", "라"):
            v = sorted(SBOT.summarize(r[2][(kind, S)])["succ"] for r in gen)
            for r in fix:
                x = SBOT.summarize(r[2][(kind, S)])["succ"]
                rank = sum(y <= x for y in v)
                L.append(f"- {kind} {r[0]}: {f(x).strip()} → 생성 {len(v)}판 중 {rank}판이 이 값 이하 (백분위 {rank / len(v) * 100:.0f})")
        L.append("")
    L.append(f"# 실행 시간 {time.time() - t0:.0f}초")
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))
