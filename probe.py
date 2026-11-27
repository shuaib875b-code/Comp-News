import urllib.request, urllib.parse, re
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def fetch(url, data=None, extra=None):
    h = {"User-Agent": UA, "Accept": "*/*"}; h.update(extra or {})
    r = urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=30)
    return r.read().decode("utf-8", "replace")
html = fetch("https://dps.psx.com.pk/announcements/companies")
for m in re.finditer(r"<form[^>]*>", html): print("FORM", m.group(0)[:300])
for m in re.finditer(r'<(?:input|select)[^>]*>', html): print("FIELD", m.group(0)[:200])
srcs = re.findall(r'<script[^>]+src="([^"]+)"', html)
print("SCRIPTS", srcs)
for s in srcs:
    if s.startswith("//"): s = "https:" + s
    elif s.startswith("/"): s = "https://dps.psx.com.pk" + s
    elif not s.startswith("http"): continue
    if "psx.com.pk" not in s: continue
    try: js = fetch(s)
    except Exception as e: print("JS ERR", s, e); continue
    print("JS", s, len(js))
    for m in re.finditer(r"announc|annc", js, re.I):
        a = max(0, m.start() - 160); print("  >>", re.sub(r"\s+", " ", js[a:m.start() + 260]))
        break
    for m in list(re.finditer(r"\.(?:post|ajax|getJSON|load)\(", js))[:12]:
        print("  CALL", re.sub(r"\s+", " ", js[m.start()-60:m.start()+220]))
# inline scripts
for m in re.finditer(r"<script(?![^>]*src)[^>]*>(.*?)</script>", html, re.S):
    t = m.group(1)
    if re.search(r"announc|annc|ajax|post", t, re.I): print("INLINE", re.sub(r"\s+", " ", t)[:1500])
