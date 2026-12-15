"""Wikimedia Commons helper: search free-licensed photos, keep author/license/link, download thumbnails.

usage:
  python tools/commons.py search          -> output/photos/candidates.json + thumbs + contact sheet
  python tools/commons.py fetch FILE...   -> refferences/photos/<slug>.jpg (1600 px) + credits
Only licenses that allow reuse with attribution are accepted (public domain, CC0, CC BY, CC BY-SA).
"""
import json, os, re, sys, time, html, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://commons.wikimedia.org/w/api.php"
UA = "ciocolata-edu-film/1.0 (educational animation; python urllib)"
OUT = os.path.join(ROOT, "output", "photos")
FREE = re.compile(r"^(public domain|pd|cc0|cc[- ]by([- ]sa)?[- ]?\d(\.\d)?|cc[- ]by([- ]sa)?)", re.I)

QUERIES = {
    "tree_trunk": ["Category:Theobroma cacao (fruits)", "Theobroma cacao cauliflory pods trunk"],
    "flowers": ["Category:Theobroma cacao (flowers)", "Theobroma cacao flowers trunk"],
    "pod_open": ["Category:Cocoa pods", "cacao pod opened beans pulp"],
    "ferment": ["Category:Cocoa bean fermentation", "cocoa beans fermentation banana leaves"],
    "drying": ["Category:Drying of cocoa beans", "cocoa beans drying sun"],
    "chimborazo": ["Category:Chimborazo", "Chimborazo volcano"],
    "quito": ["Category:Panoramics of Quito", "Quito panorama city"],
    "accra": ["Category:Skylines of Accra", "Accra skyline city"],
    "port": ["Category:Container terminals", "container port cranes ship"],
}


def get(params):
    params = dict(params, format="json", formatversion=2)
    url = API + "?" + urllib.parse.urlencode(params)
    err = None
    for k in range(7):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            r = json.load(urllib.request.urlopen(req, timeout=30))
            if "error" not in r:
                return r
            err = RuntimeError(r["error"].get("info"))
        except Exception as e:      # rate limit / network: back off
            err = e
        time.sleep(3 + 4 * k)
    raise err


def category(cat, n=40):
    r = get(dict(action="query", list="categorymembers", cmtitle="Category:" + cat, cmtype="file", cmlimit=n))
    return [m["title"] for m in r["query"]["categorymembers"]]


def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    data = urllib.request.urlopen(req, timeout=60).read()
    open(path, "wb").write(data)
    return len(data)


def clean(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return html.unescape(s).strip()


def info(titles, width=640):
    r = get(dict(action="query", titles="|".join(titles), prop="imageinfo",
                 iiprop="url|extmetadata|size|mime", iiurlwidth=width))
    out = []
    for p in r["query"]["pages"]:
        if "imageinfo" not in p:
            continue
        ii = p["imageinfo"][0]
        md = ii.get("extmetadata", {})
        lic = clean(md.get("LicenseShortName", {}).get("value"))
        out.append(dict(title=p["title"], page=ii["descriptionurl"], thumb=ii.get("thumburl"), url=ii["url"],
                        w=ii["width"], h=ii["height"], mime=ii["mime"], license=lic,
                        license_url=clean(md.get("LicenseUrl", {}).get("value")),
                        author=clean(md.get("Artist", {}).get("value")),
                        desc=clean(md.get("ImageDescription", {}).get("value"))[:200],
                        free=bool(FREE.match(lic))))
    return out


MORE = {
    "pod_open": ["Theobroma cacao open fruit seeds pulp", "cacao pod split open", "cabosse cacao ouverte",
                 "cocoa pod beans white pulp"],
    "tree_trunk": ["cacao tree with pods", "cocoa tree fruits trunk", "Theobroma cacao tree fruits"],
    "quito": ["Quito city view El Panecillo", "Quito historic center panorama", "Quito Pichincha city"],
}


def search(only=None):
    os.makedirs(os.path.join(OUT, "thumbs"), exist_ok=True)
    cpath = os.path.join(OUT, "candidates.json")
    allc = json.load(open(cpath, encoding="utf-8")) if (only and os.path.exists(cpath)) else {}
    for key, qs in (MORE if only else QUERIES).items():
        titles = []
        for q in qs:
            if q.startswith("Category:"):
                found = category(q[9:])
            else:
                try:
                    r = get(dict(action="query", list="search", srsearch=q + " filetype:bitmap", srnamespace=6,
                                 srlimit=12))
                    found = [s["title"] for s in r["query"]["search"]]
                except Exception as e:
                    print("  search failed:", q, e)
                    found = []
            titles += [t for t in found if t not in titles and t.lower().endswith((".jpg", ".jpeg"))]
        cands = [c for c in info(titles[:40]) if c["free"] and c["mime"] == "image/jpeg" and c["w"] >= 1000]
        allc[key] = cands[:8]
        for i, c in enumerate(allc[key]):
            c["thumb_file"] = os.path.join(OUT, "thumbs", f"{key}_{i}.jpg")
            download(c["thumb"], c["thumb_file"])
        print(key, len(allc[key]))
    json.dump(allc, open(os.path.join(OUT, "candidates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def fetch(pairs):
    """pairs: slug=File:Title.jpg ; downloads a 1600 px version into refferences/photos and records credits."""
    dest = os.path.join(ROOT, "refferences", "photos")
    os.makedirs(dest, exist_ok=True)
    rows = []
    for pr in pairs:
        slug, title = pr.split("=", 1)
        c = info([title], width=1280)[0]
        assert c["free"], (title, c["license"])
        path = os.path.join(dest, slug + ".jpg")
        n = download(c["thumb"], path)
        c.update(slug=slug, file=os.path.relpath(path, ROOT).replace("\\", "/"), bytes=n)
        rows.append(c)
        print(slug, c["license"], n)
    json.dump(rows, open(os.path.join(dest, "photos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


ON_SCREEN = {"tree": "sc. 5, arborele de cacao", "flowers": "sc. 5, florile pe trunchi",
             "trunk_pods": "sc. 5, fructe pe trunchi", "pod_colors": "sc. 6, culorile fructelor",
             "pod_open": "sc. 6, fructul deschis (boabe în pulpă albă)", "ferment": "sc. 8, fermentarea",
             "drying": "sc. 9, uscarea la soare", "quito": "sc. 4, Quito", "chimborazo": "sc. 4, Chimborazo",
             "accra": "sc. 3, Accra", "port": "sc. 10, portul"}
AUTHOR_LATIN = {"കാക്കര": "Kakkara"}


def credits_text():
    rows = json.load(open(os.path.join(ROOT, "refferences", "photos", "photos.json"), encoding="utf-8"))
    out = []
    for i, c in enumerate(rows, 1):
        a = c["author"].replace("\n", " ")
        a = AUTHOR_LATIN.get(a, a) + (f" ({a})" if a in AUTHOR_LATIN else "")
        out.append(f"   {i:2d}. {ON_SCREEN.get(c['slug'], c['slug'])}\n"
                   f"       {c['title']}\n       Autor: {a}\n"
                   f"       Licență: {c['license']}" + (f" — {c['license_url']}" if c['license_url'] else "") +
                   f"\n       Sursa: {c['page']}\n       Fișier: {c['file']}")
    return "\n".join(out)


if __name__ == "__main__":
    if sys.argv[1] == "credits":
        sys.stdout.reconfigure(encoding="utf-8")
        print(credits_text())
        sys.exit()
    if sys.argv[1] == "search":
        search()
    elif sys.argv[1] == "more":
        search(only=True)
    else:
        fetch(sys.argv[2:])
