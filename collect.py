import base64, glob, json, os, sys, time, urllib.request

JOB = os.environ["JOB"]; TITLE = os.environ["TITLE"]; KEY = os.environ["KEY"]
TOKEN = os.environ.get("GH_TOKEN", ""); ENC = os.environ.get("ENC", "ctr")
REPO = os.environ.get("GITHUB_REPOSITORY", "")

segs = []
for f in sorted(glob.glob("parts/*.json")):
    try:
        d = json.load(open(f))
        if not isinstance(d, dict) or "quality" not in d or "parts" not in d:
            print("skip", f, "not a segment file"); continue
        segs.append(d)
    except Exception as e: print("skip", f, e)
segs.sort(key=lambda s: (s["quality"], s["segment"]))
manifest = {"job": JOB, "title": TITLE, "enc": ENC, "key": KEY, "segments": segs, "created": int(time.time())}
print("segments:", len(segs))

path = "out/%s.json" % JOB
url = "https://api.github.com/repos/%s/contents/%s" % (REPO, path)
body = {"message": "result %s" % JOB, "branch": os.environ.get("GITHUB_REF_NAME") or "main",
        "content": base64.b64encode(json.dumps(manifest).encode()).decode()}
def call(u, data=None):
    req = urllib.request.Request(u, data=None if data is None else json.dumps(data).encode(),
                                 headers={"Authorization": "Bearer " + TOKEN,
                                          "Accept": "application/vnd.github+json",
                                          "Content-Type": "application/json",
                                          "User-Agent": "one-worker"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()

st, raw = call(url)
if st == 200:
    body["sha"] = json.loads(raw)["sha"]
st, raw = call(url, body)
print("commit:", st)
if st >= 300:
    print(raw[:500].decode("utf-8", "replace")); sys.exit(1)
