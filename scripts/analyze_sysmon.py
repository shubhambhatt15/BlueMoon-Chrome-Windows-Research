#!/usr/bin/env python3
"""Offline heuristic for Sysmon Event ID 1 JSONL exports. Not a CVE detector."""
import json
import sys
from pathlib import Path

BROWSER_HINTS = ("chrome.exe", "msedge.exe", "brave.exe", "firefox.exe")
SHELL_HINTS = ("cmd.exe", "powershell.exe", "pwsh.exe", "wscript.exe", "cscript.exe",
               "rundll32.exe", "mshta.exe", "regsvr32.exe")

def basename(value):
    return str(value or "").replace("/", "\\").split("\\")[-1].lower()

def analyze(events):
    alerts = []
    for event in events:
        eid = str(event.get("EventID", event.get("event_id", "")))
        if eid not in ("1", "ProcessCreate", "process_create"):
            continue
        image = basename(event.get("Image", event.get("image", "")))
        parent = basename(event.get("ParentImage", event.get("parent_image", "")))
        if any(x in parent for x in BROWSER_HINTS) and any(x in image for x in SHELL_HINTS):
            alerts.append({
                "severity": "medium",
                "rule": "Browser spawned command/script utility",
                "image": image,
                "parent_image": parent,
                "timestamp": event.get("UtcTime", event.get("timestamp", "unknown")),
                "note": "Heuristic only; validate user intent, signature, path and surrounding telemetry."
            })
    return alerts

def main():
    if len(sys.argv) != 2:
        print("Usage: python analyze_sysmon.py <events.jsonl>")
        return 2
    events = []
    with Path(sys.argv[1]).open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError as exc:
                print(f"Skipping invalid JSON on line {line_no}: {exc}", file=sys.stderr)
    alerts = analyze(events)
    print(json.dumps({"events_reviewed": len(events), "alerts": alerts}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
