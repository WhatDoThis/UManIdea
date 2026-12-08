# -*- coding: utf-8 -*-
"""10팀 페르소나 서브에이전트 원 기록(jsonl)에서 도구 호출 로그를 추출 (검수 3회차 Q1·Q2·Q9 대응, 2026-12-07).

사용: python -I -X utf8 extract_action_logs.py <transcript_dir> <out_dir>
출력:
  <out_dir>/<P>_actions.tsv   seq, KST 시각, 도구, 동작, 대상(조작 요약 포함), 분류
  <out_dir>/board_index.tsv   판별 구간(직전 캡처 저장 다음 행 ~ 이 판 첫 저장 행), 분류별 호출 수, 저장 파일
분류: PLAY(게임 조작) / SHOT(스크린샷·확대) / SAVE(캡처 파일 저장) / DOM(페이지 텍스트·접근성 트리·find) /
      SRC(게임 HTML 원문 접근) / DOC(문서 열람) / JS(페이지 스크립트) / ENV(탭·창·콘솔) / WRITE / OTHER
한계: 원 기록 = 서브에이전트 대화 기록(jsonl). 시각 = 도구 호출 메시지 기록 시각(UTC+9 변환).
      판 경계 = 저장 명령 기준 근사 (경계 인접 1~3행 귀속 오차 가능).
"""
import json, sys, os, re, datetime

AGENTS = [  # (라벨, 파일명)  [확인: 첫 지시문 ROLE 줄 대조, 2026-12-07]
    ("P1a", "agent-a169c96ffe35028d4.jsonl"),  # P1 1회차 (덧칠 값 폐기, 샘플 1·2 값 유지)
    ("P1r", "agent-aeef041c130a76c52.jsonl"),  # P1 덧칠 재플레이
    ("P2",  "agent-a4fb6530f686b9ef1.jsonl"),
    ("P3",  "agent-a4cc61846b44ec10d.jsonl"),
    ("P4",  "agent-a1895e84c0256473f.jsonl"),
    ("V5",  "agent-af6d9b2ba0048953a.jsonl"),  # V5 신호 검산원 (플레이 없음, 열람 순서 확인용)
]
HOME = re.compile(r"(C:|/c)[\\/]+Users[\\/]+[^\\/\s\"']+", re.I)
SAVE = re.compile(r"(p\d?r?_[A-Za-z0-9_\-]+\.jpg)")
GAME = re.compile(r"(overpaint-order|peel-and-paint|chain-bloom)\.html", re.I)
BOARD = re.compile(r"p\d?r?_(overpaint|sample1|peel|sample2|chain)_([a-z]?\d|extra|practice\d|start|board)", re.I)
GAMEKEY = {"overpaint": "덧칠", "sample1": "샘플1", "peel": "샘플1", "sample2": "샘플2", "chain": "샘플2"}
SCORED = {("덧칠", "a2"), ("덧칠", "b2"), ("덧칠", "f1"), ("샘플1", "1"), ("샘플1", "4"), ("샘플1", "6"),
          ("샘플2", "1"), ("샘플2", "4"), ("샘플2", "6")}
# P1a 덧칠 3판 = 폐기 값(공용 탭 오염 의심) → 채점 대상은 P1r
EXCLUDE = {("P1a", "덧칠")}


def kst(ts):
    t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")) + datetime.timedelta(hours=9)
    return t.strftime("%H:%M:%S")


def clean(s, n=160):
    s = HOME.sub("~", str(s)).replace("\t", " ").replace("\n", " ")
    return s[:n]


def classify(name, inp):
    a = inp.get("action", "")
    if name.endswith("computer"):
        if a in ("screenshot", "zoom"):
            return "SHOT", a, clean(inp.get("region", ""))
        if a == "wait":
            return "PLAY", a, str(inp.get("duration", ""))
        tgt = (inp.get("action_summary") or "") + " " + str(inp.get("coordinate") or inp.get("ref") or inp.get("text") or "")
        return "PLAY", a, clean(tgt)
    if name.endswith("navigate") or name.endswith("preview_start"):
        return "PLAY", "navigate", clean(inp.get("url") or inp.get("name") or "")
    if name.endswith("browser_batch"):
        acts = inp.get("actions", [])
        kinds = [x.get("name", "") + ":" + x.get("input", {}).get("action", "") for x in acts]
        js = any(k.startswith("javascript") for k in kinds)
        dom = any(k.startswith(("get_page_text", "read_page", "find")) for k in kinds)
        sums = [x.get("input", {}).get("action_summary", "") for x in acts]
        tgt = ",".join(k.rstrip(":") for k in kinds) + " | " + " / ".join(v for v in sums if v)
        play = any(k.startswith(("computer:left_click", "computer:type", "computer:key", "computer:double_click",
                                 "computer:left_click_drag", "navigate")) for k in kinds)
        return ("JS" if js else "PLAY" if play else "DOM" if dom else "SHOT"), "batch(%d)" % len(acts), clean(tgt, 300)
    if name.endswith(("get_page_text", "read_page", "find")):
        return "DOM", name.split("__")[-1], clean(inp.get("query", inp.get("ref_id", "")))
    if name.endswith("javascript_tool"):
        return "JS", "exec", clean(inp.get("text", ""), 200)
    if name.endswith(("tabs_create", "tabs_context", "tabs_select", "tabs_close", "resize_window",
                      "read_console_messages")) or "chrome" in name:
        return "ENV", name.split("__")[-1], clean(json.dumps(inp, ensure_ascii=False), 100)
    if name == "Read":
        p = inp.get("file_path", "")
        return ("SRC" if GAME.search(p) else "DOC"), "Read", clean(p)
    if name == "Bash":
        c = inp.get("command", "")
        if "blob-" in c and "screens" in c:
            return "SAVE", "cp", ",".join(dict.fromkeys(SAVE.findall(c)))
        if GAME.search(c) and "curl" in c and "/dev/null" in c:
            return "ENV", "curl-status", clean(c, 200)  # 응답 코드만 확인, 본문 폐기
        if GAME.search(c) and re.search(r"\b(cat|grep|sed|head|tail|awk|less|python|node|rg|curl)\b", c):
            return "SRC", "Bash", clean(c, 200)
        if re.search(r"\b(cat|head|sed|grep|tail|doc-outline)\b", c) and ".md" in c:
            return "DOC", "Bash", clean(c, 200)
        return "OTHER", "Bash", clean(c, 200)
    if name in ("Write", "Edit"):
        return "WRITE", name, clean(inp.get("file_path", ""))
    return "OTHER", name, clean(json.dumps(inp, ensure_ascii=False), 100)


def board_keys(files):
    keys = []
    for f in files.split(","):
        m = BOARD.search(f)
        if m:
            k = (GAMEKEY[m.group(1).lower()], m.group(2))
            if k not in keys:
                keys.append(k)
    return keys


def segment(label, rows):
    """판 구간 = 직전 판 종료 다음 행 ~ 이 판 종료 행.
    종료 행 = 이 판 'clear' 캡처를 저장한 첫 SAVE 행, 없으면 다음 판 첫 SAVE 직전까지 이 판의 마지막 SAVE 행."""
    order, files = [], {}
    for i, r in enumerate(rows):
        if r[4] != "SAVE":
            continue
        for f in r[3].split(","):
            ks = board_keys(f)
            if not ks:
                continue
            k = ks[0]
            if k not in files:
                order.append(k)
                files[k] = []
            files[k].append((i, f))
    segs, start = [], 0
    for n, k in enumerate(order):
        nxt_first = files[order[n + 1]][0][0] if n + 1 < len(order) else len(rows)
        clears = [i for i, f in files[k] if "clear" in f]
        cands = [i for i, f in files[k] if i < nxt_first] or [files[k][0][0]]
        end = clears[0] if clears else max(cands)
        end = max(end, start)
        seg = rows[start:end + 1]
        c = {}
        for rr in seg:
            c[rr[4]] = c.get(rr[4], 0) + 1
        first_play = next((rr[0] for rr in seg if rr[4] == "PLAY"), "-")
        scored = "O" if (k in SCORED and (label, k[0]) not in EXCLUDE) else "-"
        segs.append((label, k[0], k[1], scored, first_play, rows[end][0], "%d~%d" % (start + 1, end + 1),
                     c.get("PLAY", 0), c.get("SHOT", 0), c.get("DOM", 0),
                     c.get("SRC", 0), c.get("JS", 0), c.get("DOC", 0), ",".join(f for _, f in files[k])))
        start = end + 1
    return segs


def main(src, out):
    os.makedirs(out, exist_ok=True)
    summary, all_segs, access = [], [], []
    for label, fn in AGENTS:
        rows = []
        for line in open(os.path.join(src, fn), encoding="utf-8"):
            d = json.loads(line)
            if d.get("type") != "assistant" or "timestamp" not in d:
                continue
            c = d["message"].get("content")
            if not isinstance(c, list):
                continue
            for x in c:
                if x.get("type") == "tool_use":
                    cat, act, tgt = classify(x["name"], x.get("input", {}))
                    rows.append((kst(d["timestamp"]), x["name"].split("__")[-1], act, tgt, cat))
        with open(os.path.join(out, label + "_actions.tsv"), "w", encoding="utf-8", newline="\n") as w:
            w.write("seq\tkst\ttool\taction\ttarget\tclass\n")
            for i, r in enumerate(rows, 1):
                w.write("%d\t%s\n" % (i, "\t".join(r)))
        segs = segment(label, rows)
        all_segs.extend(segs)
        last_scored = max((g[5] for g in segs if g[3] == "O"), default="-")
        for i, r in enumerate(rows, 1):
            if r[4] in ("SRC", "JS", "DOC"):
                access.append((label, i, r[0], r[4], "전" if r[0] < last_scored else "후", r[3][:90]))
        cnt = {}
        for r in rows:
            cnt[r[4]] = cnt.get(r[4], 0) + 1
        summary.append((label, len(rows), rows[0][0], rows[-1][0], cnt, last_scored))
    with open(os.path.join(out, "board_index.tsv"), "w", encoding="utf-8", newline="\n") as w:
        w.write("persona\tgame\tboard\tscored\tfirst_play\tend_kst\tseq_range\tplay\tshot\tdom\tsrc\tjs\tdoc\tfiles\n")
        for g in all_segs:
            w.write("\t".join(str(x) for x in g) + "\n")
    with open(os.path.join(out, "file_access.tsv"), "w", encoding="utf-8", newline="\n") as w:
        w.write("persona\tseq\tkst\tclass\tvs_last_scored_save\ttarget\n")
        for a in access:
            w.write("\t".join(str(x) for x in a) + "\n")
    sc = [g for g in all_segs if g[3] == "O"]
    print("segments=%d scored=%d in_scored_segments: SRC=%d JS=%d DOC=%d" % (len(all_segs), len(sc),
          sum(g[10] for g in sc), sum(g[11] for g in sc), sum(g[12] for g in sc)))
    # 1→4판 소요 (정의 1개: 1판 구간 첫 조작 시각 ~ 4판 구간 종료 = 4판 클리어 캡처 저장 시각, 경유 2·3판 포함)
    sec = lambda h: int(h[:2]) * 3600 + int(h[3:5]) * 60 + int(h[6:8])
    for g_name in ("샘플1", "샘플2"):
        for p in ("P1a", "P2", "P3", "P4"):
            b1 = next((g for g in all_segs if g[0] == p and g[1] == g_name and g[2] == "1"), None)
            b4 = next((g for g in all_segs if g[0] == p and g[1] == g_name and g[2] == "4"), None)
            if b1 and b4 and b1[4] != "-":
                print("  span1to4 %s %-4s %s~%s %ds" % ("S1" if g_name == "샘플1" else "S2", p, b1[4], b4[5],
                                                       sec(b4[5]) - sec(b1[4])))
    for s in summary:
        print("%-4s calls=%3d %s~%s last_scored_save=%s %s" % (s[0], s[1], s[2], s[3], s[5],
              " ".join("%s=%d" % kv for kv in sorted(s[4].items()))))
    for a in access:
        print("  access %-4s #%-3d %s %-3s %s" % a[:5])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
