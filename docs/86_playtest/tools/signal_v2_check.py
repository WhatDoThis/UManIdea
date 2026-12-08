# -*- coding: utf-8 -*-
"""신호표 v1 ↔ v2 개인·팀 신호 대조 (검수 4회차 재작업 Q8 2), 2026-12-08).

사용 (docs/86_playtest 에서): python -I -X utf8 tools/signal_v2_check.py
입력: tools/raw_recompute_output.txt 의 개인 행 (원 기록 파싱값, 하드코딩 0칸)
v1 신호 4 = b2 또는 f1 J3 >= 4 + 안1 J1 - a2 J1 >= 1.0 + 목적 = 추론(가)   (10팀 AI 대리 사용판, 05_verdict 열람 당시 발췌)
v2 신호 4 = b2·f1 둘 다 J3 >= 4 + 안1 4판 첫 판정 성공 + 이유 설명 O + 목적 = 추론   (1팀 기록지 r2 4회차 개정)
한계: v2 '이유 설명 O' 문항 = AI 기록지에 없음 → J3 조건에서 먼저 불충족되면 결과 무관, 충족되면 '판정 불가' 출력
신호 1·2·3·5 = v1·v2 동일 문구 → 같은 계산
"""
import re
from fractions import Fraction as F

ROW = re.compile(r"^(P\d) q=(S\d) p=(\w+) F2=\((\d), (\d), (\d)\) J1=\((\d), (\d), (\d)\) J2\(b2,f1\)=(\d),(\d) "
                 r"J3=(\d),(\d) D1=(\d),(\d) J1a2=(\d)")


def load():
    out = []
    for line in open("tools/raw_recompute_output.txt", encoding="utf-8"):
        m = ROW.match(line)
        if m:
            g = m.groups()
            v = list(map(int, g[3:]))
            out.append(dict(p=g[0], q=g[1], purpose=g[2], F2=v[0:3], J1=v[3:6], J2=v[6:8], J3=v[8:10], D1=v[10:12],
                            J1a2=v[12]))
    return out


def sig(r, ver):
    s1 = r["F2"][1] + r["J1"][1]
    s2 = r["F2"][2] + r["J1"][2]
    if r["q"] == "none" and max(r["F2"]) < 3:
        return 1
    if s2 - s1 >= 1 and (r["q"] == "S2" or r["purpose"] == "na"):
        return 2
    if min(r["J2"]) < 3 or (r["D1"][0] >= 4 and r["D1"][1] >= 4):
        return 3
    if ver == 1:
        if max(r["J3"]) >= 4 and r["J1"][1] - r["J1a2"] >= 1 and r["purpose"] == "ga":
            return 4
    else:
        if min(r["J3"]) >= 4 and r["purpose"] == "ga":
            return "4?"  # 첫 판정·이유 설명 = AI 기록 없음 → 판정 불가
    return 5


def team(rows, ver):
    n = len(rows)
    avg = lambda k, i: F(sum(r[k][i] for r in rows), n)
    s1 = avg("F2", 1) + avg("J1", 1)
    s2 = avg("F2", 2) + avg("J1", 2)
    q2 = sum(r["q"] == "S2" for r in rows)
    na = sum(r["purpose"] == "na" for r in rows)
    ga = sum(r["purpose"] == "ga" for r in rows)
    if s2 - s1 >= 1 and (q2 * 2 > n or na * 2 > n):
        a = 2
    elif avg("J2", 0) < 3 or avg("J2", 1) < 3:
        a = 3
    else:
        j3 = (max(avg("J3", 0), avg("J3", 1)) >= 4 and avg("J1", 1) - F(sum(r["J1a2"] for r in rows), n) >= 1) \
            if ver == 1 else (avg("J3", 0) >= 4 and avg("J3", 1) >= 4)
        a = 4 if (j3 and ga * 2 > n) else 5
    ind = [sig(r, ver) for r in rows]
    votes = {}
    for s in ind:
        votes[s] = votes.get(s, 0) + 1
    top = [s for s, c in votes.items() if c * 2 > n]
    m = top[0] if top else 5
    w = min(s if isinstance(s, int) else 4 for s in ind)
    return ind, a, m, w


def main():
    rows = load()
    for ver in (1, 2):
        ind, a, m, w = team(rows, ver)
        print("v%d individual %s -> mean #%s majority #%s worst #%s" % (
            ver, " ".join("%s #%s" % (r["p"], s) for r, s in zip(rows, ind)), a, m, w))


if __name__ == "__main__":
    main()
