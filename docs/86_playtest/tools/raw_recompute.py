# -*- coding: utf-8 -*-
"""V5 독립 검산 실효화: 원 기록에서 신호 입력을 직접 파싱해 개인·3방식 신호를 재계산 (검수 3회차 Q9, 2026-12-07)

- 입력 = logs/raw/<P>_original.md (freeze_raw_records.py 가 원 대화 기록의 Write→Edit 재적용으로 복원한 최초 기록지)
  P1 = P1r(덧칠 재플레이 기록지, 샘플 1·2 값 = 1회차 값 유지 상태로 재작성됨)
- 하드코딩 입력 0칸: 값은 전부 정규식 파싱. signal_recheck.py 의 함수는 사용 안 함 (BASE 는 대조용으로만 읽음)
- 규칙 = 05_verdict.md 5장 신호표 문구에서 새로 구현 (위쪽 우선). 비교 = Fraction
- 출력 = ASCII 전용
- 한계: 작성자 = 10팀 팀장 (규칙 해석자와 동일인) → 사람 독립 검산 아님
- 실행 (docs/86_playtest 에서): python -I tools/raw_recompute.py
"""
import os, re, sys
from fractions import Fraction as F
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "logs", "raw")
FILES = {"P1": "P1r_original.md", "P2": "P2_original.md", "P3": "P3_original.md", "P4": "P4_original.md"}


def parse(path):
    t = open(path, encoding="utf-8").read()
    v = {}
    for code in ("F2", "J1"):  # 2장 A·B·C 열: 숫자 3칸으로 끝나는 첫 행
        m = re.search(r"^\| *%s *\|(?:[^|\n]*\|)*? *(\d) *\| *(\d) *\| *(\d) *\| *$" % code, t, re.M)
        v[code] = tuple(int(x) for x in m.groups())
    inline = {}  # P2 형식: "- A 판별 기입: J2 b2 **5** / f1 **4** · J3 b2 **5** / ..."
    m = re.search(r"^- A 판별 기입: (.+)$", t, re.M)
    if m:
        code = None
        for c, b, n in re.findall(r"(?:(J\d|D\d) )?(a2|b2|f1) \*\*(\d)\*\*", m.group(1)):
            code = c or code
            inline["%s %s" % (code, b)] = int(n)
    for item in ("J2 b2", "J2 f1", "J3 b2", "J3 f1", "D1 b2", "D1 f1", "J1 a2"):
        m = re.search(r"^\| *%s *\| *(\d) *\|" % item, t, re.M)
        v[item] = int(m.group(1)) if m else inline[item]
    q = re.search(r"^\| *질문 3[^|]*\| *(샘플 1|샘플 2|둘 다 아님)", t, re.M).group(1)
    p = re.search(r"^\| *목적 질문[^|]*\| *(가|나)", t, re.M).group(1)
    v["q"] = {"샘플 1": "S1", "샘플 2": "S2", "둘 다 아님": "none"}[q]
    v["p"] = {"가": "ga", "나": "na"}[p]
    return v


def signal(q, p, f2, j1b, j1c, j1a2, j2, d1, j3):
    """05_verdict 5장 해석표, 위쪽 우선. p = 'ga'/'na'/'tie' (tie = 조건 불충족으로 처리)"""
    if q == "none" and max(f2) < 3:
        return 1
    if (f2[2] + j1c) - (f2[1] + j1b) >= 1 and (q == "S2" or p == "na"):
        return 2
    if min(j2) < 3 or min(d1) >= 4:
        return 3
    if max(j3) >= 4 and j1b - j1a2 >= 1 and p == "ga":
        return 4
    return 5


def person(v):
    return signal(v["q"], v["p"], v["F2"], v["J1"][1], v["J1"][2], v["J1 a2"],
                  (v["J2 b2"], v["J2 f1"]), (v["D1 b2"], v["D1 f1"]), (v["J3 b2"], v["J3 f1"]))


def majority_label(xs):
    c = Counter(xs).most_common()
    return "tie" if len(c) > 1 and c[0][1] == c[1][1] else c[0][0]


def team(vals):
    n = len(vals)
    mean = lambda f: sum(F(f(v)) for v in vals) / n
    f2 = tuple(mean(lambda v, i=i: v["F2"][i]) for i in range(3))
    j1b, j1c, j1a2 = mean(lambda v: v["J1"][1]), mean(lambda v: v["J1"][2]), mean(lambda v: v["J1 a2"])
    q, p = majority_label([v["q"] for v in vals]), majority_label([v["p"] for v in vals])
    avg = signal(q, p, f2, j1b, j1c, j1a2, (mean(lambda v: v["J2 b2"]), mean(lambda v: v["J2 f1"])),
                 (mean(lambda v: v["D1 b2"]), mean(lambda v: v["D1 f1"])),
                 (mean(lambda v: v["J3 b2"]), mean(lambda v: v["J3 f1"])))
    ind = [person(v) for v in vals]
    c = Counter(ind)
    maj = min([s for s in c if c[s] > n / 2], default=5)
    return avg, maj, min(ind), dict(diff=(f2[2] + j1c) - (f2[1] + j1b), p=p, j3b=mean(lambda v: v["J3 b2"]),
                                    j1d=j1b - j1a2)


def main():
    data = {k: parse(os.path.join(RAW, f)) for k, f in FILES.items()}
    print("## 1. parsed raw inputs (no hard-coded values)")
    for k, v in data.items():
        print("%s q=%s p=%s F2=%s J1=%s J2(b2,f1)=%d,%d J3=%d,%d D1=%d,%d J1a2=%d -> individual #%d" % (
            k, v["q"], v["p"], v["F2"], v["J1"], v["J2 b2"], v["J2 f1"], v["J3 b2"], v["J3 f1"],
            v["D1 b2"], v["D1 f1"], v["J1 a2"], person(v)))
    print()
    print("## 2. cell compare vs signal_recheck.BASE (team input)")
    sys.path.insert(0, HERE)
    from signal_recheck import BASE  # 대조 전용
    keymap = [("q", "q"), ("p", "p"), ("F2", "F2"), ("J1B", ("J1", 1)), ("J1C", ("J1", 2)), ("a2", "J1 a2"),
              ("J2b", "J2 b2"), ("J2f", "J2 f1"), ("J3b", "J3 b2"), ("J3f", "J3 f1"), ("D1b", "D1 b2"), ("D1f", "D1 f1")]
    diff, cells = [], 0
    for k in data:
        for bk, rk in keymap:
            rv = data[k][rk[0]][rk[1]] if isinstance(rk, tuple) else data[k][rk]
            bv = BASE[k][bk]
            cells += 3 if bk == "F2" else 1
            if rv != bv:
                diff.append("%s.%s raw=%s team=%s" % (k, bk, rv, bv))
    print("cells=%d mismatches=%d %s" % (cells, len(diff), "; ".join(diff)))
    print()
    print("## 3. team signal (3 methods) from raw")
    names = list(data)
    print("| case | avg | majority | worst | S2-S1 | purpose | J3b | J1 diff |")
    print("|---|:---:|:---:|:---:|---:|:---:|---:|---:|")
    cases = [("all", names)] + [("drop " + x, [n for n in names if n != x]) for x in names]
    for label, ns in cases:
        a, m, w, i = team([data[n] for n in ns])
        print("| %s | #%d | #%d | #%d | %.2f | %s | %.2f | %.2f |" % (label, a, m, w, float(i["diff"]), i["p"],
                                                                     float(i["j3b"]), float(i["j1d"])))


if __name__ == "__main__":
    main()
