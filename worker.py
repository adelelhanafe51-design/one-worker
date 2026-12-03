import os, subprocess, sys
QUAL = int(os.environ["QUAL"]); SEG = int(os.environ["SEG"]); SEGS = int(os.environ["SEGS"])
CRF = os.environ["CRF"]; URL = os.environ["URL"]

import time
if os.environ.get("DUR"):
    DUR = float(os.environ["DUR"])
else:
    for _t in range(4):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                            "default=nw=1:nk=1", URL], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            DUR = float(r.stdout.strip()); break
        time.sleep(3)
    else:
        raise SystemExit("cannot read source duration")
dur = DUR / SEGS
start = round(SEG * dur, 3)
length = round(min(dur, DUR - start), 3)
if length <= 0:
    print("nothing to do"); raise SystemExit(0)
# each worker encodes one slice of one quality; join.py stitches the slices back
cmd = ["ffmpeg", "-y", "-ss", str(start), "-t", str(length), "-i", URL,
       "-vf", "scale=-2:'min(%d,ih)'" % QUAL, "-c:v", "libx264", "-preset", "veryfast",
       "-crf", CRF, "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "seg.mp4"]
for _try, _wait in enumerate((4, 8, 15, 25, 40, 60)):
    if subprocess.run(cmd).returncode == 0:
        break
    time.sleep(_wait)
else:
    raise SystemExit("ffmpeg failed 6 times")
print("encoded", QUAL, SEG)
