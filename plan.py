import json, subprocess, sys
url, ladder = sys.argv[1], [int(x) for x in sys.argv[2].split(",") if x]
out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height",
                      "-of", "default=nw=1:nk=1", url], capture_output=True, text=True, check=True).stdout.strip()
h = int(out.split()[0]) if out else 0
dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                      "default=nw=1:nk=1", url], capture_output=True, text=True, check=True).stdout.strip()
# every step of the ladder the source really has, plus the source's own height; nothing is upscaled
qs = sorted({q for q in ladder if q < h}, reverse=True)
if h and (not ladder or h <= max(ladder)):
    qs = sorted(set(qs) | {h}, reverse=True)
if not qs:
    qs = sorted(ladder, reverse=True)[:1]
tot = sum(qs)
inc = []
for q in qs:
    n = max(2, min(8, round(20 * q / tot)))
    inc += [{"q": str(q), "s": i, "n": n} for i in range(n)]
print("dur=" + dur)
print("quals=" + ",".join(map(str, qs)))
print("matrix=" + json.dumps({"include": inc}))
