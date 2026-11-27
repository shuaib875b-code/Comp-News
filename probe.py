import urllib.request, urllib.parse, re
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def post(name, data, extra):
    h = {"User-Agent": UA, "Accept": "text/html, */*; q=0.01", "X-Requested-With": "XMLHttpRequest",
         "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
         "Origin": "https://dps.psx.com.pk", "Referer": "https://dps.psx.com.pk/announcements/companies", "Accept-Language": "en-US,en;q=0.9"}
    h.update(extra)
    try:
        r = urllib.request.urlopen(urllib.request.Request("https://dps.psx.com.pk/announcements", data=urllib.parse.urlencode(data).encode(), headers=h), timeout=30)
        b = r.read().decode("utf-8", "replace")
        print(f"== {name}: HTTP {r.status}, {len(b)} bytes, {len(re.findall('<tr', b))} rows")
        print(re.sub(r"\s+", " ", b[:2500]))
    except Exception as e:
        body = ""
        try: body = e.read().decode("utf-8", "replace")[:300]
        except Exception: pass
        print(f"== {name}: ERROR {e!r} {body!r}")
base = dict(type="C", symbol="", query="", count=50, offset=0, date_from="", date_to="", page="annc")
post("full headers", base, {})
post("type=companies", dict(base, type="companies"), {})
post("symbol DCR", dict(base, symbol="DCR"), {})
