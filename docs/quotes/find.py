"""find.py 'phrase' 'creator1,creator2' [pages] -> hits in books by those creators, with snippets."""
import json, sys, time, urllib.parse, urllib.request
UA = "Mozilla/5.0 (X11; Linux x86_64) quotes-research/0.1"
ph, who = sys.argv[1], [w.lower() for w in sys.argv[2].split(",")]
pages = int(sys.argv[3]) if len(sys.argv) > 3 else 3
out = []
for p in range(1, pages + 1):
    url = "https://openlibrary.org/search/inside.json?" + urllib.parse.urlencode({"q": f'"{ph}"', "page": p})
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
                hs = json.load(r)["hits"]; break
        except Exception:
            time.sleep(3 * (a + 1)); hs = {"hits": []}
    for h in hs.get("hits", []):
        f = h["fields"]; c = " ".join(f.get("meta_creator", [])).lower()
        if any(w in c for w in who):
            sn = " … ".join(h.get("highlight", {}).get("text", [])).replace("\n", " ")
            out.append(f'  [{f["identifier"][0]} | {f.get("meta_title",[""])[0][:40]} | {f.get("meta_year")}] {sn[:500]}')
    if len(hs.get("hits", [])) < 20: break
print(f"== {ph!r} ({who}) total={hs.get('total')}")
print("\n".join(out[:4]) or "  (none by them)")
