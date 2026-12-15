"""Official player headshots from ESPN, matched to MLB IDs by name and confirmed by birth date.

MLB's image server now answers every headshot request with a generic "home plate" placeholder, so
the page uses ESPN's photo-day headshots (face, cap and jersey on white). Players without a confirmed
match keep their initials.

    python web/espn.py path/to/mlb_web_data.json   ->   web/espn.json (cache: MLB ID -> ESPN ID)

build.py calls load(); only players missing from the cache are looked up, and if ESPN cannot be
reached the cache is used as it is. Photos © ESPN; the page credits them.
"""
import json
import sys
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "espn.json"
UA = "MLB-Performance-Intelligence/1.0 (https://github.com/Stanly06/MLB-Daily-Games-ETL-Pipeline)"
SEARCH = "https://site.web.api.espn.com/apis/common/v3/search?type=player&limit=10&query="
ATHLETE = "https://site.web.api.espn.com/apis/common/v3/sports/baseball/mlb/athletes/"


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def _norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(s.replace(".", " ").replace("-", " ").replace("'", "").split())


def _dob(espn_id):
    """Possible birth dates (ISO) from ESPN's displayDOB, which may be day/month or month/day."""
    try:
        a = _get(ATHLETE + str(espn_id)).get("athlete", {})
    except Exception:
        return set()
    iso = str(a.get("dateOfBirth") or "")[:10]
    out = {iso} if iso else set()
    parts = str(a.get("displayDOB") or "").split("/")
    if len(parts) == 3 and all(x.isdigit() for x in parts):
        x, y, yr = (int(v) for v in parts)
        for m, d in ((x, y), (y, x)):
            if 1 <= m <= 12 and 1 <= d <= 31:
                out.add(f"{yr:04d}-{m:02d}-{d:02d}")
    return out


def _match(player):
    """Return the ESPN ID for one player, '' when there is no confident match, None on network error."""
    mlb_id, name, birth = player
    try:
        items = _get(SEARCH + urllib.parse.quote(name)).get("items", [])
    except Exception:
        return None
    cands = [i["id"] for i in items if i.get("league") == "mlb" and _norm(i.get("displayName")) == _norm(name)]
    if not cands:
        return ""
    if birth:
        for c in cands:
            if str(birth)[:10] in _dob(c):
                return c
        return ""  # same name but no birth-date match: better initials than the wrong face
    return cands[0] if len(cands) == 1 else ""


def load(players):
    """players: iterable of (mlb_id, name, birth_date). Returns {mlb_id: espn_id} for confirmed matches."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    todo = [p for p in players if str(p[0]) not in cache]
    if todo:
        with ThreadPoolExecutor(max_workers=8) as pool:
            for p, eid in zip(todo, pool.map(_match, todo)):
                if eid is not None:
                    cache[str(p[0])] = eid
        CACHE.write_text(json.dumps(dict(sorted(cache.items(), key=lambda kv: int(kv[0]))), indent=0), encoding="utf-8")
    return {int(k): v for k, v in cache.items() if v}


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    cols = data["players"]["cols"]
    ix = [cols.index(c) for c in ("player_id", "player_name", "birth_date")]
    found = load([tuple(r[i] for i in ix) for r in data["players"]["rows"]])
    print(f"{len(found)} of {len(data['players']['rows'])} players with an ESPN headshot")
