# -*- coding: utf-8 -*-
"""페르소나 원 기록 동결 (검수 3회차 Q9 대응, 2026-12-07)
원 대화 기록(jsonl)의 Write → Edit 순서를 그대로 재적용해 플레이 직후 최초 기록지 본문을 복원·저장.
사용: python -I -X utf8 freeze_raw_records.py <transcript_dir> <out_dir>
출력: <out_dir>/<P>_original.md + 각 파일 SHA-256 앞 12자 (표준 출력)
"""
import json, os, sys, hashlib, datetime

AGENTS = [("P1a", "agent-a169c96ffe35028d4.jsonl"), ("P1r", "agent-aeef041c130a76c52.jsonl"),
          ("P2", "agent-a4fb6530f686b9ef1.jsonl"), ("P3", "agent-a4cc61846b44ec10d.jsonl"),
          ("P4", "agent-a1895e84c0256473f.jsonl"), ("V5", "agent-af6d9b2ba0048953a.jsonl")]


def main(src, out):
    os.makedirs(out, exist_ok=True)
    for label, fn in AGENTS:
        text, ops, last = None, [], "-"
        seen = set()
        for line in open(os.path.join(src, fn), encoding="utf-8"):
            d = json.loads(line)
            if d.get("type") != "assistant":
                continue
            c = d["message"].get("content")
            if not isinstance(c, list):
                continue
            for x in c:
                if x.get("type") != "tool_use" or x["id"] in seen or x["name"] not in ("Write", "Edit"):
                    continue
                if "members" not in x["input"].get("file_path", "").replace("\\", "/"):
                    continue
                seen.add(x["id"])
                inp = x["input"]
                ts = d.get("timestamp", "")
                if ts:
                    t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")) + datetime.timedelta(hours=9)
                    last = t.strftime("%H:%M:%S")
                if x["name"] == "Write":
                    text = inp["content"]
                    ops.append("Write@" + last)
                elif text is not None and inp["old_string"] in text:
                    text = text.replace(inp["old_string"], inp["new_string"], -1 if inp.get("replace_all") else 1)
                    ops.append("Edit@" + last)
                else:
                    ops.append("Edit-miss@" + last)
        p = os.path.join(out, label + "_original.md")
        with open(p, "w", encoding="utf-8", newline="\n") as w:
            w.write(text)
        h = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
        print("%-4s lines=%4d sha256=%s ops=%s" % (label, text.count("\n") + 1, h, ",".join(ops)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
