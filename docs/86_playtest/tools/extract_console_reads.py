# -*- coding: utf-8 -*-
"""콘솔 읽기 호출·반환 원문 추출 (검수 3회차 Q4 2) 대응, 2026-12-07 팀장).
사용: python -I -X utf8 extract_console_reads.py <transcript_dir>
출력(표준 출력): 라벨, KST 시각, 탭, 직전 이동 URL의 게임, 반환 요지(80자)
한계: 게임 귀속 = 같은 탭의 직전 navigate URL 기준. browser_batch 안 콘솔 읽기 포함.
"""
import json, os, re, sys, datetime

AGENTS = [("P1a", "agent-a169c96ffe35028d4.jsonl"), ("P1r", "agent-aeef041c130a76c52.jsonl"),
          ("P2", "agent-a4fb6530f686b9ef1.jsonl"), ("P3", "agent-a4cc61846b44ec10d.jsonl"),
          ("P4", "agent-a1895e84c0256473f.jsonl")]
GAME = {"overpaint-order": "덧칠", "peel-and-paint": "샘플1", "chain-bloom": "샘플2"}


def kst(ts):
    t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")) + datetime.timedelta(hours=9)
    return t.strftime("%H:%M:%S")


def game_of(url):
    for k, v in GAME.items():
        if k in (url or ""):
            return v
    return "-"


def text_of(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return " ".join(x.get("text", "") for x in c if isinstance(x, dict))
    return ""


def main(src):
    total = {}
    for label, fn in AGENTS:
        calls, results, last_url, seen = [], {}, {}, set()
        for line in open(os.path.join(src, fn), encoding="utf-8"):
            d = json.loads(line)
            c = d.get("message", {}).get("content")
            if not isinstance(c, list):
                continue
            for x in c:
                if x.get("type") == "tool_use" and x["id"] not in seen:
                    seen.add(x["id"])
                    name, inp = x["name"], x.get("input", {})
                    subs = [(name, inp)]
                    if name.endswith("browser_batch"):
                        subs = [(a.get("name", ""), a.get("input", {})) for a in inp.get("actions", [])]
                    for n, i in subs:
                        tab = i.get("tabId", "-")
                        if n.endswith("navigate") and i.get("url"):
                            last_url[tab] = i["url"]
                        if n.endswith("read_console_messages"):
                            calls.append((x["id"], kst(d["timestamp"]), tab, game_of(last_url.get(tab, ""))))
                elif x.get("type") == "tool_result":
                    results[x.get("tool_use_id")] = text_of(x.get("content"))
        for cid, t, tab, g in calls:
            r = re.sub(r"\s+", " ", results.get(cid, "(반환 없음)"))[:80]
            print("%-4s %s %-6s %-4s %s" % (label, t, tab, g, r))
            total[label] = total.get(label, 0) + 1
    print("calls", total)


if __name__ == "__main__":
    main(sys.argv[1])
