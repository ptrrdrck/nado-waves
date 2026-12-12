"""Check each candidate quote against the full text of the work it is credited to.

Uses Open Library's search-inside (the Internet Archive's full-text index of
scanned books, in-copyright ones included: search only, no reading). The quote
is split into chunks of at most CHUNK words; it is VERIFIED when one scan whose
creator matches the author (and whose title matches the work, where given)
contains every chunk as an exact phrase. Punctuation and case are ignored by
the index, so wording is checked, punctuation is not.

Writes results.json: per candidate, the scan(s) that matched and the other
books the first chunk turned up in (anthologies, misattributions).
"""
import json, re, sys, time, urllib.parse, urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) quotes-research/0.1"
CHUNK, PAGES = 9, 6

def search(phrase, page):
    url = "https://openlibrary.org/search/inside.json?" + urllib.parse.urlencode(
        {"q": f'"{phrase}"', "page": page})
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)["hits"]
        except Exception as e:  # network or 5xx: back off and retry
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"search failed: {phrase!r}")

def words(text):
    text = text.replace("’", "'").replace("—", " ").replace("-", " ")
    return re.findall(r"[A-Za-z0-9']+", text)

def chunks(text):
    w = words(text)
    n = max(1, -(-len(w) // CHUNK))
    size = -(-len(w) // n)
    return [" ".join(w[i:i + size]) for i in range(0, len(w), size)]

def leaf(v):
    while isinstance(v, list):
        v = v[0] if v else None
    return v

def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower())

def matches(hit, c):
    f = hit["fields"]
    creator = norm(" ".join(f.get("meta_creator", [])))
    title = norm(" ".join(f.get("meta_title", [])))
    if not any(norm(a).strip() in creator for a in c["creator_match"]):
        return False
    tm = c.get("title_match")
    return not tm or any(norm(t).strip() in title for t in tm)

def scan(phrase, c):
    """All hits for the phrase (up to PAGES pages); split into own-work and other."""
    own, other, total = {}, [], None
    for p in range(1, c.get("pages", PAGES) + 1):
        hits = search(phrase, p)
        total = hits.get("total", total)
        hs = hits.get("hits", [])
        for h in hs:
            f = h["fields"]
            rec = {"id": f["identifier"][0], "title": (f.get("meta_title") or [""])[0],
                   "creator": (f.get("meta_creator") or [""])[0],
                   "year": (f.get("meta_year") or [None])[0],
                   "leaf": leaf(f.get("page_num")),
                   "snippet": re.sub(r"\s+", " ", " … ".join(h.get("highlight", {}).get("text", [])))[:400]}
            (own.__setitem__(rec["id"], rec) if matches(h, c) else other.append(rec))
        if own or len(hs) < 20:
            break
        time.sleep(0.5)
    return own, other, total

def main(path, out, k=0, n=1, only=None):
    cands = [c for i, c in enumerate(json.load(open(path))) if i % n == k]
    try:
        results = json.load(open(out))
    except FileNotFoundError:
        results = {}
    for c in cands:
        if only and c["id"] not in only:
            continue
        if not only and c["id"] in results:
            continue
        parts = chunks(c["text"])
        found, first_other, first_total = None, [], None
        for i, ph in enumerate(parts):
            own, other, total = scan(ph, c)
            if i == 0:
                first_other, first_total = other[:12], total
            ids = set(own)
            found = {k: v for k, v in own.items() if found is None or k in found}
            if not found:
                break
        ok = bool(found)
        best = min(found.values(), key=lambda r: int(str(r["year"])[:4]) if str(r["year"] or "")[:4].isdigit() else 9999) if ok else None
        results[c["id"]] = {"verified": ok, "chunks": parts, "scan": best,
                            "scans": sorted(found)[:6] if found else [],
                            "elsewhere_total": first_total, "elsewhere": first_other}
        print(("OK  " if ok else "--  ") + c["id"], (best or {}).get("id", ""), (best or {}).get("year", ""), flush=True)
        json.dump(results, open(out, "w"), indent=1)
        time.sleep(0.5)

if __name__ == "__main__":
    # verify.py candidates.json out.json [k n] [ids...]
    a = sys.argv[1:]
    k, n = (int(a[2]), int(a[3])) if len(a) >= 4 and a[2].isdigit() else (0, 1)
    rest = a[4:] if len(a) >= 4 and a[2].isdigit() else a[2:]
    main(a[0], a[1], k, n, set(rest) or None)
