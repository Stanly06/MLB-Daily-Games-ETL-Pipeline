# Evaluación de la Fuente de Datos: MLB Stats API

| Atributo | Detalle |
|---|---|
| **Proveedor** | MLB Advanced Media, `https://statsapi.mlb.com/api/v1` |
| **Acceso** | HTTPS público, JSON, sin clave de API y sin límite de solicitudes publicado |
| **Licencia** | Datos © MLB Advanced Media; uso en un proyecto de portafolio no comercial |
| **Fecha del perfilado** | Octubre de 2026, con respuestas de la temporada 2025 y la postemporada 2026 |

## 1. Endpoints utilizados

| Endpoint | Solicitud | Granularidad de la respuesta | Volumen por temporada | Uso |
|---|---|---|---|---|
| `/schedule` | `sportId=1&startDate&endDate&gameType=R,F,D,L,W&hydrate=linescore,decisions` | Una entrada por juego y fecha programada | unas 2,500 entradas, unos 11 MB | `fact_game`, `fact_team_game` |
| `/game/{gamePk}/boxscore` | sin parámetros | Un juego: ambas plantillas con líneas de bateo, pitcheo y defensa, bloque `info` y árbitros | unas 2,480 llamadas de unos 170 KB cada una, unos 420 MB | `fact_batting_game`, `fact_pitching_game`, `game_details` |
| `/people` | `personIds=…&hydrate=currentTeam`, hasta 100 ids por llamada | Un perfil por jugador | unos 1,500 jugadores en unas 16 llamadas | `dim_player` |
| `/teams` | `sportId=1&season=AAAA` | 30 equipos | 1 llamada | `dim_team` |
| `/venues` | `venueIds=…&hydrate=location` | Un estadio | 1 llamada | `dim_venue` |
| `/standings` | `leagueId=103,104&season=AAAA&standingsTypes=regularSeason` | 6 divisiones × 5 equipos | 1 llamada | `official_standings`, para la conciliación |

## 2. Hallazgos del perfilado y decisiones

| # | Hallazgo | Evidencia | Decisión |
|---|---|---|---|
| 1 | **Los juegos pospuestos aparecen dos veces** con el mismo `gamePk`: una en la fecha original (`codedGameState = D`, "Postponed") y otra en la fecha de reposición. | Calendario 2025: 2,511 entradas para 2,477 juegos distintos; 34 `gamePk` duplicados. | Se deduplica por `gamePk` y gana la entrada completada. El `MERGE` de Silver no permite sobrescribir un juego completado con una entrada no completada. |
| 2 | `abstractGameState = 'Final'` también se usa en juegos pospuestos. | 30 entradas `Final / D / Postponed` en 2025. | Un juego está completado solo cuando `codedGameState = 'F'`, que cubre "Final" y "Completed Early". |
| 3 | Hay juegos que terminan antes de tiempo por lluvia. | 5 juegos "Completed Early" en 2025. | Cuentan como completados; se guarda `innings_played < scheduled_innings` para el análisis. |
| 4 | Los jugadores del boxscore vienen en un **mapa con llave `"ID<playerId>"`**, no en un arreglo. | `teams.home.players.ID694819`. | Se leen con `map<string, struct>` en `from_json` y `explode(map_values())`, sin UDFs de Python. |
| 5 | El boxscore no trae su propio `gamePk`. | Llaves de primer nivel: `teams, officials, info, pitchingNotes, topPerformers`. | El `gamePk` viaja en el sobre de aterrizaje, en `request_key`. |
| 6 | Los que no lanzan traen un objeto `pitching: {}` vacío y los lanzadores que no batean traen `batting: {}`. | Muestras de boxscores. | Las filas de bateo exigen `battingOrder`; las de pitcheo exigen `battersFaced` u `outs`. |
| 7 | Las entradas lanzadas son texto en notación de béisbol: `"6.1"` = 6⅓. | `inningsPitched: "1.1"`, `outs: 4`. | Se guarda el entero exacto `outs`; IP = outs / 3. |
| 8 | Asistencia, duración y clima son etiquetas de texto libre en `info`. | `{"label": "Att", "value": "43,250."}`, `{"label": "T", "value": "3:09."}`. | Se extraen con expresiones regulares a `attendance` y `duration_minutes`. |
| 9 | La estatura viene como texto, `6' 1"`. | `/people`. | Se convierte a pulgadas en `height_in`. |
| 10 | Los totales del marcador por equipo, R/H/E/LOB, están en `linescore.teams` cuando se usa `hydrate=linescore`. | Muestras del calendario. | Los hechos por equipo salen del calendario y los de jugador del boxscore; ambos se concilian con DQ-009 y DQ-010. |
| 11 | Las posiciones oficiales incluyen `runsScored` y `runsAllowed`. | `/standings` 2025. | Conciliación externa de las victorias, derrotas y carreras calculadas (DQ-013). |
| 12 | Los boxscores se pueden corregir después del juego por cambios de anotación. | Práctica conocida de la MLB. | El modo diario vuelve a pedir los boxscores de los últimos `lookback_days` días; las respuestas sin cambios se descartan por SHA-256. |
| 13 | Un jugador puede aparecer con **los dos equipos** en un mismo juego. | Juego 746942, Blue Jays en Red Sox, suspendido el 26 de junio de 2024 y reanudado el 26 de agosto de 2024: Danny Jansen tiene una línea con TOR y otra con BOS. Lo detectó DQ-005. | La llave de jugador por juego es `(game_pk, player_id, team_id)`. |
| 14 | Los juegos cancelados por lluvia nunca se juegan y conservan `codedGameState = C`. | 2 juegos cancelados: 2024-09-29 y 2026-09-27. | Se mantienen en `fact_game` con `is_completed = false` y quedan fuera de todos los KPIs. |
| 15 | Un juego suspendido conserva su `officialDate` original al reanudarse. | El juego 746942 tiene fecha 2024-06-26. | Documentado; los KPIs por fecha usan la fecha oficial, igual que la MLB. |
| 16 | A veces el país de nacimiento viene como código y no como nombre. | Un jugador con `birthCountry = 'VEN'`. | Se normaliza en Silver con `config.COUNTRY_ALIASES` (`VEN` → `Venezuela`). |
| 17 | Los juegos "si es necesario" de una serie de postemporada que terminó antes siguen apareciendo como programados. | Juegos 6 y 7 de la Serie Mundial 2026, del 30 y 31 de octubre, después de que la serie terminó 4-1 el 28 de octubre. | Los juegos no completados con fecha pasada se excluyen del calendario y de los pronósticos. |

## 3. Perfil de calidad de los datos: temporadas 2024–2026, regular y postemporada

Valores de la ejecución en producción del 28 de diciembre de 2026, con la temporada 2026 completa hasta el último juego de la Serie Mundial, el 28 de octubre. Los valores vigentes están en `quality.dq_results`.

| Control | Resultado |
|---|---|
| Juegos completados con boxscore | 7,418 / 7,418 |
| Filas duplicadas de `game_pk` o de jugador por juego | 0 |
| Carreras de los jugadores = carreras del equipo por juego | 14,836 / 14,836 juegos de equipo |
| Carreras permitidas por los lanzadores = carreras del rival | 14,836 / 14,836 |
| V, D, CA y CP contra las posiciones oficiales | 90 / 90 temporadas de equipo, coincidencia exacta |
