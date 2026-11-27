UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
D='type=C&symbol=&query=&count=50&offset=0&date_from=&date_to=&page=annc'
t() { echo "== $1"; shift; curl -s -o /tmp/o.html -w "HTTP %{http_code} %{size_download}B\n" "$@"; head -c 1500 /tmp/o.html | tr '\n' ' '; echo; }
t "curl POST ann full" -X POST https://dps.psx.com.pk/announcements -A "$UA" -H 'X-Requested-With: XMLHttpRequest' -H 'Origin: https://dps.psx.com.pk' -H 'Referer: https://dps.psx.com.pk/announcements/companies' -H 'Accept: text/html, */*; q=0.01' --data "$D"
t "curl POST ann no XHR" -X POST https://dps.psx.com.pk/announcements -A "$UA" -H 'Referer: https://dps.psx.com.pk/announcements/companies' --data "$D"
t "curl POST payouts (other POST)" -X POST https://dps.psx.com.pk/company/payouts -A "$UA" -H 'X-Requested-With: XMLHttpRequest' -H 'Referer: https://dps.psx.com.pk/company/DCR' --data 'symbol=DCR'
t "curl POST ann http2" --http2 -X POST https://dps.psx.com.pk/announcements -A "$UA" -H 'X-Requested-With: XMLHttpRequest' -H 'Referer: https://dps.psx.com.pk/announcements/companies' --data "$D"
t "curl GET ann type C (xhr)" "https://dps.psx.com.pk/announcements?type=C&count=50&offset=0&page=annc" -A "$UA" -H 'X-Requested-With: XMLHttpRequest'
