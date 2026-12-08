# -*- coding: utf-8 -*-
"""시험지용 판 제작·검증·인쇄본 생성 (팀원 5). 표준 라이브러리만.

실행: python docs/80_gameplay/tools/sim_sheets.py
출력
  output/sim_sheets.txt          : 8팀 제작 판(연습 2, E10 2방울) 풀이 가능 검증 + E9 혼합 판 검증
  test-sheets/boards-print.md    : 참가자용 판 인쇄본 (정답 없음, 판 기호만)
  test-sheets/boards-print.html  : 같은 판의 색 인쇄본 (외부 요청 없는 단일 HTML)
  test-sheets/answer-key.md      : 진행자용 정답지 (참가자에게 보이지 않게 분리)
고정 판 출처: docs/10_idea/tools/experiment_boards_output.txt (sim_engine.load_fixed 로 읽음, 수정 없음)
E9 혼합 판 출처: docs/10_idea/members/02_inkgrid-variants.md 4.1 예시 판 (V1 규칙: 2색 이상 닿은 칸 = 탁색 M)
E7b 안개 판 출처: docs/80_gameplay/boards/fog_e7b.json 의 e7b_set=true 9판 (팀원 4, 읽기만 함)
  - 바탕 판·비율·안개 칸·정답을 그대로 옮기고, gen_core.fog_check(팀원 4 검증기, import 만)로 다시 판정
  - test-sheets/30_E7b-fog.md 의 '판 배정표' 구간(표시 주석 사이)도 이 스크립트가 다시 씀
"""
import itertools
import json
import os
import re
import sys

sys.dont_write_bytecode = True
import sim_engine as E  # noqa: E402
import gen_core as GC  # noqa: E402  (팀원 4 파일, 읽기·import 만)

HERE = os.path.dirname(os.path.abspath(__file__))
FOG_JSON = os.path.normpath(os.path.join(HERE, "..", "boards", "fog_e7b.json"))
FOG_BEGIN = "<!-- sim_sheets.py:E7b-assign BEGIN (손 수정 금지) -->"
FOG_END = "<!-- sim_sheets.py:E7b-assign END -->"
SHEETS = os.path.normpath(os.path.join(HERE, "..", "test-sheets"))
OUT = os.path.join(HERE, "output", "sim_sheets.txt")
KO = {"R": "빨", "B": "파", "Y": "노", "G": "초", "P": "보", "O": "주", "M": "탁"}
def load_symbols():
    """색각 대비 기호 단일 원본 prototypes/engine/symbols.js → {색: (경로, 채움 여부, 선 굵기, 이름)} (검수 1회차 Q8)"""
    import re
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prototypes", "engine", "symbols.js"),
               encoding="utf-8").read()
    out = {}
    pat = r"\n    ([RBYGPO]): \{ d: '([^']+)', (f|s): ([0-9]+), label: '([^']+)' \}"
    for k, d, kind, w, label in re.findall(pat, src):
        out[k] = (d, kind == "f", int(w), label)
    assert sorted(out) == sorted("RBYGPO"), out
    return out


SYMS = load_symbols()
SYM = {k: v[3] for k, v in SYMS.items()}   # md 표에는 기호 이름 (원본 = engine/symbols.js, 잠정안)


def sym_svg(k, px=30):
    d, fill, w, _ = SYMS[k]
    paint = 'fill="#000"' if fill else f'fill="none" stroke="#000" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return f'<svg width="{px}" height="{px}" viewBox="0 0 24 24" aria-label="{SYM[k]}"><path d="{d}" {paint}/></svg>'
HEX = {"R": "#d7263d", "B": "#1b6ca8", "Y": "#f2c14e", "G": "#2e933c", "P": "#7b2d8e", "O": "#f26419", "M": "#6b5e4f"}

# ---------------------------------------------------------------- 8팀 제작 판
PRACTICE1 = (3, [("R", (1, 1))])                         # 3x3, 방울 1 (03 7.2 첫 판)
PRACTICE2 = (4, [("B", (1, 1)), ("R", (2, 2))])          # 4x4, 십자 2개 겹침, 방울 2 (03 7.2 둘째 판)
E10_TWO = (5, [("R", (1, 1)), ("B", (1, 3)), ("R", (3, 3)), ("B", (3, 1))])   # 5x5, 2색 x 2방울 (참고 기록용)
E9_MIX_ROWS = [". R B . .", "R M M B .", ". R M . .", ". Y Y Y .", ". . Y . ."]  # m02 4.1


def solve_multi(n, g):
    """같은 색 여러 방울 허용 전수 탐색. 색별 방울 수는 목표판에서 알 수 없으므로 인자로 받지 않고
    E10 판 전용으로 R 2·B 2 를 가정. 반환: 목표판을 만드는 (위치 다중집합) 목록, 순서 포함 해 수"""
    ok = [p for p in itertools.product(range(n), repeat=2) if E.blank_ok(n, g, p)]
    sols, total = set(), 0
    for rs in itertools.combinations(ok, 2):
        for bs in itertools.combinations([p for p in ok if p not in rs], 2):
            drops = [("R", rs[0]), ("R", rs[1]), ("B", bs[0]), ("B", bs[1])]
            hit = sum(E.paint(n, [drops[i] for i in perm]) == g for perm in itertools.permutations(range(4)))
            if hit:
                sols.add((rs, bs))
                total += hit
    return sols, total


def mix_paint(n, drops):
    cnt = {}
    for c, p in drops:
        for q in E.cross(n, p):
            cnt.setdefault(q, set()).add(c)
    return {q: (next(iter(s)) if len(s) == 1 else "M") for q, s in cnt.items()}


def solve_mix(n, g, cols):
    cells = list(itertools.product(range(n), repeat=2))
    return [combo for combo in itertools.permutations(cells, len(cols))
            if mix_paint(n, list(zip(cols, combo))) == g]


# ---------------------------------------------------------------- 인쇄 도우미
def grid_md(n, g, show_letters=True, sym=False, mask=None, mark=False):
    """mask: 안개 칸 집합. mark=False → 참가자용('?'), mark=True → 진행자용('[R빨]' 처럼 괄호로 안개 칸 표시)"""
    head = "|   | " + " | ".join(str(c + 1) for c in range(n)) + " |"
    sep = "|---|" + "---|" * n
    rows = [head, sep]
    for r in range(n):
        cells = [(SYM[g[(r, c)]] if sym else (f"{g[(r, c)]}{KO[g[(r, c)]]}" if show_letters else "  "))
                 if (r, c) in g else "·" for c in range(n)]
        if mask:
            cells = [(f"[{cells[c]}]" if mark else "?") if (r, c) in mask else cells[c] for c in range(n)]
        rows.append(f"| **{r + 1}** | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def blank_md(n):
    head = "|   | " + " | ".join(str(c + 1) for c in range(n)) + " |"
    return "\n".join([head, "|---|" + "---|" * n] + [f"| **{r + 1}** | " + " | ".join("  " for _ in range(n)) + " |"
                                                       for r in range(n)])


def grid_html(n, g, title, mask=None, sym=False):
    s = [f'<div class="board"><div class="t">{title}</div><table>']
    for r in range(n):
        s.append("<tr>")
        for c in range(n):
            v = g.get((r, c))
            if mask and (r, c) in mask:
                s.append('<td class="fog">?</td>')
            elif v and sym:
                s.append(f'<td>{sym_svg(v)}</td>')
            elif v:
                s.append(f'<td style="background:{HEX[v]}">{v}<br><small>{KO[v]}</small></td>')
            else:
                s.append('<td></td>')
        s.append("</tr>")
    s.append("</table></div>")
    return "".join(s)


def seq_str(seq):
    return " → ".join(f"{c}({p[0] + 1},{p[1] + 1})" for c, p in seq)


# ---------------------------------------------------------------- E7b 안개 판 (팀원 4 JSON)
def load_fog():
    """fog_e7b.json 의 e7b_set 9판 → {바탕 번호: dict(ratio, mask(set of (r,c)), cells, rows_fog, rows_full, answer)}"""
    with open(FOG_JSON, encoding="utf-8") as fh:
        d = json.load(fh)
    n = d["n"]
    out = {}
    for b in d["boards"]:
        if not b["e7b_set"]:
            continue
        no = int(re.search(r"#(\d+)", b["base"]).group(1))
        out[no] = {"n": n, "k": d["k"], "ratio": b["ratio"], "cells": b["fog_cells"],
                   "mask": {(i // n, i % n) for i in b["fog_cells"]}, "rows_fog": b["rows_fog"],
                   "rows_full": b["rows_full"], "answer": b["answer"], "seed": b["seed"], "base": b["base"]}
    return out


def cell_str(q):
    return f"({q[0] + 1},{q[1] + 1})"


def fog_verify(fx_board, fb):
    """옮긴 값 검증: (1) rows_full = 1팀 바탕 판 (2) answer 순서로 칠하면 바탕 판 (3) rows_fog 의 ? = fog_cells
    (4) gen_core.fog_check 재판정 ok"""
    n = fb["n"]
    _, full = E.parse(fb["rows_full"])
    ok1 = full == fx_board["target"]
    ans = [(c, (int(r) - 1, int(k) - 1)) for c, r, k in re.findall(r"([A-Z])\((\d),(\d)\)", fb["answer"])]
    ok2 = E.paint(n, ans) == fx_board["target"]
    qs = {(r, c) for r in range(n) for c, v in enumerate(fb["rows_fog"][r].split()) if v == "?"}
    ok3 = qs == fb["mask"]
    g = [GC.COLS.index(full[(r, c)]) if (r, c) in full else GC.BLANK for r in range(n) for c in range(n)]
    fc = GC.fog_check(n, g, fb["k"], fb["cells"])
    return ok1, ok2, ok3, fc["ok"], ans


# ---------------------------------------------------------------- 판 목록 (참가자용 기호)
FOG = {}   # F 기호 → (고정 판 id, 고정 판, 안개 판)


def board_list():
    fx = {b["id"]: b for b in E.load_fixed()}
    out = []
    n1, s1 = PRACTICE1
    out.append(("P1", "연습 1", "0부", n1, E.paint(n1, s1), s1, "8팀 제작 (03 7.2 첫 판)"))
    n2, s2 = PRACTICE2
    out.append(("P2", "연습 2", "0부", n2, E.paint(n2, s2), s2, "8팀 제작 (03 7.2 둘째 판)"))
    for code, fid in (("G1", "E1가-월화#1"), ("G2", "E1가-수목#1"), ("N1", "E1나-금#25"), ("N2", "E1나-금#44"),
                      ("N3", "E1나-금#78"), ("N4", "E1나-금#90"), ("N5", "E1나-금#101"), ("H1", "E8-금#4"),
                      ("H2", "E8-금#46"), ("M2", "E9-덧칠#1"), ("C1", "E10-색당1개#2"),
                      ("T1", "E12-토#2325"), ("T2", "E12-토#3600"), ("T3", "E12-토#4628"),
                      ("U1", "E12-일#273"), ("U2", "E12-일#1217"), ("U3", "E12-일#1927")):
        b = fx[fid]
        out.append((code, fid, fid.split("-")[0], b["n"], b["target"], b["ans"], "1팀 고정 판"))
    fog = load_fog()
    for i, fid in enumerate([k for k in fx if k.startswith("E7b")], 1):
        b = fx[fid]
        fb = fog[b["no"]]
        FOG[f"F{i}"] = (fid, b, fb)
        out.append((f"F{i}", fid, "E7b", b["n"], b["target"], b["ans"],
                    f"1팀 바탕 판 + 팀원 4 안개 {round(fb['ratio'] * 100)}% (fog_e7b.json)"))
    n10, s10 = E10_TWO
    out.append(("C2", "E10 같은 색 2방울 (참고 기록용)", "E10", n10, E.paint(n10, s10), s10, "8팀 제작"))
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    L = ["# sim_sheets.py 출력 (명령: python docs/80_gameplay/tools/sim_sheets.py)"]
    # 1) 연습 판 2개
    for name, (n, seq) in (("연습 1 (3x3, 방울 1)", PRACTICE1), ("연습 2 (4x4, 십자 2개 겹침, 방울 2)", PRACTICE2)):
        g = E.paint(n, seq)
        sa = E.solve_all(n, g, limit=5)
        lb = E.level_b(n, g)
        L += [f"== {name}", E.show(n, g), f"  정답: {seq_str(seq)}",
              f"  전수 탐색 (위치 조합 수, 순서 포함 해 수): {sa} | 깊이 1 귀류 풀이 확정: {all(len(v) == 1 for v in lb.values())}"]
        if len(seq) == 2:
            rev = list(reversed(seq))
            i, c, m = E.diverge(n, g, rev)
            L.append(f"  반대 순서({seq_str(rev)}) 기호: {{{', '.join(f'({q[0] + 1},{q[1] + 1}):{v}' for q, v in m.items())}}}"
                     f" | 갈린 지점 {i}번째 {c}")
    # 2) E10 2방울 판
    n, seq = E10_TWO
    g = E.paint(n, seq)
    sols, total = solve_multi(n, g)
    L += ["== E10 같은 색 2방울 판 (5x5, R 2 + B 2, 참고 기록용)", E.show(n, g), f"  정답(한 예): {seq_str(seq)}",
          f"  전수 탐색: 위치 다중집합 {len(sols)}개, 순서 포함 해 {total}개 | 해: {sorted(sols)}"]
    # 3) E9 혼합 판 (V1 규칙)
    n9, g9 = E.parse(E9_MIX_ROWS)
    sm = solve_mix(n9, g9, ("R", "B", "Y"))
    L += ["== E9 혼합 쪽 판 (m02 4.1, V1 규칙: 2색 이상 = 탁색 M)", E.show(n9, g9),
          f"  전수 탐색 해 수: {len(sm)} | 해: {[seq_str(list(zip('RBY', s))) for s in sm]}"]
    # 4) E11 짚을 칸: E1 가 수목 판에서 색마다 읽는 순서로 첫 칸
    fx = {b["id"]: b for b in E.load_fixed()}
    g11 = fx["E1가-수목#1"]["target"]
    pts = {}
    for q in sorted(g11):
        pts.setdefault(g11[q], q)
    L.append("== E11 짚을 6칸 (E1가-수목#1, 색마다 읽는 순서로 첫 칸): " +
             ", ".join(f"{c}({q[0] + 1},{q[1] + 1})" for c, q in sorted(pts.items(), key=lambda x: x[1])))
    # 5) E7b 안개 9판: fog_e7b.json 에서 옮긴 값 검증
    bl = board_list()
    L.append("== E7b 안개 9판 (boards/fog_e7b.json e7b_set, 팀원 4) 옮김 검증: "
             "(1) 바탕 판 = 1팀 고정 판 (2) 정답 순서로 칠하면 바탕 판 (3) ? 위치 = fog_cells (4) gen_core.fog_check 재판정")
    fog_all = True
    for code, (fid, b, fb) in FOG.items():
        r = fog_verify(b, fb)
        fog_all &= all(r[:4])
        L.append(f"  {code} {fid} | 비율 {round(fb['ratio'] * 100)}% | 안개 {len(fb['cells'])}칸 "
                 f"({len(fb['cells']) / (fb['n'] ** 2) * 100:.1f}%) | 시드 {fb['seed']} | "
                 f"(1) {r[0]} (2) {r[1]} (3) {r[2]} (4) {r[3]} | 안개 칸 " +
                 " ".join(cell_str(q) for q in sorted(fb["mask"])))
    L.append(f"  9판 전부 통과: {fog_all}")
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))

    # ---------------- 인쇄본
    os.makedirs(SHEETS, exist_ok=True)
    md = ["# 참가자용 판 인쇄본 (정답 없음)", "",
          "> 대상: 진행자가 인쇄해 참가자 앞에 놓는 목표판. 판 기호(P1·G1·N1 …)만 적고 사양·정답은 적지 않음",
          "> 생성: `python docs/80_gameplay/tools/sim_sheets.py` (손으로 고치지 말 것) / 색 인쇄본: `boards-print.html`",
          "> 표기: 칸마다 영문 1자 + 한글 1자 (R빨 B파 Y노 G초 P보 O주, 혼합 판만 M탁). `·` = 빈칸", ""]
    for code, name, grp, n, g, seq, src in bl:
        md += [f"## 판 {code}", "", f"- 방울 수: {len(seq)}개" + (" (같은 색 2개씩)" if code == "C2" else " (색마다 1개)"), "",
               "목표판", "", grid_md(n, g, mask=FOG[code][2]["mask"] if code in FOG else None), ""]
        if code in FOG:
            md += [f"- `?` = 안개 칸 {len(FOG[code][2]['cells'])}개. 짚으면 진행자가 토큰 1개를 받고 그 칸 내용을 알려 줌", ""]
        md += ["내 판 (색종이를 놓는 칸, 목표판과 같은 크기)", "", blank_md(n), ""]
    md += ["## 판 M1 (E9 혼합 쪽, 다른 규칙)", "", "- 규칙: 두 색 이상이 닿은 칸은 탁색(M). 방울 3개 (R·B·Y 각 1)", "",
           grid_md(n9, g9), "", "내 판", "", blank_md(n9), "",
           "## 판 W (E11 흑백 인쇄용: G2 와 같은 판, 색 대신 기호만)", "", grid_md(fx["E1가-수목#1"]["n"], g11, sym=True), "",
           "- 기호 = 단일 원본 `prototypes/engine/symbols.js` (게임 화면·E11 시트와 같음, 잠정안): " + ", ".join(f"{SYM[c]} = {KO[c]}" for c in "RBYGPO"),
           "- 기호 안내 카드: 위 대응 1줄을 따로 인쇄해 0부부터 탁자에 둠 (게임 화면에서 색과 기호를 함께 보는 조건과 맞춤) [추정]",
           "- W 판에는 영문·한글 색 이름을 넣지 않음 (넣으면 기호 변별이 아니라 글자 읽기가 됨)"]
    with open(os.path.join(SHEETS, "boards-print.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")

    html = ['<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>판 인쇄본</title><style>',
            "body{font-family:sans-serif;margin:12px}.board{display:inline-block;margin:10px;vertical-align:top;page-break-inside:avoid}",
            ".t{font-weight:bold;margin-bottom:4px}table{border-collapse:collapse}td{width:44px;height:44px;border:1px solid #444;",
            "text-align:center;font-size:15px;color:#fff;text-shadow:0 0 2px #000}td small{font-size:11px}",
            "td.fog{background:#bbb;color:#000;text-shadow:none}.bw td{background:#fff!important;color:#000;text-shadow:none}",
            "@media print{.noprint{display:none}}</style></head><body>",
            '<p class="noprint">참가자용 목표판 색 인쇄본. 정답은 answer-key.md (진행자용). 생성: sim_sheets.py</p>']
    for code, name, grp, n, g, seq, src in bl:
        html.append(grid_html(n, g, f"판 {code}", mask=FOG[code][2]["mask"] if code in FOG else None))
    html.append(grid_html(n9, g9, "판 M1 (혼합 규칙)"))
    html.append('<div class="bw">' + grid_html(fx["E1가-수목#1"]["n"], g11, "판 W (E11 흑백, 기호 = symbols.js)", sym=True) + "</div>")
    html.append("</body></html>")
    with open(os.path.join(SHEETS, "boards-print.html"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(html) + "\n")

    ak = ["# 진행자용 정답지 (참가자에게 보이지 않게 보관)", "",
          "> 용도: 판정(K개가 다 놓였을 때 목표판과 칸별 대조), '정답 보기', 판 기호 ↔ 실험 판 대응",
          "> 생성: `python docs/80_gameplay/tools/sim_sheets.py` / 정답 순서는 한 예. 순서가 다른 정답이 있으면 목표판 일치로 판정", "",
          "| 판 기호 | 실험 판 | 출처 | 방울 | 정답(떨어뜨리는 순서 한 예, (행,열)) |", "|---|---|---|---:|---|"]
    for code, name, grp, n, g, seq, src in bl:
        ak.append(f"| {code} | {name} | {src} | {len(seq)} | {seq_str(seq)} |")
    ak.append(f"| M1 | E9 혼합 쪽 | 1팀 m02 4.1 | 3 | {seq_str(list(zip('RBY', sm[0])))} (혼합이라 순서 무관) |")
    ak.append(f"| W | E11 흑백 (G2 와 같은 판) | 1팀 고정 판 | - | 짚을 칸: " +
              ", ".join(f"{c}({q[0] + 1},{q[1] + 1})" for c, q in sorted(pts.items(), key=lambda x: x[1])) + " |")
    ak += ["", "## 갈린 지점 손 계산 절차 (03 3.1 정의 그대로)", "",
           "1) 진행자 기록지에 참가자가 놓은 순서(1~K번째 색)를 적어 둠",
           "2) 목표판과 내 판을 칸별로 대조 → 다른 칸에 기호 스티커: 내 판 색·목표 빈칸 = ×, 내 판 빈칸·목표 색 = ○, 색이 다름 = △",
           "3) 다른 칸마다 책임 방울 = 내 판 그 칸에 보이는 색 (내 판이 빈칸이면 목표판 그 칸 색)",
           "   - 예외 C2 (같은 색 2방울 판): 내 판 그 칸에 색이 있으면 그 칸을 덮은 방울 중 **가장 나중에 놓은 방울**, 내 판이 빈칸이면 목표 색 방울 중 **가장 먼저 놓은 방울** (놓지 않은 색이면 그 칸 건너뜀). 근거 `01_core-rules-spec.md` 4.1",
           "4) 책임 방울 가운데 가장 먼저 놓인 것의 순번 n → \"n번째 방울부터 달라졌습니다\"",
           "5) 기호와 순번 외의 말(정답 칸, 정답 순서, 어느 방울을 되감으라는 말)은 하지 않음"]
    ak += ["", "## E7b 안개 칸 열기표 (참가자가 `?` 칸을 짚으면 이 표의 내용을 알려 줌)", "",
           "> 출처: `boards/fog_e7b.json` e7b_set 9판 (팀원 4). 아래 F 목표판의 `[ ]` 칸 = 안개 칸", "",
           "| 판 기호 | 바탕 판 | 안개 비율 | 안개 칸 수 | 안개 칸 (행,열) = 실제 내용 |", "|---|---|:---:|---:|---|"]
    for code, (fid, b, fb) in FOG.items():
        ak.append(f"| {code} | {fid} | {round(fb['ratio'] * 100)}% | {len(fb['cells'])} | " +
                  ", ".join(f"{cell_str(q)}=" + (b['target'][q] + KO[b['target'][q]] if q in b['target'] else '빈칸')
                            for q in sorted(fb["mask"])) + " |")
    for code, name, grp, n, g, seq, src in bl:
        ak += ["", f"## {code} 목표판 (진행자 대조용, 정답: {seq_str(seq)})", "",
               grid_md(n, g, mask=FOG[code][2]["mask"] if code in FOG else None, mark=True)]
    # 검수 2회차 Q10: M1 (E9 혼합 쪽) 진행자 대조용 목표판 격자
    ak += ["", "## M1 목표판 (진행자 대조용, 혼합 규칙: 두 색 이상 닿은 칸 = M탁, 정답: " + seq_str(list(zip('RBY', sm[0]))) + ")", "",
           grid_md(n9, g9)]
    with open(os.path.join(SHEETS, "answer-key.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(ak) + "\n")

    # ---------------- 30_E7b-fog.md 판 배정표 (표시 주석 사이만 다시 씀)
    tab = [FOG_BEGIN, "",
           "| 판 기호 | 바탕 판 | 안개 비율 | 안개 칸 수 | 안개 칸 목록 (행,열) | 출처 파일 |",
           "|---|---|:---:|---:|---|---|"]
    for code, (fid, b, fb) in FOG.items():
        tab.append(f"| {code} | E7b #{b['no']} | {round(fb['ratio'] * 100)}% | {len(fb['cells'])} | " +
                   " ".join(cell_str(q) for q in sorted(fb["mask"])) +
                   f" | `boards/fog_e7b.json` (시드 {fb['seed']}) |")
    tab += ["", f"- 옮김 검증 9판 전부 통과: {fog_all} (`tools/output/sim_sheets.txt` E7b 항목)",
            "- 정답 순서와 안개 칸 실제 내용은 진행자용 `answer-key.md` 에만 둠 (참가자 앞에 두는 이 표에는 넣지 않음)",
            "", FOG_END]
    p30 = os.path.join(SHEETS, "30_E7b-fog.md")
    with open(p30, encoding="utf-8") as fh:
        t30 = fh.read()
    i0, i1 = t30.find(FOG_BEGIN), t30.find(FOG_END)
    if i0 >= 0 and i1 > i0:
        t30 = t30[:i0] + "\n".join(tab) + t30[i1 + len(FOG_END):]
        with open(p30, "w", encoding="utf-8") as fh:
            fh.write(t30)
    else:
        print("경고: 30_E7b-fog.md 에 판 배정표 표시 주석이 없음 → 표를 쓰지 않음")
