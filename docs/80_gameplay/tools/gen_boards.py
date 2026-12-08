# -*- coding: utf-8 -*-
"""판 묶음 생성: 2027년 데일리 365판 + 캠페인 60판 + 2028년(2년차, 윤년) 데일리 366판 (항목 4·6·7·9).
실행: python docs/80_gameplay/tools/gen_boards.py [--out <파일>] [--criterion-e]  (보존 출력 tools/output/gen_boards.txt 를 덮어쓰지 말 것. 재현 확인은 --out <스크래치 경로> 후 diff)
산출: docs/80_gameplay/boards/daily_2027.json, daily_2028.json, campaign_v1.json (압축 JSON), sample_readable.json (예시, 들여쓰기)
생성 = 무작위 걸러내기(gen_core.check_board) + 사양 조건 + 재발 방지 기준(아래). 시드 고정, 판마다 시드·일련번호 기록
재발 방지 기준 [미검증: 사람 실험 전 값]
- A 사양 조건(순서 추론 필요 색 수 하한·층) 충족, 덮인 칸 비율 85% 이하
- B 같은 사양 직전 8판과 겹침 구조(순서 그래프 동형류)가 다름
- C 바로 전날 판과 '풀이 규칙 구성'(빈칸 소거 유무, 점유 소거 유무, 귀류 횟수, 추이 유무)이 다름
- D 회전·반사·색 이름 바꿈으로 같은 판은 묶음 전체(2027·2028·캠페인)에서 1번만
"""
import datetime as dt
import json
import os
import random
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
BOARDS = os.path.join(HERE, "..", "boards")
from gen_core import COLS, check_board, closure, metrics, order_dag, random_seq, rule_profile

DAILY = {  # weekday(): 0=월
    "월·화": (5, 4, 3, lambda m: m["need"] == 0),
    "수·목": (6, 6, 3, lambda m: m["need"] == 0),
    "금": (5, 6, 2, lambda m: m["need"] >= 1),
    "토": (5, 6, 2, lambda m: m["need"] >= 1 and m["depth"] >= 4),
    "일": (5, 6, 1, lambda m: m["need"] >= 2),
}
WEEKDAY = ["월·화", "월·화", "수·목", "수·목", "금", "토", "일"]
DAYNAME = "월화수목금토일"


def chain3(n, g, k, seq):
    pos = [None] * k
    for c, p in seq:
        pos[c] = p
    adj = order_dag(n, g, k, pos)
    # 길이 2 이상 사슬: x -> y -> z 가 직접 관계로 존재
    return any(adj[x] >> y & 1 and adj[y] for x in range(k) for y in range(k))


CAMPAIGN = [  # (단계, 판 수, n, k, S, 조건, 새로 배우는 것)
    (1, 3, None, 1, None, None, "탭하면 십자로 번짐, 가장자리에서 잘림 (단색 입문)"),
    (2, 4, 3, 2, None, lambda m, x: m["order_pairs"] >= 1, "나중 잉크가 덮음 -> 덮인 색이 먼저"),
    (3, 5, 4, 2, None, lambda m, x: m["elim_blank"] >= 1, "빈칸 규칙: 십자가 빈칸에 닿는 자리는 불가"),
    (4, 5, 4, 3, None, lambda m, x: m["need"] == 0 and x["chain"], "순서 사슬 3색 (추이)"),
    (5, 5, 5, 3, 3, lambda m, x: m["need"] == 0, "여분 잉크 제한 S = 3"),
    (6, 5, 5, 4, 3, lambda m, x: m["need"] == 0 and m["elim_occ"] >= 1, "점유 규칙: 확정된 칸은 다른 색 불가"),
    (7, 6, 4, 4, 3, lambda m, x: m["need"] >= 1 and m["cover_ratio"] <= 0.85, "첫 순서 추론 (가정 1개 -> 모순)"),
    (8, 6, 5, 5, 3, lambda m, x: m["need"] >= 1, "5색 판의 순서 추론"),
    (9, 6, 6, 6, 2, lambda m, x: m["need"] >= 1, "6x6·6색, S = 2"),
    (10, 6, 5, 6, 2, lambda m, x: m["need"] >= 1 and m["depth"] >= 4, "4층 겹침"),
    (11, 5, 5, 6, 2, lambda m, x: m["need"] >= 2, "순서 추론 필요 색 2개"),
    (12, 4, 5, 6, 1, lambda m, x: m["need"] >= 2, "S = 1 (일 사양 예고)"),
]


def canon(n, g):
    best = None
    for t in range(8):
        h = []
        for q in range(n * n):
            r, c = divmod(q, n)
            if t & 4:
                r, c = c, r
            if t & 1:
                r = n - 1 - r
            if t & 2:
                c = n - 1 - c
            h.append(g[r * n + c])
        lab = {}
        key = tuple(-1 if v < 0 else lab.setdefault(v, len(lab)) for v in h)
        if best is None or key < best:
            best = key
    return (n, best)


def board_rec(bid, n, k, S, seq, g, m, seed, serial, extra=None):
    rec = {"id": bid, "n": n, "k": k, "S": S,
           "target": "".join("." if v < 0 else COLS[v] for v in g),
           "answer": " ".join(f"{COLS[c]}{p // n + 1}{p % n + 1}" for c, p in seq),
           "m": {"need": m["need"], "depth": m["depth"], "cover": m["covered"], "steps": m["steps"],
                 "contra": m["contra"], "min_vis": m["min_visible"], "pairs": m["order_pairs"], "sig": m["sig"],
                 "prof": list(rule_profile(m))},
           "seed": seed, "serial": serial}
    if extra:
        rec.update(extra)
    return rec


class Stream:
    """사양 하나의 후보 판 흐름 (무작위 걸러내기). 판마다 (시드, 일련번호)로 재현 가능"""

    def __init__(self, n, k, seed, cond):
        self.n, self.k, self.seed, self.cond = n, k, seed, cond
        self.rng = random.Random(seed)
        self.serial = 0
        self.tried = 0

    def next(self):
        while True:
            self.serial += 1
            seq = random_seq(self.n, self.k, self.rng)
            b = check_board(self.n, self.k, seq)
            if not b or not b["unique"] or not b["solved"]:
                continue
            m = metrics(self.n, b["g"], self.k, seq, res=b["res"])
            if m["cover_ratio"] > 0.85 or not self.cond(m):
                continue
            self.tried += 1
            return seq, b["g"], m, self.serial


def build_year(year, base_seed, used, log):
    t0 = time.perf_counter()
    streams = {name: Stream(n, k, base_seed + i, cond) for i, (name, (n, k, S, cond)) in enumerate(DAILY.items())}
    hist = {name: [] for name in DAILY}
    prev_prof = None
    rej = {"B": 0, "C": 0, "D": 0}
    out = []
    d = dt.date(year, 1, 1)
    while d.year == year:
        name = WEEKDAY[d.weekday()]
        n, k, S, _ = DAILY[name]
        st = streams[name]
        while True:
            seq, g, m, serial = st.next()
            key = canon(n, g)
            if key in used:
                rej["D"] += 1
                continue
            if m["sig"] in hist[name][-8:]:
                rej["B"] += 1
                continue
            prof = rule_profile(m)
            if prof == prev_prof:
                rej["C"] += 1
                continue
            break
        used.add(key)
        hist[name].append(m["sig"])
        prev_prof = prof
        out.append(board_rec(f"D{d.isoformat()}", n, k, S, seq, g, m, st.seed, serial,
                             {"date": d.isoformat(), "weekday": DAYNAME[d.weekday()], "spec": name}))
        d += dt.timedelta(days=1)
    el = time.perf_counter() - t0
    log.append((year, el, rej, {nm: (s.serial, s.tried) for nm, s in streams.items()}))
    return out, el


def build_campaign(base_seed, used):
    t0 = time.perf_counter()
    out = []
    no = 0
    for stage, cnt, n, k, S, cond, learn in CAMPAIGN:
        picks = []
        if k == 1:
            for i, (nn, p) in enumerate(((3, 4), (3, 0), (4, 1))):
                seq = [(0, p)]
                b = check_board(nn, 1, seq)
                m = metrics(nn, b["g"], 1, seq, res=b["res"])
                picks.append((nn, seq, b["g"], m, None, i + 1))
        else:
            rng = random.Random(base_seed + stage)
            serial = 0
            sigs = []
            while len(picks) < cnt:
                serial += 1
                seq = random_seq(n, k, rng)
                b = check_board(n, k, seq)
                if not b or not b["unique"] or not b["solved"]:
                    continue
                m = metrics(n, b["g"], k, seq, res=b["res"])
                if m["cover_ratio"] > 0.85:
                    continue
                if not cond(m, {"chain": chain3(n, b["g"], k, seq)}):
                    continue
                key = canon(n, b["g"])
                if key in used or (m["sig"] in sigs and serial < 200000):
                    continue
                used.add(key)
                sigs.append(m["sig"])
                picks.append((n, seq, b["g"], m, base_seed + stage, serial))
            picks.sort(key=lambda x: x[3]["steps"])     # 단계 안은 풀이 단계 수 오름차순
        for nn, seq, g, m, seed, serial in picks:
            no += 1
            out.append(board_rec(f"C{no:02d}", nn, len(seq), S, seq, g, m, seed, serial,
                                 {"stage": stage, "learn": learn}))
    return out, time.perf_counter() - t0


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    return os.path.getsize(path)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    # 검수 3회차 Q5: --out <파일> = 출력 글을 그 파일에 씀 (기본 = 표준 출력, 보존 출력 덮어쓰기 방지)
    if "--out" in sys.argv:
        _i = sys.argv.index("--out")
        if _i + 1 >= len(sys.argv):
            sys.exit("--out 뒤에 파일 경로 필요")
        sys.stdout = open(sys.argv[_i + 1], "w", encoding="utf-8")
    # 검수 3회차 Q5: 기준 E 묶음은 boards/criterion_e/ 에 따로 씀 (이 스크립트 출력 묶음 4개 보존 = campaign_v1·daily_2027·daily_2028·sample_readable,
    #   boards/ 최상위 JSON 은 다른 도구 출력 fog_e7b·retest_v1 포함 6개, 02 12.6 표기와 같음 · 검수 4회차 Q5)
    if "--criterion-e" in sys.argv:
        BOARDS = os.path.join(BOARDS, "criterion_e")
        os.makedirs(BOARDS, exist_ok=True)
    # 기준 E (월~목 후보 소거 1회 이상) = E1-3 해당 시에만 켬: python gen_boards.py --criterion-e (검수 1회차 Q13)
    if "--criterion-e" in sys.argv:
        for _nm in ("월·화", "수·목"):
            _n, _k, _S, _c = DAILY[_nm]
            DAILY[_nm] = (_n, _k, _S, (lambda c, k: (lambda m: c(m) and m["steps"] > k))(_c, _k))
        print("기준 E 적용: 월·화·수·목 후보 소거 1회 이상 (steps > K)")
    T = time.perf_counter()
    used = set()
    log = []
    camp, tc = build_campaign(20262000, used)
    y1, t1 = build_year(2027, 20262027, used, log)
    y2, t2 = build_year(2028, 20262028, used, log)
    head = {"format": "overpaint-boards-v1", "colors": COLS, "blank": ".", "shape": "cross",
            "answer_format": "색 글자 + 행 + 열(1부터), 떨어뜨리는 순서대로. 정답 한 예(결과판 일치 판정)"}
    sizes = {}
    sizes["campaign_v1.json"] = dump(os.path.join(BOARDS, "campaign_v1.json"), dict(head, kind="campaign", boards=camp))
    sizes["daily_2027.json"] = dump(os.path.join(BOARDS, "daily_2027.json"), dict(head, kind="daily", year=2027, boards=y1))
    sizes["daily_2028.json"] = dump(os.path.join(BOARDS, "daily_2028.json"), dict(head, kind="daily", year=2028, boards=y2))
    sample = {"note": "예시: 요일 사양별 8판(2027년 첫 8주) + 캠페인 1~12번. 원본은 압축 JSON 3종",
              "daily": [b for name in DAILY for b in [x for x in y1 if x["spec"] == name][:8]],
              "campaign": camp[:12]}
    with open(os.path.join(BOARDS, "sample_readable.json"), "w", encoding="utf-8") as f:
        json.dump(dict(head, **sample), f, ensure_ascii=False, indent=1)
    print(f"캠페인 {len(camp)}판: {tc:.1f}초 | 2027 데일리 {len(y1)}판: {t1:.1f}초 | 2028 데일리 {len(y2)}판: {t2:.1f}초 | 합계 {time.perf_counter() - T:.1f}초")
    for year, el, rej, st in log:
        print(f"{year}: 기준 B 탈락 {rej['B']} | C 탈락 {rej['C']} | D 탈락 {rej['D']} | 사양별 (무작위 일련번호 끝, 사양 통과 후보 수) {st}")
    for fn, sz in sizes.items():
        print(f"파일 {fn}: {sz} 바이트")
    print("사양별 판 수 2027:", {nm: sum(b['spec'] == nm for b in y1) for nm in DAILY})
    print("캠페인 배치:")
    for b in camp:
        mm = b["m"]
        print(f"  {b['id']} 단계 {b['stage']} | {b['n']}x{b['n']}·{b['k']} | S {b['S'] if b['S'] else '무제한'} | 필요 {mm['need']} | 층 {mm['depth']}"
              f" | 덮인 {mm['cover']}/{b['n'] ** 2} | 단계 수 {mm['steps']} | 귀류 {mm['contra']} | {b['learn']}")
    # 기준 검산 (기록값 기준). 전수 재판정은 gen_test.py BundleCheck
    for yr in (y1, y2):
        c_bad = sum(1 for a, b in zip(yr, yr[1:]) if a["m"]["prof"] == b["m"]["prof"])
        b_bad = 0
        for i, b in enumerate(yr):
            prev = [x["m"]["sig"] for x in yr[:i] if x["spec"] == b["spec"]][-8:]
            b_bad += b["m"]["sig"] in prev
        print(f"{yr[0]['date'][:4]} 검산: 기준 B 위반 {b_bad} | 기준 C 위반 {c_bad}")
