# Modelo de Datos y Arquitectura

## 1. Capas Medallion

```mermaid
flowchart LR
    API[MLB Stats API<br/>schedule · boxscore · people<br/>teams · venues · standings]
    API -->|01_MLB_API_Extract<br/>reintentos · dedup SHA-256| RAW[/Volume bronze.mlb_api_raw<br/>sobres JSON de solo inserción/]
    RAW -->|02_MLB_API_Bronze<br/>Auto Loader availableNow| B[(bronze.mlb_api_responses)]
    B --> D[Dimensiones Silver<br/>dim_team · dim_venue<br/>dim_player · official_standings]
    B --> G[Juegos Silver<br/>fact_game · fact_team_game]
    B --> X[Boxscores Silver<br/>fact_batting_game · fact_pitching_game<br/>game_details]
    G --> X
    D & G & X --> GT[Gold de equipos<br/>team_game_log · team_season_summary<br/>head_to_head]
    D & X --> GP[Gold de jugadores<br/>player_season_batting · player_season_pitching<br/>bitácoras de bateo y pitcheo]
    GP --> GD[Gold por país<br/>country_season_summary · vistas dominican_*]
    GT & GD --> SL[Capa de servicio Gold<br/>dim_date · vistas del esquema estrella<br/>league_daily_summary]
    SL --> QA{{Calidad de datos<br/>14 controles con conciliación de posiciones}}
    SL --> PBI[Power BI]
```

| Capa | Objetos | Forma de escritura |
|---|---|---|
| Aterrizaje | `/Volumes/mlb_intelligence/bronze/mlb_api_raw/<endpoint>/<aaaa>/<mm>/<llave>__<marca_de_tiempo>.json` | Archivos de solo inserción; las respuestas sin cambios no se guardan |
| Bronze | `bronze.mlb_api_responses` | Inserción con Auto Loader, una fila por archivo y el JSON crudo |
| Silver | dimensiones y hechos | Upserts con `MERGE`; los hechos se procesan de forma incremental desde un watermark sobre `_ingested_at` |
| Gold | tablas y vistas de KPIs | Recálculo completo desde Silver en cada ejecución: son pequeñas y siempre quedan consistentes |
| Metadatos | `pipeline_runs`, `extract_register`, `watermarks` | Inserción o MERGE |
| Calidad | `dq_results` | Inserción por ejecución |

## 2. Esquema estrella (capa de servicio Gold)

```mermaid
erDiagram
    dim_date ||--o{ fact_game : official_date
    dim_team ||--o{ fact_team_game : team_id
    dim_team ||--o{ fact_batting_game : team_id
    dim_team ||--o{ fact_pitching_game : team_id
    dim_player ||--o{ fact_batting_game : player_id
    dim_player ||--o{ fact_pitching_game : player_id
    dim_venue ||--o{ fact_game : venue_id
    fact_game ||--|{ fact_team_game : game_pk
    fact_game ||--o{ fact_batting_game : game_pk
    fact_game ||--o{ fact_pitching_game : game_pk
    dim_player ||--o{ player_season_batting : player_id
    dim_player ||--o{ player_season_pitching : player_id
    dim_team ||--o{ team_season_summary : team_id
    dim_team ||--o{ head_to_head : team_id
```

## 3. Catálogo de tablas

### Silver

| Tabla | Llave | Columnas principales |
|---|---|---|
| `dim_team` | `team_id` | nombre, abreviatura, liga AL o NL, división, estadio de casa |
| `dim_venue` | `venue_id` | nombre, ciudad, estado, país, latitud, longitud, altitud |
| `dim_player` | `player_id` | nombre, fecha, ciudad y país de nacimiento, `is_dominican`, estatura, peso, posición, lado de bateo y de lanzar, debut, equipo actual |
| `official_standings` | `season, team_id` | V, D, CA y CP oficiales, puestos, juegos detrás, clasificación; solo para la conciliación |
| `fact_game` | `game_pk` | temporada, tipo de juego, fecha, estado, `is_completed`, `was_rescheduled`, marcador, hits, errores, LOB, entradas, equipo ganador y perdedor, lanzadores con W, L y SV, entradas extra, juego de una carrera, datos de la serie |
| `fact_team_game` | `game_pk, team_id` | rival, casa o visita, carreras anotadas y permitidas, hits, errores, victoria o derrota, diferencial |
| `fact_batting_game` | `game_pk, player_id` | equipo, rival, turno en la alineación, titular, posición, PA, AB, R, H, 1B, 2B, 3B, HR, RBI, BB, IBB, SO, HBP, SB, CS, SF, SH, TB, LOB, GIDP |
| `fact_pitching_game` | `game_pk, player_id` | orden de aparición, abridor, outs, IP, BF, lanzamientos, strikes, H, R, ER, BB, SO, HR, HBP, W, L, SV, HLD, BS, apertura de calidad, decisión |
| `game_details` | `game_pk` | asistencia, duración, clima, viento, primer lanzamiento, árbitro principal |

La llave de los hechos de bateo y pitcheo incluye también `team_id`, porque un jugador puede aparecer con los dos equipos en un juego reanudado; ver el hallazgo 13 de la [Evaluación de Fuentes](03_Evaluacion_de_Fuentes.md).

### Gold

| Objeto | Granularidad | Notas |
|---|---|---|
| `team_game_log` | equipo × juego | récord acumulado, diferencial, últimos 10, racha |
| `team_season_summary` | equipo × temporada × tipo de temporada | KPIs TEAM-001 a 013 y puestos oficiales |
| `head_to_head` | equipo × rival × temporada × tipo de temporada | KPIs H2H-001 a 004 |
| `player_season_batting` | jugador × temporada × tipo de temporada | KPIs BAT-001 a 010 |
| `player_season_pitching` | jugador × temporada × tipo de temporada | KPIs PIT-001 a 010 |
| `batting_game_log`, `pitching_game_log` | jugador × juego | KPIs FORM-001 a 003 |
| `country_season_summary` | país × temporada × tipo de temporada | KPIs DR-001 a 004 |
| `latest_game_day_lines` | vista | línea de cada jugador en la jornada más reciente, con su país de nacimiento (DR-007) |
| `dominican_batting_season`, `dominican_pitching_season`, `dominican_latest_games` | vistas | KPIs DR-005 y DR-006 |
| `dim_date`, `dim_team`, `dim_player`, `dim_venue`, `fact_*` | vistas de servicio y tabla | esquema estrella para Power BI |
| `league_daily_summary` | fecha × tipo de temporada | KPIs LG-001 a 004 |
| `game_features` | juego, completado o por jugar | variables previas al juego con corte en el tiempo, local − visitante |
| `game_predictions` | juego | probabilidad de victoria del local, ganador pronosticado, acierto, factores principales y grupo train, test o upcoming |
| `win_model_metrics`, `win_model_calibration`, `win_model_features` | ejecución del modelo | evaluación, calibración y factores del modelo de probabilidad de victoria |

## 4. Estrategia incremental

1. **La extracción** no repite trabajo hecho: boxscores de juegos completados que ya están en `metadata.extract_register`, jugadores que ya están en `dim_player` y estadios que ya están en `dim_venue`. Cada respuesta se resume con un hash; si el contenido es idéntico se registra como `UNCHANGED` y no se guarda.
2. **Bronze** usa Auto Loader con un checkpoint, así que cada archivo guardado se ingiere exactamente una vez.
3. **Los hechos Silver** leen solo las filas de Bronze con `_ingested_at` mayor que el watermark del consumidor, toman el contenido más reciente por solicitud y hacen `MERGE` por la llave de negocio. Con `full_refresh = true` se reprocesa toda la historia, por ejemplo después de agregar una columna.
4. **Gold** se recalcula desde Silver en cada ejecución.

## 5. Orquestación: `resources/jobs/mlb_performance_daily.job.json`

```
extract_mlb_api → bronze_ingest ─┬→ silver_dimensions ───────────────┐
                                 └→ silver_games → silver_boxscores ─┼→ gold_team_metrics ──────────────┐
                                                                     └→ gold_player_metrics → gold_dominican_players ─┴→ gold_semantic_layer → gold_game_features → ml_win_probability → data_quality → web_platform_export
```

Corre todos los días a las 06:07, hora de Santo Domingo, durante la temporada, y los lunes en temporada baja, del 5 de noviembre al 14 de marzo. Los parámetros del job (`mode`, `seasons`, `start_date`, `end_date`, `lookback_days`, `refresh_people`, `full_refresh`) llegan a cada notebook como widgets, así que una carga histórica es solo *Run now with different parameters* con `mode = backfill`.
