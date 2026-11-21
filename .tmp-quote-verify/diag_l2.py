"""Diagnose the two L2 matches: find exact glyph differences."""
import re, html as H, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

def fetch(url):
    p = subprocess.run(["curl", "-sS", "-L", "--compressed", "--max-time", "45", "-A", UA, "--", url],
                       capture_output=True)
    return p.stdout.decode("utf-8", errors="replace")

def soupify(t):
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = H.unescape(H.unescape(t))
    t = re.sub(r"\\u\{?([0-9a-fA-F]{4,6})\}?", lambda m: chr(int(m.group(1), 16)), t)
    return t

raw = fetch("https://forum.manager.io/t/how-would-you-compare-manager-to-other-paid-accounting-software/3626/5")
s = soupify(raw)
i = s.find("complain at the monthly")
print("MANAGER FORUM fragment:")
print(repr(s[max(0, i - 40):i + 230]))
print()

raw2 = fetch("https://apps.apple.com/us/app/monarch-budget-track-money/id1459319842")
s2 = soupify(raw2)
i2 = s2.find("unacceptable is that every morning")
print("APPLE PAGE fragment:")
print(repr(s2[max(0, i2 - 80):i2 + 280]))
