# Web platform

*English · [Español](README.es.md)*

Single-page explorer built from the Gold layer export (`src/exports/01_Web_Platform_Export`). Live: https://stanly06.github.io/mlb-intelligence/

```bash
python web/build.py /path/to/mlb_web_data.json   # -> web/dist/index.html (self-contained, ~12 MB)
```

| View | Content |
|---|---|
| League | KPIs vs previous season, monthly trends, team offense and pitching rankings, standings by division, run differential vs wins, Pythagorean luck |
| Team | Logo, record and splits, season trajectory, top hitters and pitchers, last 10 games |
| Player | Search, headshot, current team, profile, season cards with MLB ranks, full batting/pitching line, form chart, game log, all seasons |
| Head-to-head | Two teams: season and all-time record, every meeting |
| Leaders | Qualified rate leaders and counting leaders |
| Countries | Any birth country (Dominican Republic by default): share of league, top players, latest game day, all-countries table |
| Predictions | Win probability of every upcoming game with its main factors, model accuracy and calibration, optional comparison with odds typed by the user |
| Calendar | Games by season, month, league and team, with results, probable starters and the model's pick |
| Quality | Latest data-quality results |

Filters: season, season type (regular season / postseason) and language (ES/EN).
Team logos load from `mlbstatic.com` (© MLB); player headshots come from MLB or, when MLB returns its placeholder,
from ESPN. If a host blocks external images, the page falls back to the team abbreviation or the player's initials.
