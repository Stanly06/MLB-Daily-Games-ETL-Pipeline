"""Free player photos from Wikimedia Commons, matched by MLB ID through Wikidata (property P3541).

MLB's image server now answers most headshot requests with a generic "home plate" placeholder.
The web page shows the official headshot when there is one, then the Commons photo, then initials.

    python web/photos.py path/to/mlb_web_data.json   ->   web/photos.json (cache)

build.py calls lookup(); if Wikidata cannot be reached, the cached web/photos.json is used instead.
Commons photos are freely licensed (mostly CC BY / CC BY-SA); the page links each one to its
Commons file page, where the author and license are shown.
"""
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "photos.json"
ENDPOINT = "https://query.wikidata.org/sparql"
UA = "MLB-Performance-Intelligence/1.0 (https://github.com/Stanly06/MLB-Daily-Games-ETL-Pipeline)"
PREFIX = "http://commons.wikimedia.org/wiki/Special:FilePath/"


def _query(ids):
    values = " ".join(f'"{i}"' for i in ids)
    q = ("SELECT ?mlb (SAMPLE(?img) AS ?image) WHERE { VALUES ?mlb { " + values + " } "
         "?p wdt:P3541 ?mlb ; wdt:P18 ?img . } GROUP BY ?mlb")
    req = urllib.request.Request(ENDPOINT, data=urllib.parse.urlencode({"query": q, "format": "json"}).encode(),
                                 headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = json.load(r)["results"]["bindings"]
    out = {}
    for row in rows:
        url = row["image"]["value"]
        if url.startswith(PREFIX):
            out[int(row["mlb"]["value"])] = urllib.parse.unquote(url[len(PREFIX):])
    return out


def lookup(player_ids, batch=300):
    """Return {player_id: commons_file_name}. Falls back to the cache on any network error."""
    ids = sorted({int(i) for i in player_ids if i})
    found = {}
    try:
        for k in range(0, len(ids), batch):
            found.update(_query(ids[k:k + batch]))
            time.sleep(1)
    except Exception as e:  # network or rate limit: keep the last good result
        print(f"Wikidata lookup failed ({e}); using cached {CACHE.name}")
        if CACHE.exists():
            return {int(k): v for k, v in json.loads(CACHE.read_text(encoding="utf-8")).items()}
        return {}
    CACHE.write_text(json.dumps({str(k): v for k, v in sorted(found.items())}, ensure_ascii=False, indent=0),
                     encoding="utf-8")
    return found


def thumb_path(file_name):
    """Wikimedia thumbnail path ("a/ab/File.jpg" and the thumbnail's file name), used with a standard width."""
    name = file_name.replace(" ", "_")
    h = hashlib.md5(name.encode("utf-8")).hexdigest()
    q = urllib.parse.quote(name)
    ext = name.rsplit(".", 1)[-1].lower()
    tname = q + (".jpg" if ext in ("tif", "tiff") else ".png" if ext == "svg" else "")
    return f"{h[0]}/{h[:2]}/{q}", tname


def as_table(photos):
    rows = []
    for k, v in sorted(photos.items()):
        path, tname = thumb_path(v)
        rows.append([k, v, path, tname])
    return {"cols": ["player_id", "file", "path", "thumb"], "rows": rows}


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    pid = data["players"]["cols"].index("player_id")
    photos = lookup(r[pid] for r in data["players"]["rows"])
    print(f"{len(photos)} of {len(data['players']['rows'])} players have a Commons photo")
