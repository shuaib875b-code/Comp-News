import urllib.request, re
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
js = urllib.request.urlopen(urllib.request.Request("https://dps.psx.com.pk/static/script.js?v=1.81", headers={"User-Agent": UA}), timeout=60).read().decode("utf-8", "replace")
i = js.find('url:"/announcements"')
print("IDX", i)
print("CODE", js[max(0, i - 2600): i + 900])
