import urllib.request, urllib.parse, http.cookiejar, re
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"}
r = op.open(urllib.request.Request("https://dps.psx.com.pk/announcements/companies", headers=H), timeout=30)
html = r.read().decode("utf-8", "replace")
print("GET", r.status, [ (k, v[:80]) for k, v in r.getheaders() if k.lower() in ("set-cookie", "server", "cf-ray", "x-powered-by")])
print("COOKIES", [(c.name, c.value[:20]) for c in cj])
for m in re.finditer(r'<meta[^>]+(csrf|token)[^>]*>', html, re.I): print("META", m.group(0)[:200])
print("HAS csrf", bool(re.search("csrf|_token|xsrf", html, re.I)))
def post(name, data, extra):
    h = dict(H); h.update({"Accept": "text/html, */*; q=0.01", "X-Requested-With": "XMLHttpRequest",
         "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
         "Origin": "https://dps.psx.com.pk", "Referer": "https://dps.psx.com.pk/announcements/companies"}); h.update(extra)
    try:
        r = op.open(urllib.request.Request("https://dps.psx.com.pk/announcements", data=urllib.parse.urlencode(data).encode(), headers=h), timeout=30)
        b = r.read().decode("utf-8", "replace")
        print(f"== {name}: HTTP {r.status}, {len(b)} bytes, {len(re.findall('<tr', b))} rows")
        print(re.sub(r"\s+", " ", b[:3000]))
    except Exception as e:
        body = ""
        try: body = e.read().decode("utf-8", "replace")[:300]
        except Exception: pass
        print(f"== {name}: ERROR {e!r} {body!r} {dict(getattr(e,'headers',{}))}")
base = dict(type="C", symbol="", query="", count=50, offset=0, date_from="", date_to="", page="annc")
post("with cookies", base, {})
# options of the type select
m = re.search(r'<select[^>]*name="type"[^>]*>(.*?)</select>', html, re.S)
print("TYPE OPTIONS", re.sub(r"\s+", " ", m.group(1))[:600] if m else None)
