# -*- coding: utf-8 -*-
"""숏리스트 점수표 재채점 검산 (검수 3회차 반영본, 4회차에 칸 점수 대안 4경우 추가).

실행: python docs/10_idea/tools/rescore.py
표준 라이브러리만 사용. 출력은 02_shortlist-scoring.md 의 3.2(석 기준점)·4장(점수표)·
9장(가중치 민감도, 칸 점수 대안, K9 제외 순위) 표의 원자료.
동률 폭 5.6 = 가중치 최대 칸(14) 두 곳이 1점씩 어긋날 때의 총점 차 (14 / 5 x 2).

표 3개
- OLD : 팀 내 최초 점수 (검수 전)
- PREV: 검수 3회차에 제출한 점수 (K2: V2·H2 = 3, C1 = 0)
- NEW : 검수 3회차 반영 정본. K2 를 한 가지 출처·한 가지 방향으로 17행 재적용
        (10행 변경: V2·H2 3 -> 2, V7 0 -> 2, V5·H1 0 -> 1, C1 0 -> 1, C2 3 -> 1,
         C4 1 -> 0, C5·C6 3 -> 0. 나머지 칸은 PREV 와 같음)
"""
TIE = 5.6  # 동률 폭 (100점 만점 기준)
W = dict(K1=12, K2=14, K3=14, K4=14, K5=10, K6=10, K7=8, K8=10, K9=8)
KEYS = list(W)

OLD = {
    "V2": [5, 4, 4, 2, 2, 4, 4, 4, 3],
    "H2": [4, 4, 3, 3, 2, 4, 4, 3, 3],
    "C8": [5, 3, 3, 3, 3, 3, 3, 3, 2],
    "C1": [3, 1, 4, 4, 4, 3, 3, 4, 2],
    "C4": [5, 2, 4, 3, 2, 4, 2, 3, 2],
    "V1": [5, 2, 4, 2, 2, 3, 3, 5, 1],
    "C2": [3, 3, 4, 4, 4, 2, 1, 3, 2],
    "V7": [4, 2, 4, 2, 1, 3, 3, 4, 4],
    "C3": [1, 3, 5, 4, 4, 3, 2, 1, 2],
    "V3": [5, 2, 4, 2, 0, 3, 2, 4, 2],
    "C5": [2, 3, 4, 4, 4, 2, 1, 1, 2],
    "C6": [3, 3, 2, 4, 2, 2, 3, 2, 2],
    "C7": [5, 3, 2, 4, 3, 3, 0, 0, 1],
    "V6": [3, 2, 3, 4, 0, 4, 1, 2, 2],
    "V4": [5, 1, 1, 2, 3, 3, 2, 3, 2],
    "H1": [3, 3, 1, 3, 2, 3, 3, 1, 0],
    "V5": [3, 1, 2, 3, 1, 3, 3, 2, 0],
}

K9_NEW = dict(V2=2, H2=1, C8=1, C1=2, C4=1, V1=1, C2=1, V7=4, C3=1, V3=1,
              C5=1, C6=1, C7=0, V6=1, V4=1, H1=0, V5=0)
K2_PREV = dict(V2=3, H2=3, C8=3, C1=0, C4=1, V1=2, C2=3, V7=0, C3=3, V3=3,
               C5=3, C6=3, C7=3, V6=3, V4=3, H1=0, V5=0)
# 검수 3회차 반영 (02 2.3)
# - 손잡이 수: 17행 모두 팀원 문서가 "값이 바뀐다"고 적은 요소만 같은 계수 기준으로 셈
#   (V 계열 m02 4.x-5 표의 행, C 계열 m03 4.x 속성 표와 5.1 열). 유효 판정은 정의로만 함
# - 사실의 방향: 한 관찰은 한쪽으로만 셈. 양쪽으로 읽히는 관찰은 G2 재현 여부로 정함
K2_NEW = dict(V2=2, H2=2, V1=2, V3=3, V4=3, V5=1, V6=3, V7=2, H1=1,
              C1=1, C2=1, C3=3, C4=0, C5=0, C6=0, C7=3, C8=3)


def build(k2):
    t = {k: list(v) for k, v in OLD.items()}
    for c in t:
        t[c][1] = k2[c]
        t[c][8] = K9_NEW[c]
    t["C7"][3] = 3  # K4 보정 (운에서 나온 긴장) 을 V5·H1 과 같은 사유로 적용
    return t


PREV = build(K2_PREV)
NEW = build(K2_NEW)

# 권장 구성 = V2 코어 + 여분 잉크 (안개 없음). 17행 밖의 참고 행
REC_PREV = [5, 3, 3, 3, 2, 4, 4, 4, 1]
REC = [5, 2, 3, 3, 2, 4, 4, 4, 1]

SCENARIOS = [
    ("0 기본", {}),
    ("1 K4 28, K8 5", dict(K4=28, K8=5)),
    ("2 K1 20, K9 16", dict(K1=20, K9=16)),
    ("3 K4 20, K5 20", dict(K4=20, K5=20)),
    ("4 동일 가중", {k: 1 for k in KEYS}),
    ("5 K7 0, K8 0", dict(K7=0, K8=0)),
    ("6 K2 0, K3 0", dict(K2=0, K3=0)),
    ("7 K4 28, K5 20, K2 7, K3 7", dict(K4=28, K5=20, K2=7, K3=7)),
]


def total(row, w):
    s = sum(w[k] * row[i] for i, k in enumerate(KEYS))
    return round(s / sum(w.values()) / 5 * 100 + 1e-9, 1)


def ranks(table, w):
    """경쟁 순위: 소수 첫째 자리 총점이 같으면 같은 순위, 다음 순위는 건너뜀."""
    t = {c: total(r, w) for c, r in table.items()}
    return t, {c: 1 + sum(1 for o in t if t[o] > t[c]) for c in t}


def show(table, title):
    print("=" * 8, title)
    t, r = ranks(table, W)
    for c in sorted(t, key=lambda c: -t[c]):
        print(f"{r[c]:>2} {c:<3} {' '.join(str(x) for x in table[c])}  {t[c]:.1f}")
    return t, r


def sens(table, title, rec, watch=("V2", "H2", "C1", "C8", "V1", "V7")):
    """가중치 8종. 권장 구성 행의 순위 = V2·H2 를 빼고 권장 구성을 넣은 16행에서의 순위."""
    print("=" * 8, "민감도:", title)
    acc = {c: [] for c in table}
    acc_rec = []
    for name, ch in SCENARIOS:
        w = dict(W)
        w.update(ch)
        t, r = ranks(table, w)
        for c in table:
            acc[c].append(r[c])
        o = sorted(t, key=lambda c: -t[c])
        tie = lambda c: "=" if sum(1 for x in t if t[x] == t[c]) > 1 else ""
        t16 = {c: v for c, v in t.items() if c not in ("V2", "H2")}
        tr = total(rec, w)
        rr = 1 + sum(1 for v in t16.values() if v > tr)
        req = "=" if any(v == tr for v in t16.values()) else ""
        best16 = max(t16.values())
        acc_rec.append(rr)
        d = round(t[o[0]] - t[o[1]], 1)
        print(f"{name:<28} " + " / ".join(f"{c} {t[c]:.1f}(#{r[c]})" for c in o[:4])
              + " | " + " ".join(f"{c}:{r[c]}{tie(c)}" for c in watch)
              + f" | 1-2위 차 {d:.1f} {'단독' if d > TIE else '동률'}"
              + f" | V2 와 1위의 차 {t[o[0]] - t['V2']:.1f}"
              + f" | 권장 구성 {tr:.1f} (16행 중 #{rr}{req}, 16행 최고점과의 차 {best16 - tr:+.1f})")
    print("평균 순위(8종):", " ".join(
        f"{c}:{sum(v) / len(v):.2f}" for c, v in sorted(acc.items(), key=lambda kv: sum(kv[1])))
        + f" | 권장 구성(16행 기준):{sum(acc_rec) / len(acc_rec):.2f}")
    return acc


def seats(t_new):
    """석 기준점: 같은 코어를 1석으로 묶은 뒤(H2 는 V2 석) 1석 = 1번째 점수, 2·3석 = 3번째 점수."""
    order = [c for c in sorted(t_new, key=lambda c: -t_new[c]) if c != "H2"]
    first, third = order[0], order[2]
    bound = round(t_new[third] - TIE, 1)
    print("=" * 8, f"석 기준점: 1석 {first} {t_new[first]:.1f} | 2·3석 {third} {t_new[third]:.1f}"
          f" | 불일치 경계 = {t_new[third]:.1f} - {TIE} = {bound:.1f}")
    for c in order:
        if c == first:
            v = "1석 일치"
        elif t_new[c] >= t_new[third] - 1e-9:
            v = "일치"
        elif t_new[c] >= bound - 1e-9:
            v = "부분 일치"
        else:
            v = "불일치"
        print(f"  {c:<3} {t_new[c]:.1f}  {v}")


def alt_cases():
    print("=" * 8, "칸 점수 대안 (기본 가중치)")

    def case(title, edit):
        a = {k: list(v) for k, v in NEW.items()}
        rec = list(REC)
        edit(a, rec)
        t, r = ranks(a, W)
        o = sorted(t, key=lambda c: -t[c])
        d = round(t[o[0]] - t[o[1]], 1)
        tr = total(rec, W)
        best_other = max(v for c, v in t.items() if c not in ("V2", "H2"))
        print(f"{title:<36} " + " / ".join(f"{c} {t[c]:.1f}(#{r[c]})" for c in o[:5])
              + f" | V2 {t['V2']:.1f}(#{r['V2']}) C1 {t['C1']:.1f}(#{r['C1']}) C8 {t['C8']:.1f}(#{r['C8']})"
              + f" | 1-2위 차 {d:.1f} {'단독' if d > TIE else '동률'}"
              + f" | 권장 구성 {tr:.1f} (타 후보 최고점과의 차 {tr - best_other:+.1f})")

    def v2k(i, v):
        def f(a, rec):
            a["V2"][i] = v; a["H2"][i] = v; rec[i] = v
        return f

    def c1k2(v):
        return lambda a, rec: a["C1"].__setitem__(1, v)

    def c_all_k2_0(a, rec):
        for c in a:
            if c.startswith("C"):
                a[c][1] = 0

    def c_prev_count(a, rec):
        for c in ("C1", "C2", "C4", "C5", "C6"):
            a[c][1] = K2_PREV[c]

    def all_prev(a, rec):
        for c in a:
            a[c][1] = K2_PREV[c]
        rec[1] = 3

    def k9_unrun2(a, rec):
        for c in a:
            if K9_NEW[c] == 1:
                a[c][8] = 2
        rec[8] = 2

    def k2_unsurveyed2(a, rec):
        for c in ("V3", "V4", "V6", "C3", "C7", "C8"):  # 손잡이 3개 이상 + 사실 없음(3점) 행
            a[c][1] = 2

    def both(*fs):
        def f(a, rec):
            for g in fs:
                g(a, rec)
        return f

    case("가 정본", lambda a, rec: None)
    case("나 V2 계열 K2=3 (밀도 관찰을 유리로도 셈)", v2k(1, 3))
    case("다 V2 계열 K2=0", v2k(1, 0))
    case("라 C1 K2=0 (레드팀 계수 1개)", c1k2(0))
    case("마 C1 K2=2 (손잡이 3개로 셈)", c1k2(2))
    case("바 C1 K2=3", c1k2(3))
    case("사 C 계열 K2=0 (m03 5.1 열만 출처)", c_all_k2_0)
    case("아 C 계열 종전 계수 (C1 0, C2·C5·C6 3, C4 1)", c_prev_count)
    case("자 V7 K2=0 (레드팀 계수 1개)", lambda a, rec: a["V7"].__setitem__(1, 0))
    case("차 나+바 (V2 K2=3, C1 K2=3)", both(v2k(1, 3), c1k2(3)))
    case("카 직전 제출 표 (K2 전 행 종전 값)", all_prev)
    case("타 K9 미수행=2", k9_unrun2)
    case("파 K2 미조사=2", k2_unsurveyed2)
    case("하 C8 K9=3", lambda a, rec: a["C8"].__setitem__(8, 3))
    case("거 C8 K9=4", lambda a, rec: a["C8"].__setitem__(8, 4))
    case("너 V1 K9=4", lambda a, rec: a["V1"].__setitem__(8, 4))
    case("더 V2 계열 K7=3", v2k(6, 3))
    case("러 V2 계열 K9=0 (치명 완화 불가 판정 시)", lambda a, rec: (a["V2"].__setitem__(8, 0), a["H2"].__setitem__(8, 0), rec.__setitem__(8, 0)))
    # 검수 4회차 추가 (round-4.md 5.1 #6)
    case("머 V2 계열 K2=1 (덧칠 깊이·확산 모양 제외, 유효 2개)", v2k(1, 1))
    case("버 C8 K2=1 (계수 기준 다 미적용, 유효 2개)", lambda a, rec: a["C8"].__setitem__(1, 1))
    case("서 C8 K9=2 (레드팀 조건부 생존)", lambda a, rec: a["C8"].__setitem__(8, 2))
    case("어 V1 K9=2 (레드팀 조건부 생존)", lambda a, rec: a["V1"].__setitem__(8, 2))
    case("참고 권장 구성 K1=4", lambda a, rec: rec.__setitem__(0, 4))
    case("참고 V2 계열 K6=3", v2k(5, 3))


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    t_old, r_old = show(OLD, "최초 점수 (검수 전)")
    t_prev, r_prev = show(PREV, "검수 3회차 제출 점수")
    t_new, r_new = show(NEW, "정본 (검수 3회차 반영)")
    print("=" * 8, "3회차 제출 -> 정본")
    for c in sorted(NEW, key=lambda c: -t_new[c]):
        print(f"{c:<3} {t_prev[c]:.1f}({r_prev[c]}) -> {t_new[c]:.1f}({r_new[c]})  {t_new[c] - t_prev[c]:+.1f}")
    print("권장 구성(V2+여분 잉크) 참고 행:", total(REC_PREV, W), "->", total(REC, W))
    # 동률 폭 5.6 점 기준 묶음 (비교용으로 5.0, 10.0 도 출력)
    order = sorted(t_new, key=lambda c: -t_new[c])
    for width in (TIE, 5.0, 10.0):
        print("=" * 8, "동률 폭", width)
        for c in order[:3]:
            grp = [o for o in order if abs(t_new[o] - t_new[c]) <= width + 1e-9 and o != c]
            print(f"{c:<3} {t_new[c]:.1f}  동률: {' '.join(grp)}")
    seats(t_new)
    sens(PREV, "검수 3회차 제출 점수", REC_PREV)
    sens(NEW, "정본", REC)
    alt_cases()
    # K9 를 뺀 총점 순위 (레드팀 수행 여부가 규칙 2 와 K9 에 겹쳐 반영되는 것을 걷어낸 값)
    w = dict(W, K9=0)
    t, r = ranks(NEW, w)
    print("=" * 8, "K9 제외 (가중치 합 92 로 정규화)")
    print(" / ".join(f"{c} {t[c]:.1f}(#{r[c]})" for c in sorted(t, key=lambda c: -t[c])))
    print("권장 구성:", total(REC, w))
