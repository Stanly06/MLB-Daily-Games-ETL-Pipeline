# Diccionario de Datos

## MLB Performance Intelligence Platform

Todas las tablas y vistas del catálogo de Unity Catalog `mlb_intelligence`, generadas desde el propio Lakehouse
con los nombres y tipos de columna tal como están guardados. Los conteos de filas son de la carga 2024–2026 de
octubre de 2026 y crecen con cada ejecución; las cifras de la temporada 2026 completa están en
[Calidad y Validación](08_Calidad_y_Validacion.md).

Las fórmulas de las columnas de KPIs están en el [02 Catálogo de KPIs](02_Catalogo_de_KPIs.md) y las relaciones en el [04 Modelo de Datos](04_Modelo_de_Datos.md).

| Esquema | Objetos | Función |
|---|---|---|
| `bronze` | 1 | Respuestas crudas de la API tal como llegaron |
| `silver` | 9 | Dimensiones y hechos limpios, tipados y homologados |
| `gold` | 26 | KPIs de negocio, capa de servicio (esquema estrella), variables y predicciones del modelo |
| `metadata` | 3 | Bitácora de ejecución, registro de extracción, watermarks |
| `quality` | 1 | Resultados de calidad de datos por ejecución |

## `bronze`

### `bronze.mlb_api_responses` (tabla)

**Granularidad:** una fila por archivo de la API guardado · **Lo construye:** `src/bronze/02_MLB_API_Bronze` · **Filas:** 7,485

Bronze: cada respuesta de la MLB Stats API guardada en el archivo crudo, una fila por archivo, con el JSON tal como llegó. Solo inserción; Silver usa la extracción más reciente por (endpoint, request_key).

<details><summary>13 columnas</summary>

| Columna | Tipo |
|---|---|
| `endpoint` | string |
| `request_key` | string |
| `request_url` | string |
| `status_code` | int |
| `extracted_at` | timestamp |
| `extract_run_id` | string |
| `payload_sha256` | string |
| `payload` | string |
| `_source_file` | string |
| `_source_file_size` | bigint |
| `_source_modified_at` | timestamp |
| `_ingested_at` | timestamp |
| `_batch_id` | string |

</details>

## `silver`

### `silver.dim_player` (tabla)

**Granularidad:** una fila por jugador · **Lo construye:** `src/silver/01_Silver_Dimensions` · **Filas:** 2,101

Silver: perfiles de jugadores (país de nacimiento, posición, lado de bateo y de lanzar, debut) de cada jugador que aparece en un boxscore

<details><summary>20 columnas</summary>

| Columna | Tipo |
|---|---|
| `player_id` | int |
| `player_name` | string |
| `first_name` | string |
| `last_name` | string |
| `birth_date` | date |
| `birth_city` | string |
| `birth_state_province` | string |
| `birth_country` | string |
| `is_dominican` | boolean |
| `height_in` | int |
| `weight_lb` | int |
| `primary_position` | string |
| `primary_position_name` | string |
| `position_type` | string |
| `bats` | string |
| `throws` | string |
| `mlb_debut_date` | date |
| `is_active` | boolean |
| `current_team_id` | int |
| `updated_at` | timestamp |

</details>

### `silver.dim_team` (tabla)

**Granularidad:** una fila por equipo · **Lo construye:** `src/silver/01_Silver_Dimensions` · **Filas:** 30

Silver: equipos de la MLB (atributos actuales de la temporada más reciente extraída)

<details><summary>16 columnas</summary>

| Columna | Tipo |
|---|---|
| `team_id` | int |
| `team_name` | string |
| `team_abbreviation` | string |
| `club_name` | string |
| `location_name` | string |
| `short_name` | string |
| `league_id` | int |
| `league_name` | string |
| `league_abbreviation` | string |
| `division_id` | int |
| `division_name` | string |
| `home_venue_id` | int |
| `home_venue_name` | string |
| `first_year_of_play` | int |
| `latest_season` | int |
| `updated_at` | timestamp |

</details>

### `silver.dim_venue` (tabla)

**Granularidad:** una fila por estadio · **Lo construye:** `src/silver/01_Silver_Dimensions` · **Filas:** 41

Silver: estadios donde se jugaron los juegos del alcance

<details><summary>10 columnas</summary>

| Columna | Tipo |
|---|---|
| `venue_id` | int |
| `venue_name` | string |
| `city` | string |
| `state` | string |
| `country` | string |
| `latitude` | double |
| `longitude` | double |
| `elevation_ft` | int |
| `is_active` | boolean |
| `updated_at` | timestamp |

</details>

### `silver.fact_batting_game` (tabla)

**Granularidad:** jugador × equipo × juego · **Lo construye:** `src/silver/03_Silver_Boxscores` · **Filas:** 156,064

Silver: una línea de bateo por jugador y juego (turno en la alineación, PA, AB, H, 2B, 3B, HR, RBI, BB, SO, SB...)

<details><summary>35 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `player_id` | int |
| `player_name` | string |
| `team_id` | int |
| `opponent_id` | int |
| `is_home` | boolean |
| `season` | int |
| `game_type` | string |
| `season_type` | string |
| `official_date` | date |
| `batting_order` | int |
| `lineup_slot` | int |
| `is_starter` | boolean |
| `position` | string |
| `pa` | int |
| `ab` | int |
| `r` | int |
| `h` | int |
| `doubles` | int |
| `triples` | int |
| `hr` | int |
| `rbi` | int |
| `bb` | int |
| `ibb` | int |
| `so` | int |
| `hbp` | int |
| `sb` | int |
| `cs` | int |
| `sf` | int |
| `sh` | int |
| `tb` | int |
| `lob` | int |
| `gidp` | int |
| `singles` | int |
| `updated_at` | timestamp |

</details>

### `silver.fact_game` (tabla)

**Granularidad:** una fila por juego (completado, por jugar o pospuesto) · **Lo construye:** `src/silver/02_Silver_Games` · **Filas:** 9,852

Silver: una fila por juego de la MLB en el alcance (temporada regular y postemporada), marcador final, line score, decisiones y estado

<details><summary>51 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `season` | int |
| `game_type` | string |
| `game_type_name` | string |
| `season_type` | string |
| `official_date` | date |
| `game_datetime_utc` | timestamp |
| `status_code` | string |
| `status_detail` | string |
| `status_reason` | string |
| `start_time_tbd` | boolean |
| `is_completed` | boolean |
| `is_tie` | boolean |
| `home_team_id` | int |
| `away_team_id` | int |
| `home_score` | int |
| `away_score` | int |
| `home_hits` | int |
| `away_hits` | int |
| `home_errors` | int |
| `away_errors` | int |
| `home_left_on_base` | int |
| `away_left_on_base` | int |
| `innings_played` | int |
| `scheduled_innings` | int |
| `venue_id` | int |
| `venue_name` | string |
| `day_night` | string |
| `double_header` | string |
| `game_number` | int |
| `game_description` | string |
| `series_description` | string |
| `series_game_number` | int |
| `games_in_series` | int |
| `winning_pitcher_id` | int |
| `losing_pitcher_id` | int |
| `save_pitcher_id` | int |
| `home_probable_pitcher_id` | int |
| `home_probable_pitcher` | string |
| `away_probable_pitcher_id` | int |
| `away_probable_pitcher` | string |
| `rescheduled_from_utc` | timestamp |
| `was_rescheduled` | boolean |
| `source_extracted_at` | timestamp |
| `winning_team_id` | int |
| `losing_team_id` | int |
| `total_runs` | int |
| `run_margin` | int |
| `is_extra_innings` | boolean |
| `is_one_run_game` | boolean |
| `updated_at` | timestamp |

</details>

### `silver.fact_pitching_game` (tabla)

**Granularidad:** aparición de un lanzador (jugador × equipo × juego) · **Lo construye:** `src/silver/03_Silver_Boxscores` · **Filas:** 63,653

Silver: una línea de pitcheo por aparición de cada lanzador (outs, IP, H, ER, BB, SO, HR, lanzamientos, decisión, apertura de calidad)

<details><summary>40 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `player_id` | int |
| `player_name` | string |
| `team_id` | int |
| `opponent_id` | int |
| `is_home` | boolean |
| `season` | int |
| `game_type` | string |
| `season_type` | string |
| `official_date` | date |
| `appearance_order` | int |
| `is_starter` | boolean |
| `outs` | int |
| `innings_pitched` | double |
| `innings_pitched_display` | string |
| `batters_faced` | int |
| `pitches` | int |
| `strikes` | int |
| `h` | int |
| `r` | int |
| `er` | int |
| `bb` | int |
| `ibb` | int |
| `so` | int |
| `hr` | int |
| `hbp` | int |
| `wp` | int |
| `w` | int |
| `l` | int |
| `sv` | int |
| `svo` | int |
| `hld` | int |
| `bs` | int |
| `cg` | int |
| `sho` | int |
| `inherited_runners` | int |
| `inherited_runners_scored` | int |
| `is_quality_start` | boolean |
| `decision` | string |
| `updated_at` | timestamp |

</details>

### `silver.fact_team_game` (tabla)

**Granularidad:** dos filas por juego (una por equipo) · **Lo construye:** `src/silver/02_Silver_Games` · **Filas:** 19,704

Silver: dos filas por juego (una por equipo) con carreras anotadas y permitidas, hits, errores y resultado

<details><summary>26 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `season` | int |
| `game_type` | string |
| `season_type` | string |
| `official_date` | date |
| `game_datetime_utc` | timestamp |
| `is_completed` | boolean |
| `team_id` | int |
| `opponent_id` | int |
| `is_home` | boolean |
| `runs_scored` | int |
| `runs_allowed` | int |
| `hits` | int |
| `hits_allowed` | int |
| `errors` | int |
| `left_on_base` | int |
| `is_win` | boolean |
| `is_loss` | boolean |
| `run_differential` | int |
| `venue_id` | int |
| `day_night` | string |
| `double_header` | string |
| `game_number` | int |
| `is_extra_innings` | boolean |
| `is_one_run_game` | boolean |
| `updated_at` | timestamp |

</details>

### `silver.game_details` (tabla)

**Granularidad:** una fila por juego completado · **Lo construye:** `src/silver/03_Silver_Boxscores` · **Filas:** 7,414

Silver: asistencia, duración, clima y árbitro principal por juego completado

<details><summary>8 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `attendance` | int |
| `duration_minutes` | int |
| `weather` | string |
| `wind` | string |
| `first_pitch_local` | string |
| `home_plate_umpire` | string |
| `updated_at` | timestamp |

</details>

### `silver.official_standings` (tabla)

**Granularidad:** equipo × temporada (posiciones oficiales de la MLB) · **Lo construye:** `src/silver/01_Silver_Dimensions` · **Filas:** 90

Silver: posiciones oficiales de temporada regular de la MLB, usadas para conciliar las victorias, derrotas y carreras calculadas desde los juegos

<details><summary>18 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `team_id` | int |
| `division_id` | int |
| `games_played` | int |
| `wins` | int |
| `losses` | int |
| `runs_scored` | int |
| `runs_allowed` | int |
| `run_differential` | int |
| `win_pct` | double |
| `division_rank` | int |
| `league_rank` | int |
| `games_back` | string |
| `wild_card_games_back` | string |
| `clinch_indicator` | string |
| `streak` | string |
| `as_of` | timestamp |
| `updated_at` | timestamp |

</details>

## `gold`

### `gold.batting_game_log` (tabla)

**Granularidad:** jugador × juego · **Lo construye:** `src/gold/02_Gold_Player_Metrics` · **Filas:** 156,064

Gold: bitácora de bateo por juego con AVG, OPS y HR de los últimos 15 juegos y acumulados de la temporada

<details><summary>28 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `player_id` | int |
| `game_pk` | bigint |
| `official_date` | date |
| `team_id` | int |
| `opponent_id` | int |
| `is_home` | boolean |
| `lineup_slot` | int |
| `position` | string |
| `pa` | int |
| `ab` | int |
| `r` | int |
| `h` | int |
| `doubles` | int |
| `triples` | int |
| `hr` | int |
| `rbi` | int |
| `bb` | int |
| `so` | int |
| `sb` | int |
| `player_game_number` | int |
| `avg_last_15` | double |
| `ops_last_15` | double |
| `hr_last_15` | bigint |
| `avg_season_to_date` | double |
| `ops_season_to_date` | double |
| `hr_season_to_date` | bigint |

</details>

### `gold.country_season_summary` (tabla)

**Granularidad:** país de nacimiento × temporada × tipo de temporada · **Lo construye:** `src/gold/03_Gold_Dominican_Players` · **Filas:** 120

Gold: jugadores y producción por país de nacimiento, temporada y tipo de temporada, con su parte de los totales de la liga

<details><summary>18 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `birth_country` | string |
| `players` | bigint |
| `hitters` | bigint |
| `pitchers` | bigint |
| `h` | bigint |
| `hr` | bigint |
| `rbi` | bigint |
| `sb` | bigint |
| `pitcher_wins` | bigint |
| `saves` | bigint |
| `pitcher_strikeouts` | bigint |
| `era` | double |
| `pct_of_players` | double |
| `pct_of_home_runs` | double |
| `pct_of_strikeouts` | double |
| `country_rank_by_players` | int |

</details>

### `gold.dim_date` (tabla)

**Granularidad:** una fila por fecha · **Lo construye:** `src/gold/04_Gold_Semantic_Layer` · **Filas:** 1,461

Gold: dimensión de calendario que cubre todas las temporadas de la plataforma

<details><summary>10 columnas</summary>

| Columna | Tipo |
|---|---|
| `date` | date |
| `year` | int |
| `month` | int |
| `month_name` | string |
| `month_year` | string |
| `month_key` | int |
| `week_of_year` | int |
| `day_of_week` | int |
| `day_name` | string |
| `is_weekend` | boolean |

</details>

### `gold.dim_player` (vista)

**Lo construye:** `src/gold/04_Gold_Semantic_Layer` · **Filas:** 2,101

Gold: dimensión de jugadores (país de nacimiento, posición, lado de bateo y de lanzar)

<details><summary>20 columnas</summary>

| Columna | Tipo |
|---|---|
| `player_id` | int |
| `player_name` | string |
| `first_name` | string |
| `last_name` | string |
| `birth_date` | date |
| `birth_city` | string |
| `birth_state_province` | string |
| `birth_country` | string |
| `is_dominican` | boolean |
| `height_in` | int |
| `weight_lb` | int |
| `primary_position` | string |
| `primary_position_name` | string |
| `position_type` | string |
| `bats` | string |
| `throws` | string |
| `mlb_debut_date` | date |
| `is_active` | boolean |
| `current_team_id` | int |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.dim_team` (vista)

**Lo construye:** `src/gold/04_Gold_Semantic_Layer` · **Filas:** 30

Gold: dimensión de equipos

<details><summary>16 columnas</summary>

| Columna | Tipo |
|---|---|
| `team_id` | int |
| `team_name` | string |
| `team_abbreviation` | string |
| `club_name` | string |
| `location_name` | string |
| `short_name` | string |
| `league_id` | int |
| `league_name` | string |
| `league_abbreviation` | string |
| `division_id` | int |
| `division_name` | string |
| `home_venue_id` | int |
| `home_venue_name` | string |
| `first_year_of_play` | int |
| `latest_season` | int |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.dim_venue` (vista)

**Lo construye:** `src/gold/04_Gold_Semantic_Layer` · **Filas:** 41

Gold: dimensión de estadios

<details><summary>10 columnas</summary>

| Columna | Tipo |
|---|---|
| `venue_id` | int |
| `venue_name` | string |
| `city` | string |
| `state` | string |
| `country` | string |
| `latitude` | double |
| `longitude` | double |
| `elevation_ft` | int |
| `is_active` | boolean |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.dominican_batting_season` (vista)

**Lo construye:** `src/gold/03_Gold_Dominican_Players` · **Filas:** 233

Gold: bateadores nacidos en la República Dominicana por temporada, con su puesto entre dominicanos y en la liga

<details><summary>51 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `player_id` | int |
| `player_name` | string |
| `birth_country` | string |
| `is_dominican` | boolean |
| `primary_position` | string |
| `bats` | string |
| `age` | bigint |
| `team_id` | int |
| `team_abbreviation` | string |
| `teams_played` | bigint |
| `games` | bigint |
| `games_started` | bigint |
| `pa` | bigint |
| `ab` | bigint |
| `r` | bigint |
| `h` | bigint |
| `singles` | bigint |
| `doubles` | bigint |
| `triples` | bigint |
| `hr` | bigint |
| `rbi` | bigint |
| `bb` | bigint |
| `ibb` | bigint |
| `so` | bigint |
| `hbp` | bigint |
| `sb` | bigint |
| `cs` | bigint |
| `sf` | bigint |
| `sh` | bigint |
| `tb` | bigint |
| `gidp` | bigint |
| `avg` | double |
| `obp` | double |
| `slg` | double |
| `ops` | double |
| `iso` | double |
| `babip` | double |
| `k_pct` | double |
| `bb_pct` | double |
| `sb_success_rate` | double |
| `is_qualified` | boolean |
| `ops_rank_qualified` | int |
| `avg_rank_qualified` | int |
| `hr_rank` | int |
| `rbi_rank` | int |
| `sb_rank` | int |
| `dominican_ops_rank` | int |
| `dominican_hr_rank` | int |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.dominican_latest_games` (vista)

**Lo construye:** `src/gold/03_Gold_Dominican_Players` · **Filas:** 4

Gold: líneas de bateo y pitcheo de cada jugador dominicano en la jornada más reciente

<details><summary>19 columnas</summary>

| Columna | Tipo |
|---|---|
| `line_type` | string |
| `official_date` | date |
| `game_pk` | bigint |
| `player_id` | int |
| `player_name` | string |
| `birth_country` | string |
| `is_dominican` | boolean |
| `team_abbreviation` | string |
| `opponent` | string |
| `position` | string |
| `line` | string |
| `hits` | int |
| `home_runs` | int |
| `rbi` | int |
| `innings` | string |
| `strikeouts` | int |
| `earned_runs` | int |
| `decision` | string |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.dominican_pitching_season` (vista)

**Lo construye:** `src/gold/03_Gold_Dominican_Players` · **Filas:** 286

Gold: lanzadores nacidos en la República Dominicana por temporada, con su puesto entre dominicanos y en la liga

<details><summary>54 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `player_id` | int |
| `player_name` | string |
| `birth_country` | string |
| `is_dominican` | boolean |
| `throws` | string |
| `age` | bigint |
| `team_id` | int |
| `team_abbreviation` | string |
| `teams_played` | bigint |
| `role` | string |
| `games` | bigint |
| `games_started` | bigint |
| `w` | bigint |
| `l` | bigint |
| `sv` | bigint |
| `svo` | bigint |
| `hld` | bigint |
| `bs` | bigint |
| `cg` | bigint |
| `sho` | bigint |
| `quality_starts` | bigint |
| `outs` | bigint |
| `ip` | double |
| `ip_display` | string |
| `batters_faced` | bigint |
| `pitches` | bigint |
| `h` | bigint |
| `r` | bigint |
| `er` | bigint |
| `bb` | bigint |
| `ibb` | bigint |
| `so` | bigint |
| `hr` | bigint |
| `hbp` | bigint |
| `era` | double |
| `whip` | double |
| `k_per_9` | double |
| `bb_per_9` | double |
| `hr_per_9` | double |
| `k_bb_ratio` | double |
| `k_pct` | double |
| `bb_pct` | double |
| `k_minus_bb_pct` | double |
| `fip` | double |
| `is_qualified` | boolean |
| `era_rank_qualified` | int |
| `so_rank` | int |
| `w_rank` | int |
| `sv_rank` | int |
| `dominican_so_rank` | int |
| `dominican_sv_rank` | int |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.fact_batting_game` (vista)

**Lo construye:** `src/gold/04_Gold_Semantic_Layer` · **Filas:** 156,064

Gold: línea de bateo por jugador y juego

<details><summary>35 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `player_id` | int |
| `player_name` | string |
| `team_id` | int |
| `opponent_id` | int |
| `is_home` | boolean |
| `season` | int |
| `game_type` | string |
| `season_type` | string |
| `official_date` | date |
| `batting_order` | int |
| `lineup_slot` | int |
| `is_starter` | boolean |
| `position` | string |
| `pa` | int |
| `ab` | int |
| `r` | int |
| `h` | int |
| `doubles` | int |
| `triples` | int |
| `hr` | int |
| `rbi` | int |
| `bb` | int |
| `ibb` | int |
| `so` | int |
| `hbp` | int |
| `sb` | int |
| `cs` | int |
| `sf` | int |
| `sh` | int |
| `tb` | int |
| `lob` | int |
| `gidp` | int |
| `singles` | int |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.fact_game` (vista)

**Lo construye:** `src/gold/04_Gold_Semantic_Layer` · **Filas:** 9,852

Gold: una fila por juego con nombres de equipos, asistencia y duración

<details><summary>57 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `season` | int |
| `game_type` | string |
| `game_type_name` | string |
| `season_type` | string |
| `official_date` | date |
| `game_datetime_utc` | timestamp |
| `status_code` | string |
| `status_detail` | string |
| `status_reason` | string |
| `start_time_tbd` | boolean |
| `is_completed` | boolean |
| `is_tie` | boolean |
| `home_team_id` | int |
| `away_team_id` | int |
| `home_score` | int |
| `away_score` | int |
| `home_hits` | int |
| `away_hits` | int |
| `home_errors` | int |
| `away_errors` | int |
| `home_left_on_base` | int |
| `away_left_on_base` | int |
| `innings_played` | int |
| `scheduled_innings` | int |
| `venue_id` | int |
| `venue_name` | string |
| `day_night` | string |
| `double_header` | string |
| `game_number` | int |
| `game_description` | string |
| `series_description` | string |
| `series_game_number` | int |
| `games_in_series` | int |
| `winning_pitcher_id` | int |
| `losing_pitcher_id` | int |
| `save_pitcher_id` | int |
| `home_probable_pitcher_id` | int |
| `home_probable_pitcher` | string |
| `away_probable_pitcher_id` | int |
| `away_probable_pitcher` | string |
| `rescheduled_from_utc` | timestamp |
| `was_rescheduled` | boolean |
| `winning_team_id` | int |
| `losing_team_id` | int |
| `total_runs` | int |
| `run_margin` | int |
| `is_extra_innings` | boolean |
| `is_one_run_game` | boolean |
| `home_team` | string |
| `away_team` | string |
| `matchup` | string |
| `attendance` | int |
| `duration_minutes` | int |
| `weather` | string |
| `home_plate_umpire` | string |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.fact_pitching_game` (vista)

**Lo construye:** `src/gold/04_Gold_Semantic_Layer` · **Filas:** 63,653

Gold: línea de pitcheo por aparición

<details><summary>40 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `player_id` | int |
| `player_name` | string |
| `team_id` | int |
| `opponent_id` | int |
| `is_home` | boolean |
| `season` | int |
| `game_type` | string |
| `season_type` | string |
| `official_date` | date |
| `appearance_order` | int |
| `is_starter` | boolean |
| `outs` | int |
| `innings_pitched` | double |
| `innings_pitched_display` | string |
| `batters_faced` | int |
| `pitches` | int |
| `strikes` | int |
| `h` | int |
| `r` | int |
| `er` | int |
| `bb` | int |
| `ibb` | int |
| `so` | int |
| `hr` | int |
| `hbp` | int |
| `wp` | int |
| `w` | int |
| `l` | int |
| `sv` | int |
| `svo` | int |
| `hld` | int |
| `bs` | int |
| `cg` | int |
| `sho` | int |
| `inherited_runners` | int |
| `inherited_runners_scored` | int |
| `is_quality_start` | boolean |
| `decision` | string |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.fact_team_game` (vista)

**Lo construye:** `src/gold/04_Gold_Semantic_Layer` · **Filas:** 14,828

Gold: juegos completados desde la perspectiva de cada equipo

<details><summary>26 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `season` | int |
| `game_type` | string |
| `season_type` | string |
| `official_date` | date |
| `game_datetime_utc` | timestamp |
| `is_completed` | boolean |
| `team_id` | int |
| `opponent_id` | int |
| `is_home` | boolean |
| `runs_scored` | int |
| `runs_allowed` | int |
| `hits` | int |
| `hits_allowed` | int |
| `errors` | int |
| `left_on_base` | int |
| `is_win` | boolean |
| `is_loss` | boolean |
| `run_differential` | int |
| `venue_id` | int |
| `day_night` | string |
| `double_header` | string |
| `game_number` | int |
| `is_extra_innings` | boolean |
| `is_one_run_game` | boolean |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.game_features` (tabla)

**Granularidad:** una fila por juego (visto desde el local, antes del juego) · **Lo construye:** `src/gold/05_Gold_Game_Features` · **Filas:** 9,850

Gold: una fila por juego con variables previas al juego con corte en el tiempo (local menos visitante) para el modelo de probabilidad de victoria

<details><summary>48 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `season` | int |
| `season_type` | string |
| `game_type` | string |
| `official_date` | date |
| `game_datetime_utc` | timestamp |
| `status_detail` | string |
| `is_completed` | boolean |
| `home_team_id` | int |
| `away_team_id` | int |
| `venue_id` | int |
| `venue_name` | string |
| `home_win` | int |
| `home_starter_id` | int |
| `away_starter_id` | int |
| `home_starter_known` | boolean |
| `away_starter_known` | boolean |
| `home_games_before` | bigint |
| `away_games_before` | bigint |
| `home_wp` | double |
| `away_wp` | double |
| `home_rdpg` | double |
| `away_rdpg` | double |
| `home_last10` | double |
| `away_last10` | double |
| `home_split` | double |
| `away_split` | double |
| `home_sp_fip` | double |
| `away_sp_fip` | double |
| `home_sp_kbb` | double |
| `away_sp_kbb` | double |
| `home_bp_era` | decimal(38,17) |
| `away_bp_era` | decimal(38,17) |
| `home_bp_outs_3d` | bigint |
| `away_bp_outs_3d` | bigint |
| `home_rest` | int |
| `away_rest` | int |
| `d_win_pct` | double |
| `d_run_diff` | double |
| `d_last10` | double |
| `d_split` | double |
| `d_starter_fip` | double |
| `d_starter_kbb` | double |
| `d_bullpen_era` | decimal(38,16) |
| `d_bullpen_fatigue` | bigint |
| `d_rest` | int |
| `park_factor` | double |
| `is_postseason` | int |

</details>

### `gold.game_predictions` (tabla)

**Granularidad:** una fila por juego · **Lo construye:** `src/ml/01_Win_Probability_Model` · **Filas:** 9,850

Gold: probabilidad de victoria del local por juego (train dentro de la muestra, test fuera de la muestra, upcoming puntuado por el modelo final)

<details><summary>24 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_pk` | bigint |
| `season` | bigint |
| `season_type` | string |
| `official_date` | date |
| `home_team_id` | bigint |
| `away_team_id` | bigint |
| `home_starter_id` | double |
| `away_starter_id` | double |
| `home_starter_known` | boolean |
| `away_starter_known` | boolean |
| `home_sp_fip` | double |
| `away_sp_fip` | double |
| `home_wp` | double |
| `away_wp` | double |
| `home_last10` | double |
| `away_last10` | double |
| `park_factor` | double |
| `home_win` | double |
| `home_win_prob` | double |
| `predicted_winner_id` | bigint |
| `correct` | boolean |
| `split` | string |
| `top_factors` | string |
| `model` | string |

</details>

### `gold.head_to_head` (tabla)

**Granularidad:** equipo × rival × temporada × tipo de temporada · **Lo construye:** `src/gold/01_Gold_Team_Metrics` · **Filas:** 2,676

Gold: récord de cada equipo contra cada rival por temporada y tipo de temporada (juegos, V-D, carreras, primer y último encuentro, último resultado)

<details><summary>17 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `team_id` | int |
| `team_name` | string |
| `opponent_id` | int |
| `opponent_name` | string |
| `games` | bigint |
| `wins` | bigint |
| `losses` | bigint |
| `win_pct` | double |
| `runs_scored` | bigint |
| `runs_allowed` | bigint |
| `run_differential` | bigint |
| `home_games` | bigint |
| `first_meeting` | date |
| `last_meeting` | date |
| `last_result` | string |

</details>

### `gold.latest_game_day_lines` (vista)

**Granularidad:** línea de jugador en la jornada más reciente · **Lo construye:** `src/gold/03_Gold_Dominican_Players` · **Filas:** 32

Gold: línea de bateo y pitcheo de cada jugador en la jornada más reciente, con su país de nacimiento

<details><summary>19 columnas</summary>

| Columna | Tipo |
|---|---|
| `line_type` | string |
| `official_date` | date |
| `game_pk` | bigint |
| `player_id` | int |
| `player_name` | string |
| `birth_country` | string |
| `is_dominican` | boolean |
| `team_abbreviation` | string |
| `opponent` | string |
| `position` | string |
| `line` | string |
| `hits` | int |
| `home_runs` | int |
| `rbi` | int |
| `innings` | string |
| `strikeouts` | int |
| `earned_runs` | int |
| `decision` | string |
| `Storage Properties` | [serialization.format=1] |

</details>

### `gold.league_daily_summary` (tabla)

**Granularidad:** fecha × tipo de temporada · **Lo construye:** `src/gold/04_Gold_Semantic_Layer` · **Filas:** 810

Gold: KPIs diarios de la liga (juegos completados y pospuestos, carreras, jonrones, entradas extra, asistencia y duración)

<details><summary>14 columnas</summary>

| Columna | Tipo |
|---|---|
| `game_date` | date |
| `season` | int |
| `season_type` | string |
| `scheduled_games` | bigint |
| `completed_games` | bigint |
| `postponed_games` | bigint |
| `makeup_games` | bigint |
| `total_runs` | bigint |
| `avg_runs_per_game` | double |
| `extra_inning_games` | bigint |
| `one_run_games` | bigint |
| `home_runs` | bigint |
| `avg_attendance` | double |
| `avg_duration_minutes` | double |

</details>

### `gold.pitching_game_log` (tabla)

**Granularidad:** aparición de un lanzador · **Lo construye:** `src/gold/02_Gold_Player_Metrics` · **Filas:** 63,653

Gold: bitácora de pitcheo por aparición con ERA y WHIP de las últimas 5 apariciones y acumulados de la temporada

<details><summary>24 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `player_id` | int |
| `game_pk` | bigint |
| `official_date` | date |
| `team_id` | int |
| `opponent_id` | int |
| `is_home` | boolean |
| `is_starter` | boolean |
| `innings_pitched_display` | string |
| `outs` | int |
| `h` | int |
| `er` | int |
| `bb` | int |
| `so` | int |
| `hr` | int |
| `pitches` | int |
| `decision` | string |
| `is_quality_start` | boolean |
| `appearance_number` | int |
| `era_last_5` | double |
| `whip_last_5` | double |
| `era_season_to_date` | double |
| `so_season_to_date` | bigint |

</details>

### `gold.player_season_batting` (tabla)

**Granularidad:** jugador × temporada × tipo de temporada · **Lo construye:** `src/gold/02_Gold_Player_Metrics` · **Filas:** 2,732

Gold: línea de bateo de temporada por jugador, temporada y tipo de temporada (AVG/OBP/SLG/OPS, ISO, BABIP, K%, BB%, calificación y puestos)

<details><summary>48 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `player_id` | int |
| `player_name` | string |
| `birth_country` | string |
| `is_dominican` | boolean |
| `primary_position` | string |
| `bats` | string |
| `age` | bigint |
| `team_id` | int |
| `team_abbreviation` | string |
| `teams_played` | bigint |
| `games` | bigint |
| `games_started` | bigint |
| `pa` | bigint |
| `ab` | bigint |
| `r` | bigint |
| `h` | bigint |
| `singles` | bigint |
| `doubles` | bigint |
| `triples` | bigint |
| `hr` | bigint |
| `rbi` | bigint |
| `bb` | bigint |
| `ibb` | bigint |
| `so` | bigint |
| `hbp` | bigint |
| `sb` | bigint |
| `cs` | bigint |
| `sf` | bigint |
| `sh` | bigint |
| `tb` | bigint |
| `gidp` | bigint |
| `avg` | double |
| `obp` | double |
| `slg` | double |
| `ops` | double |
| `iso` | double |
| `babip` | double |
| `k_pct` | double |
| `bb_pct` | double |
| `sb_success_rate` | double |
| `is_qualified` | boolean |
| `ops_rank_qualified` | int |
| `avg_rank_qualified` | int |
| `hr_rank` | int |
| `rbi_rank` | int |
| `sb_rank` | int |

</details>

### `gold.player_season_pitching` (tabla)

**Granularidad:** jugador × temporada × tipo de temporada · **Lo construye:** `src/gold/02_Gold_Player_Metrics` · **Filas:** 3,009

Gold: línea de pitcheo de temporada por jugador, temporada y tipo de temporada (ERA, WHIP, K/9, FIP, aperturas de calidad, calificación y puestos)

<details><summary>51 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `player_id` | int |
| `player_name` | string |
| `birth_country` | string |
| `is_dominican` | boolean |
| `throws` | string |
| `age` | bigint |
| `team_id` | int |
| `team_abbreviation` | string |
| `teams_played` | bigint |
| `role` | string |
| `games` | bigint |
| `games_started` | bigint |
| `w` | bigint |
| `l` | bigint |
| `sv` | bigint |
| `svo` | bigint |
| `hld` | bigint |
| `bs` | bigint |
| `cg` | bigint |
| `sho` | bigint |
| `quality_starts` | bigint |
| `outs` | bigint |
| `ip` | double |
| `ip_display` | string |
| `batters_faced` | bigint |
| `pitches` | bigint |
| `h` | bigint |
| `r` | bigint |
| `er` | bigint |
| `bb` | bigint |
| `ibb` | bigint |
| `so` | bigint |
| `hr` | bigint |
| `hbp` | bigint |
| `era` | double |
| `whip` | double |
| `k_per_9` | double |
| `bb_per_9` | double |
| `hr_per_9` | double |
| `k_bb_ratio` | double |
| `k_pct` | double |
| `bb_pct` | double |
| `k_minus_bb_pct` | double |
| `fip` | double |
| `is_qualified` | boolean |
| `era_rank_qualified` | int |
| `so_rank` | int |
| `w_rank` | int |
| `sv_rank` | int |

</details>

### `gold.team_game_log` (tabla)

**Granularidad:** equipo × juego · **Lo construye:** `src/gold/01_Gold_Team_Metrics` · **Filas:** 14,828

Gold: bitácora del equipo juego a juego con récord acumulado, diferencial de carreras, últimos 10 y racha

<details><summary>27 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `game_type` | string |
| `team_id` | int |
| `game_pk` | bigint |
| `official_date` | date |
| `team_game_number` | int |
| `opponent_id` | int |
| `is_home` | boolean |
| `runs_scored` | int |
| `runs_allowed` | int |
| `run_differential` | int |
| `hits` | int |
| `errors` | int |
| `result` | string |
| `is_win` | boolean |
| `is_loss` | boolean |
| `is_extra_innings` | boolean |
| `is_one_run_game` | boolean |
| `wins_to_date` | bigint |
| `losses_to_date` | bigint |
| `win_pct_to_date` | double |
| `run_differential_to_date` | bigint |
| `wins_last_10` | bigint |
| `games_last_10` | bigint |
| `streak_length` | int |
| `streak_code` | string |

</details>

### `gold.team_season_summary` (tabla)

**Granularidad:** equipo × temporada × tipo de temporada · **Lo construye:** `src/gold/01_Gold_Team_Metrics` · **Filas:** 126

Gold: récord del equipo y sus divisiones por temporada y tipo de temporada, diferencial de carreras, victorias esperadas pitagóricas y suerte

<details><summary>41 columnas</summary>

| Columna | Tipo |
|---|---|
| `season` | int |
| `season_type` | string |
| `team_id` | int |
| `team_name` | string |
| `team_abbreviation` | string |
| `league_abbreviation` | string |
| `division_name` | string |
| `games` | bigint |
| `wins` | bigint |
| `losses` | bigint |
| `win_pct` | double |
| `runs_scored` | bigint |
| `runs_allowed` | bigint |
| `run_differential` | bigint |
| `runs_scored_per_game` | double |
| `runs_allowed_per_game` | double |
| `pythagorean_win_pct` | double |
| `expected_wins` | double |
| `luck_wins` | double |
| `home_wins` | bigint |
| `home_losses` | bigint |
| `away_wins` | bigint |
| `away_losses` | bigint |
| `one_run_wins` | bigint |
| `one_run_losses` | bigint |
| `extra_inning_wins` | bigint |
| `extra_inning_losses` | bigint |
| `blowout_wins` | bigint |
| `blowout_losses` | bigint |
| `last_10_wins` | bigint |
| `last_10_losses` | bigint |
| `current_streak` | string |
| `longest_win_streak` | int |
| `longest_losing_streak` | int |
| `avg_home_attendance` | double |
| `division_rank` | int |
| `league_rank` | int |
| `games_back` | string |
| `wild_card_games_back` | string |
| `clinch_indicator` | string |
| `last_game_date` | date |

</details>

### `gold.win_model_calibration` (tabla)

**Granularidad:** rango de probabilidad · **Lo construye:** `src/ml/01_Win_Probability_Model` · **Filas:** 5

Gold: calibración del modelo seleccionado en la temporada de prueba (porcentaje de victorias pronosticado contra el real del favorito)

<details><summary>5 columnas</summary>

| Columna | Tipo |
|---|---|
| `bucket` | string |
| `games` | bigint |
| `predicted` | double |
| `actual` | double |
| `test_season` | bigint |

</details>

### `gold.win_model_features` (tabla)

**Granularidad:** una fila por variable · **Lo construye:** `src/ml/01_Win_Probability_Model` · **Filas:** 11

Gold: coeficientes estandarizados de la regresión logística (lo que mueve la probabilidad de victoria)

<details><summary>4 columnas</summary>

| Columna | Tipo |
|---|---|
| `feature` | string |
| `label` | string |
| `coefficient` | double |
| `abs_importance` | double |

</details>

### `gold.win_model_metrics` (tabla)

**Granularidad:** modelo × grupo · **Lo construye:** `src/ml/01_Win_Probability_Model` · **Filas:** 6

Gold: métricas del modelo de probabilidad de victoria (train y test, líneas base, modelo seleccionado)

<details><summary>10 columnas</summary>

| Columna | Tipo |
|---|---|
| `model` | string |
| `split` | string |
| `games` | bigint |
| `accuracy` | double |
| `log_loss` | double |
| `brier` | double |
| `auc` | double |
| `selected` | boolean |
| `test_season` | bigint |
| `trained_at` | timestamp |

</details>

## `metadata`

### `metadata.extract_register` (tabla)

**Granularidad:** una fila por solicitud a la API · **Lo construye:** `src/setup/01_Create_Metadata_Tables` · **Filas:** 7,489

Registro de extracción: cada solicitud a la MLB Stats API con su resultado; guía la extracción incremental

<details><summary>11 columnas</summary>

| Columna | Tipo |
|---|---|
| `endpoint` | string |
| `request_key` | string |
| `request_url` | string |
| `status_code` | int |
| `outcome` | string |
| `error` | string |
| `payload_sha256` | string |
| `file_path` | string |
| `bytes` | bigint |
| `extracted_at` | timestamp |
| `run_id` | string |

</details>

### `metadata.pipeline_runs` (tabla)

**Granularidad:** tarea × ejecución · **Lo construye:** `src/setup/01_Create_Metadata_Tables` · **Filas:** 176

Bitácora de ejecución: una fila por ejecución de cada tarea del pipeline (horas en UTC)

<details><summary>11 columnas</summary>

| Columna | Tipo |
|---|---|
| `pipeline_name` | string |
| `run_id` | string |
| `layer` | string |
| `task` | string |
| `status` | string |
| `message` | string |
| `execution_window` | string |
| `records_processed` | bigint |
| `started_at` | timestamp |
| `ended_at` | timestamp |
| `duration_seconds` | double |

</details>

### `metadata.watermarks` (tabla)

**Granularidad:** una fila por consumidor incremental · **Lo construye:** `src/setup/01_Create_Metadata_Tables` · **Filas:** 2

Watermarks del procesamiento incremental de los consumidores Silver

<details><summary>3 columnas</summary>

| Columna | Tipo |
|---|---|
| `consumer` | string |
| `high_watermark` | timestamp |
| `updated_at` | timestamp |

</details>

## `quality`

### `quality.dq_results` (tabla)

**Granularidad:** control × ejecución · **Lo construye:** `src/quality/01_Data_Quality_Checks` · **Filas:** 154

Resultados de calidad de datos: una fila por control y ejecución

<details><summary>11 columnas</summary>

| Columna | Tipo |
|---|---|
| `run_id` | string |
| `check_id` | string |
| `check_name` | string |
| `layer` | string |
| `table_name` | string |
| `severity` | string |
| `status` | string |
| `failed_rows` | bigint |
| `checked_rows` | bigint |
| `details` | string |
| `checked_at` | timestamp |

</details>
