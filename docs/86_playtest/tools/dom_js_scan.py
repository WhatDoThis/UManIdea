# -*- coding: utf-8 -*-
"""10팀 답 엿보기 금지 보강 검사 (검수 4회차 수정 목록 4·5·6, 2026-12-08).

사용: python -I -X utf8 dom_js_scan.py <transcript_dir> <docs_dir> <out_dir>
  <transcript_dir> = 원 기록 폴더 (jsonl 6개)
  <docs_dir>       = 저장소 docs/ (게임 HTML 3종 정적 검사용, 읽기만)
  <out_dir>        = logs/ (P4_js_returns.tsv 저장)
출력 (stdout = tools/dom_js_scan_output.txt):
  A절 DOM 반환 문자열 검색: 단독 DOM 호출(get_page_text·read_page·find) 한정 + 묶음(browser_batch) 안 DOM 동작 별도 집계
  B절 JS 반환 원문 (P4 javascript_tool 6회) → <out_dir>/P4_js_returns.tsv
  C절 게임 HTML 3종 숨김 요소 정적 grep (hidden·aria-hidden·display:none·visibility:hidden)
seq = extract_action_logs.py 와 같은 순서 (assistant 메시지의 tool_use 순서, timestamp 있는 행만)
한계: 반환 문자열 = 도구가 돌려준 텍스트만. 화면 이미지 속 글자는 검색 대상 아님
"""
import json, sys, os, re

AGENTS = [("P1a", "agent-a169c96ffe35028d4.jsonl"), ("P1r", "agent-aeef041c130a76c52.jsonl"),
          ("P2", "agent-a4fb6530f686b9ef1.jsonl"), ("P3", "agent-a4cc61846b44ec10d.jsonl"),
          ("P4", "agent-a1895e84c0256473f.jsonl")]
DOM_TOOLS = ("get_page_text", "read_page", "find")
KEYS = ["solution", "answer", "data-ans", "정답", "해답", "aria-hidden", "hidden"]
GAMES = [("덧칠", "80_gameplay/prototypes/overpaint-order.html"),
         ("샘플 1", "10_idea/fun-audit/samples/peel-and-paint.html"),
         ("샘플 2", "10_idea/fun-audit/samples/chain-bloom.html")]
STATIC = [("hidden 속성(태그)", r"<[^>]*\shidden[\s>]"), ("aria-hidden", r"aria-hidden="),
          ("display:none", r"display\s*:\s*none"), ("visibility:hidden", r"visibility\s*:\s*hidden"),
          ("solution/answer 식별자", r"\b(solution|answer|data-ans)\b")]
HOME = re.compile(r"(C:|/c)[\\/]+Users[\\/]+[^\\/\s\"']+", re.I)


def texts(content):
    if isinstance(content, str):
        return [content]
    out = []
    for c in content or []:
        if isinstance(c, dict) and c.get("type") == "text":
            out.append(c.get("text", ""))
    return out


def strip_ctx(t):
    return t.split("\n\n\nTab Context:")[0].split("\n\nTab Context:")[0]


def load(path):
    calls, results = [], {}
    for line in open(path, encoding="utf-8"):
        d = json.loads(line)
        c = d.get("message", {}).get("content") if isinstance(d.get("message"), dict) else None
        if not isinstance(c, list):
            continue
        if d.get("type") == "assistant" and "timestamp" in d:
            for x in c:
                if x.get("type") == "tool_use":
                    calls.append((x["id"], x["name"].split("__")[-1], x.get("input", {})))
        elif d.get("type") == "user":
            for x in c:
                if x.get("type") == "tool_result":
                    results[x.get("tool_use_id")] = texts(x.get("content"))
    return calls, results


def main(src, docs, out):
    print("A. DOM 반환 문자열 검색 (검색어: %s)" % ", ".join(KEYS))
    print("persona\tsolo_dom\tsolo_hits\tbatch_dom_ops\tbatch_hits\t정답_hits(화면 문구)")
    js_rows = []
    for label, fn in AGENTS:
        calls, results = load(os.path.join(src, fn))
        solo = solo_hit = bops = bhit = jung = 0
        for seq, (cid, name, inp) in enumerate(calls, 1):
            res = " ".join(strip_ctx(t) for t in results.get(cid, []))
            low = res.lower()
            hit = [k for k in KEYS if k != "정답" and k.lower() in low]
            if name in DOM_TOOLS:
                solo += 1
                solo_hit += 1 if hit else 0
                jung += low.count("정답")
            elif name == "browser_batch":
                n = sum(1 for a in inp.get("actions", []) if a.get("name", "") in DOM_TOOLS)
                if n:
                    bops += n
                    bhit += 1 if hit else 0
                    jung += low.count("정답")
            if name == "javascript_tool":
                js_rows.append((label, seq, HOME.sub("~", res).replace("\t", " ").replace("\n", " ")))
        print("%s\t%d\t%d\t%d\t%d\t%d" % (label, solo, solo_hit, bops, bhit, jung))
    print("\nB. JS 반환 원문 (%d회) -> %s" % (len(js_rows), os.path.join("logs", "P4_js_returns.tsv")))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "P4_js_returns.tsv"), "w", encoding="utf-8", newline="\n") as w:
        w.write("persona\tseq\treturn_text\n")
        for r in js_rows:
            w.write("%s\t%d\t%s\n" % r)
            print("  %s seq %d: %s" % (r[0], r[1], r[2][:160]))
    print("\nC. 게임 HTML 숨김 요소 정적 grep")
    print("game\t" + "\t".join(k for k, _ in STATIC))
    for g, rel in GAMES:
        s = open(os.path.join(docs, rel), encoding="utf-8").read()
        print(g + "\t" + "\t".join(str(len(re.findall(p, s, re.I))) for _, p in STATIC))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
