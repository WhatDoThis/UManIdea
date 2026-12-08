# -*- coding: utf-8 -*-
"""고정 판 26개의 풀이 통계와 E1 나 묶음 5판의 추론 형태 비교 (질문 7·4·14 기계 쪽). 표준 라이브러리만.

실행: python docs/80_gameplay/tools/sim_solve_stats.py  → output/sim_solve_stats.txt
풀이 추적: sim_engine.solve_trace (= board_check.level_a → level_b 와 같은 절차, 결과 일치는 sim_test test_05)
용어
  모양 확정 = 모양 후보가 처음부터 1곳인 색 수
  소거 1회 = 모양 후보에서 칸 1개를 지움 (규칙별로 셈)
  순서(직접) = 확정된 사실 1개와 바로 모순 / 귀류(사슬) = 확정 사실 2개 이상을 이어야 모순 (추이 폐쇄)
  추론 형태 = 그 판 풀이에 나타난 소거 규칙 종류 + 사슬 길이 + 순서 단계 반복 수
"""
import os
import sys

sys.dont_write_bytecode = True
import sim_engine as E  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "sim_solve_stats.txt")


def forms(tr):
    f = set()
    for k, v in tr["elim"].items():
        if v:
            f.add(k.replace("순서(추이 모순)", "귀류(사슬)").replace("순서(직접 모순)", "순서(직접)"))
    for c in tr["chain"]:
        if c >= 2:
            f.add(f"사슬 {c}단")
    if tr["rounds"] >= 2:
        f.add(f"순서 단계 {tr['rounds']}회 반복")
    if len(tr["need_cols"]) >= 1 and max(tr["need_cols"].values()) >= 3:
        f.add("후보 3곳 이상인 색의 순서 추론")
    return f


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    L = ["# sim_solve_stats.py 출력 (명령: python docs/80_gameplay/tools/sim_solve_stats.py)",
         "## 1. 고정 판 26개 풀이 통계",
         "| 판 | 격자·K | 덮인 칸 | 최대 층 | 모양 확정 색 | 빈칸 소거 | 점유 소거 | 순서(칠 불가) | 순서(직접) | 귀류(사슬) |"
         " 소거 합(단계 수) | 순서 필요 색 | 순서 단계 반복 | 최장 사슬 |"]
    rows = {}
    for b in E.load_fixed():
        tr = E.solve_trace(b["n"], b["target"])
        el = tr["elim"]
        one = sum(v == 1 for v in tr["shape"].values())
        tot = sum(el.values())
        rows[b["id"]] = (b, tr)
        L.append(f"| {b['id']} | {b['n']}x{b['n']}·{len(set(b['target'].values()))} | {len(b['target'])} | {b['depth']} | {one} |"
                 f" {el['빈칸']} | {el['점유']} | {el['순서(칠 불가)']} | {el['순서(직접 모순)']} | {el['순서(추이 모순)']} |"
                 f" {tot} | {tr['need']} | {tr['rounds']} | {max(tr['chain'] or [0])} |")
    # 2. E1 나 묶음 추론 형태
    na = [rows[k] for k in rows if k.startswith("E1나")]
    L += ["", "## 2. E1 나 묶음 5판의 추론 형태"]
    fs = []
    for b, tr in na:
        f = forms(tr)
        fs.append(f)
        L.append(f"- {b['id']}: {sorted(f)} | 순서 필요 색 {tr['need_cols']}")
    common = set.intersection(*fs)
    L.append(f"- 5판 공통 형태: {sorted(common)}")
    for (b, _), f in zip(na, fs):
        others = set.union(*[x for x in fs if x is not f])
        L.append(f"- {b['id']} 에만 있는 형태: {sorted(f - others) or '없음'}")
    # 3. 참가자 1~10 의 4·5번째 판에 1~3번째 판에 없던 형태가 있는가 (10.2.8 회전 배정)
    L += ["", "## 3. 참가자별 (회전 배정) 4·5번째 판의 새 추론 형태 (기계 쪽)",
          "| 참가자 | 나 묶음 제시 순서 | 1~3번째 판 형태 합 | 4·5번째 판에만 나온 형태 |"]
    hit = 0
    for i in range(1, 11):
        idx = [(i - 1 + k) % 5 for k in range(5)]
        first = set.union(*[fs[j] for j in idx[:3]])
        late = set.union(*[fs[j] for j in idx[3:]]) - first
        hit += bool(late)
        L.append(f"| {i} | {'-'.join(str(j + 1) for j in idx)} | {len(first)}종 | {sorted(late) or '없음'} |")
    L.append(f"- 4·5번째 판에 새 형태가 있는 참가자: {hit} / 10 (판 번호 1~5 = #25·#44·#78·#90·#101)")
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))
