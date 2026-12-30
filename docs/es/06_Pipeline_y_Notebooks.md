# Guía del Pipeline y los Notebooks

## MLB Performance Intelligence Platform

Cómo se mueven los datos desde la MLB Stats API hasta la plataforma web: un Lakeflow Job, 13 tareas y un notebook por tarea. Cada notebook empieza con una celda Markdown que explica sus tablas y reglas de negocio; esta guía es el mapa que los conecta.

---

## 1. El job diario: `mlb_performance_intelligence_daily`

Está definido en [`resources/jobs/mlb_performance_daily.job.json`](../../resources/jobs/mlb_performance_daily.job.json) y se despliega con `src/setup/02_Deploy_Jobs` la primera vez, o con `scripts/databricks_deploy.py` desde GitHub Actions todos los días.

```
extract_mlb_api ─► bronze_ingest ─┬─► silver_dimensions ───────────────┬─► gold_team_metrics ──┐
                                  └─► silver_games ─► silver_boxscores ┴─► gold_player_metrics ─┤
                                                                            gold_dominican_players ◄┘
                                                                                     │
                                                         gold_semantic_layer ◄───────┘
                                                          ├─► gold_game_features ─► ml_win_probability ─┐
                                                          └─► data_quality ─────────────────────────────┴─► web_platform_export
```

| # | Tarea | Notebook | Depende de | Escribe |
|---|---|---|---|---|
| 1 | `extract_mlb_api` | `src/bronze/01_MLB_API_Extract` | ninguna | archivos JSON en el Volume `bronze.mlb_api_raw`, `metadata.extract_register` |
| 2 | `bronze_ingest` | `src/bronze/02_MLB_API_Bronze` | 1 | `bronze.mlb_api_responses` |
| 3 | `silver_dimensions` | `src/silver/01_Silver_Dimensions` | 2 | `silver.dim_team`, `dim_venue`, `dim_player`, `official_standings` |
| 4 | `silver_games` | `src/silver/02_Silver_Games` | 2 | `silver.fact_game`, `fact_team_game` |
| 5 | `silver_boxscores` | `src/silver/03_Silver_Boxscores` | 4 | `silver.fact_batting_game`, `fact_pitching_game`, `game_details` |
| 6 | `gold_team_metrics` | `src/gold/01_Gold_Team_Metrics` | 3, 4, 5 | `gold.team_game_log`, `team_season_summary`, `head_to_head` |
| 7 | `gold_player_metrics` | `src/gold/02_Gold_Player_Metrics` | 3, 5 | `gold.player_season_batting`, `player_season_pitching`, `batting_game_log`, `pitching_game_log` |
| 8 | `gold_dominican_players` | `src/gold/03_Gold_Dominican_Players` | 7 | `gold.country_season_summary` y vistas por país |
| 9 | `gold_semantic_layer` | `src/gold/04_Gold_Semantic_Layer` | 6, 8 | vistas `gold.dim_*` y `fact_*`, `league_daily_summary` |
| 10 | `gold_game_features` | `src/gold/05_Gold_Game_Features` | 9 | `gold.game_features` |
| 11 | `ml_win_probability` | `src/ml/01_Win_Probability_Model` | 10 | `gold.game_predictions`, `win_model_metrics`, `win_model_calibration`, `win_model_features` |
| 12 | `data_quality` | `src/quality/01_Data_Quality_Checks` | 9 | `quality.dq_results`; hace fallar el job si falla un control CRITICAL |
| 13 | `web_platform_export` | `src/exports/01_Web_Platform_Export` | 11, 12 | `/Volumes/mlb_intelligence/gold/exports/mlb_web_data.json` |

Parámetros del job y sus valores por defecto: `mode=daily`, `lookback_days=3`, `seasons=2024,2025,2026`, `future_days=400`, `full_refresh=false`. Una carga histórica es el mismo job con `mode=backfill`.

---

## 2. Notebook por notebook

El código compartido vive en `src/shared/` y lo importan todos los notebooks:

| Módulo | Qué contiene |
|---|---|
| `config.py` | Nombre del catálogo, rutas de los Volumes, tipos de juego (R, F, D, L, W), alias de países, constantes sabermétricas y nombres de tablas |
| `mlb_api.py` | `MlbApiClient` con reintentos y solicitudes en paralelo, constructores de solicitudes, ventanas de fechas, sobre JSON y SHA-256 |
| `pipeline.py` | `log_step` para la bitácora, `merge_upsert` (MERGE idempotente con evolución aditiva del esquema), `replace_table`, watermarks, `latest_payloads`, `num` (conversión segura en modo ANSI) y `record_dq` |
| `schemas.py` | Esquemas `from_json` para calendario, boxscore, personas, equipos, estadios y posiciones |

### Preparación

| Notebook | Propósito | Puntos clave |
|---|---|---|
| `setup/00_Create_Catalog_Schemas` | Catálogo `mlb_intelligence`, esquemas `bronze` `silver` `gold` `metadata` `quality` y Volumes | Idempotente con `IF NOT EXISTS`; se ejecuta una vez |
| `setup/01_Create_Metadata_Tables` | `metadata.pipeline_runs`, `extract_register`, `watermarks`, `quality.dq_results` | Las tablas Bronze, Silver y Gold las crea cada notebook en su primera escritura |
| `setup/02_Deploy_Jobs` | Crea los jobs de preparación y diario desde el repositorio y, si se quiere, inicia la carga histórica | Usa la sesión del propio notebook, sin tokens |

### Bronze: datos crudos, tal como llegan

| Notebook | Propósito | Puntos clave |
|---|---|---|
| `bronze/01_MLB_API_Extract` | Llama a `/schedule`, `/game/{pk}/boxscore`, `/people`, `/teams`, `/venues`, `/standings` | Widgets `mode` (daily, backfill o range), `lookback_days` y `future_days`. Cada respuesta va en un sobre con URL, parámetros, estado HTTP, hora y SHA-256, y se escribe como archivo; un contenido idéntico no se escribe dos veces. Solo se piden boxscores de juegos completados que todavía no se han guardado |
| `bronze/02_MLB_API_Bronze` | Ingiere los archivos nuevos en `bronze.mlb_api_responses` | **Auto Loader** (`cloudFiles`, `availableNow`) con checkpoint, así cada archivo se lee una sola vez; el contenido se guarda como texto para que un cambio en la API nunca bloquee la ingesta |

### Silver: limpio, tipado y homologado

| Notebook | Propósito | Puntos clave |
|---|---|---|
| `silver/01_Silver_Dimensions` | Equipos, estadios, jugadores con el país normalizado (por ejemplo `VEN` → Venezuela) y posiciones oficiales | Upserts con `MERGE` sobre la llave natural |
| `silver/02_Silver_Games` | Una fila por juego y dos filas por juego desde la vista de cada equipo | Incremental con watermark; **MERGE protegido**: una entrada posterior de "pospuesto" con el mismo `game_pk` nunca sobrescribe un juego completado; abridores probables y `start_time_tbd` para los próximos juegos |
| `silver/03_Silver_Boxscores` | Líneas de bateo y pitcheo por jugador y juego, asistencia y duración | Los jugadores del boxscore vienen en un mapa con llave `ID<playerId>`: se leen con un esquema tipado y `explode`, sin UDFs. La llave es `(game_pk, player_id, team_id)` porque un jugador puede aparecer con los dos equipos en un juego reanudado |

### Gold: KPIs de negocio y capa de servicio

| Notebook | Propósito | Puntos clave |
|---|---|---|
| `gold/01_Gold_Team_Metrics` | Récord, diferencial, victorias esperadas pitagóricas y suerte, divisiones, rachas y enfrentamientos | Se recalcula completo desde Silver en cada ejecución: tablas pequeñas y siempre consistentes |
| `gold/02_Gold_Player_Metrics` | Líneas de temporada de bateo y pitcheo, forma reciente y puestos en la liga | Entradas guardadas como outs; FIP con una constante de liga por temporada; reglas de calificación |
| `gold/03_Gold_Dominican_Players` | Producción por país de nacimiento, con foco en los dominicanos | Parte de los jugadores, jonrones y ponches de la liga; líneas de la jornada más reciente |
| `gold/04_Gold_Semantic_Layer` | Esquema estrella para Power BI y SQL, resumen diario de la liga | Vistas sobre Silver para que el BI nunca lea Silver directamente |
| `gold/05_Gold_Game_Features` | Variables previas al juego para cada juego | Joins con corte en el tiempo (*as-of*): solo información conocida antes del primer lanzamiento |

### Modelo, calidad y exportación

| Notebook | Propósito | Puntos clave |
|---|---|---|
| `ml/01_Win_Probability_Model` | Entrena, evalúa y puntúa el modelo de probabilidad de victoria | División por tiempo; ver el [09 Modelo de Probabilidad de Victoria](09_Modelo_Probabilidad_Victoria.md). Hay una versión explicada línea por línea en español: [`ml/01_Win_Probability_Model_Documentado_ES`](../../src/ml/01_Win_Probability_Model_Documentado_ES.ipynb) |
| `quality/01_Data_Quality_Checks` | 14 controles, incluida la conciliación con las posiciones oficiales | Ver [08 Calidad y Validación](08_Calidad_y_Validacion.md) |
| `exports/01_Web_Platform_Export` | Escribe el JSON que alimenta la plataforma web | Formato por columnas; las tablas de la página Liga se construyen desde la granularidad de juego |

---

## 3. Dónde encontrar cada pieza en el workspace de Databricks

| Qué | Ruta en el workspace |
|---|---|
| Notebooks (Git folder) | **Workspace → Users → *tu usuario* → MLB-Daily-Games-ETL-Pipeline → src** |
| Tablas | **Catalog → mlb_intelligence → bronze / silver / gold / metadata / quality** |
| Archivos crudos | **Catalog → mlb_intelligence → bronze → Volumes → mlb_api_raw** |
| Exportación web | **Catalog → mlb_intelligence → gold → Volumes → exports** |
| Job, gráfico e historial de ejecuciones | **Jobs & Pipelines → mlb_performance_intelligence_daily**, pestañas *Runs* y *Tasks* |
| Bitácora de ejecución como tabla | `SELECT * FROM mlb_intelligence.metadata.pipeline_runs ORDER BY started_at DESC` |
