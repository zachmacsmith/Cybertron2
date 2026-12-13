"""Print the subscription's 5-hour and weekly use (0-1) and the 5-hour reset (epoch), from one tiny Haiku call's rate-limit event
(Zach, 13 Dec: the 90% stops must hold across restarts: a fresh engine has no reading until its first call). Prints 'unknown' if
none came back."""
import json
import subprocess

out = subprocess.run(["claude", "-p", "Reply with the word ok.", "--model", "claude-haiku-5-5", "--output-format", "stream-json",
                      "--verbose"], capture_output=True, text=True, timeout=120, cwd="/tmp").stdout
for line in out.splitlines():
    try:
        e = json.loads(line)
    except ValueError:
        continue
    w = ((e.get("rate_limit_info") or {}).get("unifiedWindows")) if e.get("type") == "rate_limit_event" else None
    if w:
        print(w["five_hour"]["utilization"], w["seven_day"]["utilization"], w["five_hour"].get("resetsAt", 0))
        break
else:
    print("unknown")
