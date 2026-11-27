import urllib.request, urllib.parse, re
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def go(name, url, data=None, extra=None):
    h = {"User-Agent": UA, "Accept": "text/html,*/*"}
    h.update(extra or {})
    try:
        req = urllib.request.Request(url, data=data, headers=h)
        r = urllib.request.urlopen(req, timeout=30)
        b = r.read().decode("utf-8", "replace")
        rows = len(re.findall(r"<tr", b))
        print(f"== {name}: HTTP {r.status}, {len(b)} bytes, {rows} <tr>")
        i = b.find("<tr")
        print(re.sub(r"\s+", " ", b[i:i + 700]) if i >= 0 else re.sub(r"\s+", " ", b[:300]))
    except Exception as e:
        print(f"== {name}: ERROR {e!r}")
f = lambda **k: urllib.parse.urlencode(k).encode()
go("GET /announcements/companies", "https://dps.psx.com.pk/announcements/companies")
go("POST /announcements A", "https://dps.psx.com.pk/announcements", f(type="C", symbol="", query="", count="50", offset="0", date_from="", date_to="", page="annc"), {"X-Requested-With": "XMLHttpRequest"})
go("POST /announcements B", "https://dps.psx.com.pk/announcements", f(type="C", symbol="", query=""))
go("POST /announcements C", "https://dps.psx.com.pk/announcements", f(type="C", symbol="", query="", count="50", offset="0", date_from="", date_to="", page="annc", month="", year=""))
go("GET /announcements?type=C", "https://dps.psx.com.pk/announcements?type=C")
go("GET company page", "https://dps.psx.com.pk/company/DCR")
go("margin.pk", "https://margin.pk/announcements")
go("margin.pk feed.xml", "https://margin.pk/feed.xml")
