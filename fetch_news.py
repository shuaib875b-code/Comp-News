"""Collects the newest PSX company announcements (margin.pk list, with its AI headline) into feed/announcements.json.
Optional: GEMINI_API_KEY (repo secret) makes a short brief from the PDF of important announcements.
Only public announcement data goes into this repo."""
import io, json, os, re, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone

OUT = "feed/announcements.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
KEEP = 400
MAX_BRIEFS = 8


def get(url, headers=None, data=None, timeout=30):
    h = {"User-Agent": UA, "Accept": "text/html,application/json;q=0.9,*/*;q=0.8", "Accept-Language": "en-US,en;q=0.9"}
    h.update(headers or {})
    req = urllib.request.Request(url, headers=h, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def classify(cat, title):
    if cat == "financials": return "RESULTS"
    if cat == "corporate_actions": return "PAYOUT"
    t = title.lower()
    if re.search(r"dividend|bonus|right (shares?|issue)|book closure|credit of|entitlement", t): return "PAYOUT"
    if re.search(r"board meeting|meeting of (the )?board", t): return "BOARD"
    if re.search(r"financial results?|half yearly|quarterly report|annual report", t): return "RESULTS"
    return "OTHER"


def parse_margin(html):
    parts = []
    for m in re.finditer(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', html):
        parts.append(json.loads('"' + m.group(1) + '"'))
    allt = "".join(parts)
    key = '"announcements":['
    at = allt.find(key)
    if at < 0: return [], 1
    arr, end = json.JSONDecoder().raw_decode(allt[at + len(key) - 1:])
    tp = re.search(r'"totalPages":(\d+)', allt[at:])
    return arr, int(tp.group(1)) if tp else 1


def fetch_margin():
    rows, total, page = [], 1, 1
    while page <= min(total, 5):
        html = get(f"https://margin.pk/announcements?page={page}").decode("utf-8", "replace")
        arr, total = parse_margin(html)
        if not arr: break
        rows += arr
        page += 1
        time.sleep(1)
    return rows


def to_item(o):
    sym = (o.get("ticker") or "").upper()
    title = (o.get("title") or "").strip()
    if not sym or not title: return None
    pdf, img = o.get("pdf_url") or "", o.get("image_url") or ""
    m = re.search(r"/download/(?:document|image)/(\d+)", pdf) or re.search(r"/download/(?:document|image)/(\d+)", img)
    iid = f"{sym}:{m.group(1)}" if m else f"{sym}:m{o.get('id')}"
    head = (o.get("headline") or "").strip()
    if head == "$undefined": head = ""
    when = o.get("announced_at") or ""
    return {
        "id": iid, "symbol": sym, "company": o.get("company_name") or "", "at": when, "title": title,
        "category": o.get("category") or "", "type": classify(o.get("category") or "", title),
        "headline": head, "brief": head, "url": pdf or img,
        "detail": f"https://margin.pk/announcements/{sym.lower()}/{o.get('id')}-{o.get('slug')}",
    }


def pdf_text(url):
    from pypdf import PdfReader
    data = get(url, timeout=40)
    rd = PdfReader(io.BytesIO(data))
    txt = " ".join((p.extract_text() or "") for p in rd.pages[:4])
    return re.sub(r"\s+", " ", txt)[:12000]


def gemini(key, it, text):
    prompt = ("Summarise this Pakistan Stock Exchange company announcement for an investor in at most 3 short lines. "
              "Include key numbers (dividend per share, bonus/right %, book closure dates, profit/EPS, meeting date). "
              f"Plain text, no markdown.\nCompany: {it['symbol']}\nTitle: {it['title']}\nText:\n{text}")
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    for model in ("gemini-flash-latest", "gemini-2.0-flash"):
        try:
            r = get(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    {"x-goog-api-key": key, "Content-Type": "application/json"}, body, 60)
            return json.loads(r)["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e:
            print("gemini", model, e, file=sys.stderr)
    return ""


def main():
    old = {}
    prev = {"items": []}
    if os.path.exists(OUT):
        prev = json.load(open(OUT))
        old = {i["id"]: i for i in prev.get("items", [])}
    try:
        rows = fetch_margin()
    except Exception as e:
        print("margin.pk not readable:", repr(e), file=sys.stderr)
        sys.exit(1)
    items = [x for x in (to_item(o) for o in rows) if x]
    print(f"margin.pk gave {len(items)} items")
    if not items: sys.exit(1)
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    briefed = 0
    for it in items:
        o = old.get(it["id"])
        if o:
            it["brief"] = o.get("brief") or it["brief"]
            it["gemini"] = o.get("gemini", False)
            continue
        if key and it["type"] != "OTHER" and it["url"].endswith(".pdf") and briefed < MAX_BRIEFS:
            briefed += 1
            try:
                b = gemini(key, it, pdf_text(it["url"]))
                if b:
                    it["brief"] = b; it["gemini"] = True
            except Exception as e:
                print("pdf", it["id"], repr(e), file=sys.stderr)
            time.sleep(4)
    merged = {i["id"]: i for i in items}
    for i, o in old.items(): merged.setdefault(i, o)
    out = sorted(merged.values(), key=lambda x: x["at"], reverse=True)[:KEEP]
    changed = [i["id"] for i in out] != [i["id"] for i in prev.get("items", [])] or any(
        a.get("brief") != old.get(a["id"], {}).get("brief") for a in out)
    now = datetime.now(timezone.utc)
    last = prev.get("generated", "")
    stale = True
    if last:
        stale = (now - datetime.fromisoformat(last.replace("Z", "+00:00"))).total_seconds() > 50 * 60
    if not changed and not stale:
        print("nothing new")
        return
    json.dump({"v": 1, "generated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "source": "margin.pk", "items": out},
              open(OUT, "w"), ensure_ascii=False, indent=0)
    print("written", len(out), "items;", "changed" if changed else "heartbeat")


if __name__ == "__main__":
    main()
