# -*- coding: utf-8 -*-
"""재시험 판·연습 판·E7b 연습 마스크·인쇄 도안 생성 (검수 1회차 Q10).
실행: python docs/80_gameplay/tools/gen_retest.py > docs/80_gameplay/tools/output/gen_retest.txt
산출
- boards/retest_v1.json : R1~R5 (E1 재시험 나 묶음, 5x5·6, need 1·1·2·1·2), Q1·Q2 (금 사양 연습 2판, need 1),
                          X1 (E7b 연습: N1 바탕 + 안개 3칸, fog_check 통과)
- test-sheets/print-kit.html : 2cm 격자 용지 4종, 십자 도안 8장, 기호 안내 카드, 기호 스티커 판, R·Q·X 목표판
- test-sheets/answer-key-retest.md : R·Q·X 정답 (진행자용)
조건: 위치 유일 + 무추측 통과 + 덮인 칸 85% 이하 + 1팀 고정 판 26개와 다른 판 + 서로 다른 겹침 구조(dag_signature)
시드 고정 → 재실행 결과 동일 (손 수정 금지)
"""
import html as H
import json
import os
import random
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_core import (BLANK, COLS, COVER_CAP, check_board, dag_signature, fog_check, load_fixed26,  # noqa: E402
                      order_dag, rows_of, seq_text)
from sim_sheets import HEX, KO, SYM, sym_svg  # noqa: E402  (판 W 와 같은 기호 원본 = engine/symbols.js)

SEED = 20261901
ROOT = os.path.normpath(os.path.join(HERE, ".."))
FIXED = load_fixed26(os.path.join(ROOT, "..", "10_idea", "tools", "experiment_boards_output.txt"))
FIXED_G = {tuple(b["g"]) for b in FIXED}
R_NEED = [1, 1, 2, 1, 2]   # 나 묶음 5판: 1팀 03 10.4 "순서 추론 필요 색 2 판 포함" → 3·5번째에 need 2


def pick_boards(rng, want, used_sig):
    """want: need 값 목록. 5x5·6 무작위 걸러내기"""
    out, tried = [], 0
    for need in want:
        while True:
            tried += 1
            cells = rng.sample(range(25), 6)
            cols = list(range(6))
            rng.shuffle(cols)
            seq = list(zip(cols, cells))
            r = check_board(5, 6, seq)
            if not r or not r["unique"] or not r["solved"] or r["need"] != need:
                continue
            if r["covered"] / 25 > COVER_CAP or tuple(r["g"]) in FIXED_G:
                continue
            pos = [None] * 6
            for c, p in seq:
                pos[c] = p
            sig = dag_signature(order_dag(5, r["g"], 6, pos), 6)
            if sig in used_sig:
                continue
            used_sig.add(sig)
            out.append({"n": 5, "k": 6, "need": r["need"], "depth": r["depth"], "covered": r["covered"],
                        "rows": rows_of(5, r["g"]), "answer": seq_text(5, seq), "g": r["g"], "sig": sig})
            break
    return out, tried


def grid_html(n, g, title, fog=()):
    s = [f'<div class="board"><div class="t">{H.escape(title)}</div><table>']
    for r in range(n):
        s.append("<tr>")
        for c in range(n):
            q = r * n + c
            v = g[q]
            if q in fog:
                s.append('<td class="fog">?</td>')
            elif v == BLANK:
                s.append("<td></td>")
            else:
                k = COLS[v]
                s.append(f'<td style="background:{HEX[k]}">{k}<br><small>{KO[k]}</small></td>')
        s.append("</tr>")
    s.append("</table></div>")
    return "".join(s)


def blank_grid(n):
    rows = "".join("<tr>" + "".join("<td></td>" for _ in range(n)) + "</tr>" for _ in range(n))
    return f'<div class="sheet"><div class="t">내 판 {n}×{n} (칸 2cm)</div><table class="g2">{rows}</table></div>'


def cross_svg(k):
    """십자 도안: 칸 5개(가운데 + 상하좌우), 가로·세로 6cm, 팔 폭 2cm. 가운데에 기호"""
    d, fill, w, _ = __import__("sim_sheets").SYMS[k]
    return (f'<div class="cross"><svg width="6cm" height="6cm" viewBox="0 0 30 30">'
            f'<path d="M10 0h10v10h10v10h-10v10h-10v-10h-10v-10h10z" fill="{HEX[k]}" stroke="#000" stroke-width=".3"/>'
            f'<g transform="translate(11 11) scale(.333)">'
            + (f'<path d="{d}" fill="#fff"/>' if fill else
               f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
            + f'</g></svg><div class="cap">{KO[k]} ({k}) · 자르는 선 = 검은 테두리</div></div>')


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    T = time.perf_counter()
    rng = random.Random(SEED)
    used = set()
    for b in FIXED:   # 고정 판 겹침 구조와도 겹치지 않게
        if b["n"] == 5 and b["k"] == 6:
            pos = [None] * 6
            for c, p in b["seq"]:
                pos[c] = p
            used.add(dag_signature(order_dag(5, b["g"], 6, pos), 6))
    R, tr = pick_boards(rng, R_NEED, used)
    Q, tq = pick_boards(rng, [1, 1], used)
    # E7b 연습 마스크: N1(E1 나 #25) + 안개 3칸
    n1 = next(b for b in FIXED if b["name"].endswith("#25"))
    xr = random.Random(SEED + 7)
    for att in range(1, 5001):
        cells = sorted(xr.sample(range(25), 3))
        fc = fog_check(5, n1["g"], 6, cells)
        if fc["ok"]:
            break
    X = {"base": n1["name"], "fog_cells": cells, "attempt": att, "rows_fog": rows_of(5, fc["h"]),
         "rows_full": rows_of(5, n1["g"]), "answer": seq_text(5, n1["seq"])}
    recs = ([dict(id=f"R{i + 1}", use="E1 재시험 나 묶음", **{k: v for k, v in b.items() if k != "g"}) for i, b in enumerate(R)]
            + [dict(id=f"Q{i + 1}", use="금 사양 연습 (집계 안 함)", **{k: v for k, v in b.items() if k != "g"}) for i, b in enumerate(Q)])
    with open(os.path.join(ROOT, "boards", "retest_v1.json"), "w", encoding="utf-8") as f:
        json.dump({"format": "overpaint-boards-v1", "colors": COLS, "blank": ".", "seed": SEED,
                   "note": "검수 1회차 Q10. gen_retest.py 생성, 손 수정 금지", "boards": recs, "e7b_practice": X},
                  f, ensure_ascii=False, indent=1)
    print(f"시드 {SEED} | R 시도 {tr}판 | Q 시도 {tq}판 | X 마스크 {X['attempt']}번째 통과")
    for b in recs:
        print(f"{b['id']} | need {b['need']} | 층 {b['depth']} | 덮인 칸 {b['covered']}/25 | 정답 {b['answer']}")
        for row in b["rows"]:
            print("   " + row)
    print(f"X1 | 바탕 {X['base']} | 안개 칸 {[(q // 5 + 1, q % 5 + 1) for q in X['fog_cells']]}")
    for row in X["rows_fog"]:
        print("   " + row)

    # ---------- 정답지 ----------
    L = ["# 재시험·연습 판 정답지 (진행자용, 참가자에게 안 보이게)", "",
         "> 생성: `python docs/80_gameplay/tools/gen_retest.py` (손 수정 금지). 판 원본: `boards/retest_v1.json`",
         "> 용도: `12_retest-E1-only.md` R1~R5·Q1·Q2, `13_retest-E8-only.md` Q1·Q2, `30_E7b-fog.md` 연습 X1",
         "> 판정·기호 표시·갈린 지점 계산 절차 = `answer-key.md` 와 같음", "",
         "| 판 기호 | 용도 | need | 정답 (떨어뜨리는 순서 한 예, (행,열)) |", "|---|---|---:|---|"]
    for b in recs:
        L.append(f"| {b['id']} | {b['use']} | {b['need']} | {b['answer'].replace(' -> ', ' → ')} |")
    L.append(f"| X1 | E7b 안개 연습 (집계 안 함) | 1 | {X['answer'].replace(' -> ', ' → ')} |")
    L += ["", "X1 안개 칸 (진행자 열기표, 열면 보이는 실제 내용)", "", "| 안개 칸 (행,열) | 실제 내용 |", "|---|---|"]
    for q in X["fog_cells"]:
        v = n1["g"][q]
        L.append(f"| ({q // 5 + 1},{q % 5 + 1}) | {'빈칸' if v == BLANK else COLS[v] + ' ' + KO[COLS[v]]} |")

    # 진행자용 목표판 격자 (검수 2회차 Q10): R1~R5·Q1·Q2·X1. 표기 = answer-key.md 와 같음 (영문 1자 + 한글 1자, · = 빈칸, [ ] = 안개 칸)
    def rows_md(rows, fog=()):
        n = len(rows)
        out = ["|   | " + " | ".join(str(c + 1) for c in range(n)) + " |", "|---|" + "---|" * n]
        for r, row in enumerate(rows):
            cells = []
            for c, ch in enumerate(row.split()):
                v = "·" if ch == "." else ch + KO[ch]
                cells.append(f"[{v}]" if r * n + c in fog else v)
            out.append(f"| **{r + 1}** | " + " | ".join(cells) + " |")
        return out
    for b in recs:
        L += ["", f"## {b['id']} 목표판 (진행자 대조용, 정답: {b['answer'].replace(' -> ', ' → ')})", ""] + rows_md(b["rows"])
    L += ["", f"## X1 목표판 (진행자 대조용, `[ ]` = 안개 칸, 정답: {X['answer'].replace(' -> ', ' → ')})", ""] + rows_md(X["rows_full"], set(X["fog_cells"]))
    with open(os.path.join(ROOT, "test-sheets", "answer-key-retest.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    # ---------- 인쇄 도안 ----------
    css = """<style>
@page { size: A4; margin: 1cm; }
body { font-family: sans-serif; color: #000; margin: 0; }
h1 { font-size: 16pt; } h2 { font-size: 13pt; page-break-before: always; } h2.first { page-break-before: auto; }
.note { font-size: 10pt; }
table.g2 { border-collapse: collapse; } table.g2 td { width: 2cm; height: 2cm; border: 1px solid #000; padding: 0; }
.sheet { display: inline-block; margin: 0 .6cm .6cm 0; vertical-align: top; } .t { font-size: 10pt; margin: 2px 0; }
.cross { display: inline-block; margin: 0 .3cm .3cm 0; text-align: center; } .cap { font-size: 9pt; }
.board { display: inline-block; margin: 0 .5cm .5cm 0; vertical-align: top; }
.board table { border-collapse: collapse; } .board td { width: 1.6cm; height: 1.6cm; border: 1px solid #000; text-align: center;
  font-size: 11pt; font-weight: 700; color: #fff; text-shadow: 0 0 2px #000; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.board td.fog { background: #bbb; color: #000; text-shadow: none; font-size: 18pt; }
.card { border: 2px solid #000; padding: .3cm; display: inline-block; } .card span { display: inline-block; margin: 0 .4cm .2cm 0; font-size: 12pt; }
.card svg { vertical-align: middle; }
.stk { display: grid; grid-template-columns: repeat(10, 1.6cm); gap: .2cm; } .stk div { width: 1.6cm; height: 1.6cm; border: 1px dashed #000;
  display: flex; align-items: center; justify-content: center; font-size: 30pt; font-weight: 700; }
</style>"""
    P = ["<!DOCTYPE html><html lang=\"ko\"><head><meta charset=\"utf-8\"><title>인쇄 도안 (격자·십자·카드·스티커·재시험 판)</title>",
         '<meta name="viewport" content="width=device-width, initial-scale=1">', css, "</head><body>",
         "<h1>사람 실험 인쇄 도안 (8팀, gen_retest.py 생성)</h1>",
         '<p class="note">A4 · 배율 100%(맞춤 끔)로 인쇄. 인쇄 뒤 격자 한 칸을 자로 재어 2cm ± 1mm 확인. 색 판은 색 인쇄, 판 W·카드는 흑백 가능</p>',
         '<h2 class="first">1. 내 판 격자 용지 (칸 한 변 2cm)</h2>']
    P += [blank_grid(n) for n in (3, 4)]
    P += ["<h2>1. 내 판 격자 용지 5×5</h2>", blank_grid(5), "<h2>1. 내 판 격자 용지 6×6</h2>", blank_grid(6)]
    P += ["<h2>2. 색종이 십자 도안 (6cm, 팔 폭 2cm) · 6색 + 빨·파 추가 = 8장</h2>",
          '<p class="note">색 인쇄 후 검은 테두리를 따라 자름. 가운데 기호 = 게임 화면·판 W 와 같은 원본(engine/symbols.js)</p>']
    P += [cross_svg(k) for k in "RBYGPORB"]
    P += ["<h2>3. 기호 안내 카드 (0부부터 탁자에 둠, E11 용)</h2>", '<div class="card">']
    P += [f"<span>{sym_svg(k, 34)} = {KO[k]}</span>" for k in "RBYGPO"]
    P += ["</div>", '<p class="note">기호 이름: ' + " · ".join(f"{SYM[k]} = {KO[k]}" for k in "RBYGPO") + " (잠정안, E11 전 [미검증])</p>",
          "<h2>4. 불일치 기호 스티커 (×·○·△ 각 30, 잘라서 재사용 점착 메모지에 붙임)</h2>", '<div class="stk">']
    P += [f"<div>{m}</div>" for m in ["×"] * 30 + ["○"] * 30 + ["△"] * 30]
    P += ["</div>", "<h2>5. 재시험·연습 목표판 (판 기호만, 정답·사양 없음)</h2>"]
    gs = R + Q
    P += [grid_html(5, b["g"], rid) for b, rid in zip(gs, [f"R{i}" for i in range(1, 6)] + ["Q1", "Q2"])]
    P += [grid_html(5, n1["g"], "X1 (E7b 연습, ? = 안개)", set(X["fog_cells"]))]
    P += ["</body></html>"]
    with open(os.path.join(ROOT, "test-sheets", "print-kit.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(P) + "\n")
    print("저장: boards/retest_v1.json, test-sheets/answer-key-retest.md, test-sheets/print-kit.html")
    print(f"소요 {time.perf_counter() - T:.1f}초")
