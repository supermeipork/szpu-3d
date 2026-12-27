"""Compare a deployed release with dist/, including exact media byte ranges.

Default to the new independent project. No API token or user data required.
Run after the custom domain has finished DNS and TLS validation.
"""
from pathlib import Path
import sys, requests, concurrent.futures, time, re

root = Path("dist")
domain = sys.argv[1] if len(sys.argv) > 1 else "szpus.zhongmengdong.tech"
assert re.fullmatch(r"(?:[\w-]+\.)*[\w-]+\.[A-Za-z]{2,}", domain)
match = re.search(r'id="poster" src="/photos/east0\.webp(\?v=[\w-]+)"', (root / "index.html").read_text())
assert match
suffix = match.group(1)
base = "https://" + domain + "/"

def target(path):
    return base + ("" if path == "index.html" else path) + (
        "" if path.startswith("assets/") or path == "index.html" else suffix)

def check(p):
    path = str(p.relative_to(root))
    url = target(path)
    for i in range(4):
        try:
            with requests.get(url,timeout=(12,65),allow_redirects=False) as r:
                same = r.status_code == 200 and r.content == p.read_bytes()
                kind = r.headers.get("Content-Type","").partition(";")[0]
                types = {".mp4":"video/mp4",".pdf":"application/pdf",".webp":"image/webp",".html":"text/html"}
                if same and (p.suffix not in types or types[p.suffix] == kind):
                    if path == "index.html":
                        assert r.headers.get("X-Content-Type-Options") == "nosniff"
                        assert r.headers.get("X-Frame-Options","").upper() == "SAMEORIGIN"
                    return (path,len(r.content))
                error = (r.status_code, kind, len(r.content), p.stat().st_size)
        except Exception as e:
            error = (type(e).__name__,str(e)[:110])
        if i<3:
            time.sleep(1.5*(i+1))
    print("Mismatch", path, error, flush=True)
    return (path, 0)

def ranges(path):
    ref = root / path
    n = ref.stat().st_size
    for offset, size in ((0, 1024), (n // 2, 65536), (n - 2048, 2048)):
        end = offset+size-1
        with ref.open('rb') as part:
            part.seek(offset)
            expected=part.read(size)
        for attempt in range(3):
            try:
                headers={"Range":f"bytes={offset}-{end}", "Accept-Encoding":"identity"}
                with requests.get(target(path),headers=headers,timeout=(12,32),allow_redirects=False) as r:
                    assert r.status_code==206,(path,offset,r.status_code)
                    assert r.headers.get("Content-Range")==f"bytes {offset}-{end}/{n}",r.headers.get("Content-Range")
                    assert r.content==expected,(path,offset,len(r.content))
                break
            except (requests.RequestException,AssertionError):
                if attempt==2:raise
                time.sleep(2)
    print("STREAM PASS",path,"start, middle and end",flush=True)

files = [p for p in root.rglob("*") if p.is_file() and p.name != "_headers"]
if "fast" in sys.argv:
    files = [root / rel for rel in [
        "index.html","photos/east0.webp","models/east.glb","gallery/gate-preview.webp","survey/gate.glb",
        "paths/willow.mp4","paths/jun.mp4","guide.pdf","pairs/willow.webp","pairs/jun.webp",
        "around/jun2.webp","around/willow2.webp","data/sources.txt"]]
    files.extend(root.glob("assets/*.js"))
print(domain, len(files), "assets", flush=True)
with concurrent.futures.ThreadPoolExecutor(5) as pool:
    results = list(pool.map(check, files))
print(sum(bool(n) for _, n in results), "matching files", sum(n for _, n in results), "bytes",flush=True)
if any(not n for _, n in results):sys.exit(1)
for name in ("willow","jun"):
    ranges("paths/"+name+".mp4")

