"""Download freely licensed reference photos from Wikimedia Commons (drawing references only).
Writes refferences/<folder>/... and appends to refferences/sources_used.txt."""
import urllib.error, json, os, re, sys, time, urllib.parse, urllib.request
UA = {"User-Agent": "edu-animation-reference-fetch/1.0 (educational, non-commercial)"}
API = "https://commons.wikimedia.org/w/api.php"
OK = re.compile(r"^(CC0|CC BY(-SA)? [0-9.]+|Public domain|CC BY(-SA)?.*|PD.*)", re.I)

def get(url, tries=8):
    for i in range(tries):
        req = urllib.request.Request(url, headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            time.sleep(3)
            return data
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            wait = int(e.headers.get("retry-after", "30")) + 5
            print(f"  429, waiting {wait}s", flush=True); time.sleep(wait)
    raise RuntimeError("rate limited: " + url)

def search(q, n):
    p = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"filetype:bitmap {q}",
         "gsrnamespace": 6, "gsrlimit": n * 3, "prop": "imageinfo", "iiprop": "url|extmetadata|size",
         "iiurlwidth": 1000}
    d = json.loads(get(API + "?" + urllib.parse.urlencode(p)))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 0))
    return pages

def main(plan_file):
    plan = json.load(open(plan_file, encoding="utf-8"))
    log = open("refferences/sources_used.txt", "a", encoding="utf-8")
    for folder, queries in plan.items():
        os.makedirs(f"refferences/{folder}", exist_ok=True)
        for q, n in queries:
            got = 0
            for pg in search(q, n):
                if got >= n: break
                ii = pg["imageinfo"][0]; md = ii.get("extmetadata", {})
                lic = md.get("LicenseShortName", {}).get("value", "")
                if not OK.match(lic): continue
                artist = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "unknown")).strip()
                name = pg["title"].replace("File:", "")
                safe = re.sub(r"[^A-Za-z0-9._-]+", "_", name)[:80]
                base = os.path.splitext(safe)[0] + ".jpg"
                dest = f"refferences/{folder}/wm_{base}"
                if os.path.exists(dest): got += 1; continue
                try:
                    open(dest, "wb").write(get(ii["thumburl"]))
                except Exception as e:
                    print("fail", name, e); continue
                log.write(f"{dest}\t{ii['descriptionurl']}\t{artist}\t{lic}\t(query: {q})\n")
                print(folder, "|", name, "|", lic); got += 1
                time.sleep(0.5)
    log.close()

if __name__ == "__main__":
    main(sys.argv[1])
