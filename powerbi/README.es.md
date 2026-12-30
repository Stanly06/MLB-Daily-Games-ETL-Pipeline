# Power BI: reporte MLB Performance Intelligence

*[English](README.md) · Español*

Guía para construir el reporte de Power BI sobre la capa Gold. Las medidas están en [`measures.dax`](measures.dax) y el tema de colores en [`mlb_intelligence_theme.json`](mlb_intelligence_theme.json).

## 1. Conexión

1. En Databricks: **SQL Warehouses** → tu warehouse serverless → **Connection details**; copia *Server hostname* y *HTTP path*.
2. Crea un token de acceso personal: **Settings → Developer → Access tokens**.
3. Power BI Desktop → **Get data → Azure Databricks** → pega el hostname y el HTTP path → modo **Import** → autentícate con el token.
4. Selecciona el catálogo `mlb_intelligence`, el esquema `gold` y carga los objetos de la sección 2.

## 2. Modelo

| Objeto | Función | Cargar |
|---|---|---|
| `dim_date` | Calendario; márcala como tabla de fechas sobre `date` | sí |
| `dim_team`, `dim_player`, `dim_venue` | Dimensiones | sí |
| `fact_game`, `fact_team_game`, `fact_batting_game`, `fact_pitching_game` | Hechos por juego | sí |
| `team_season_summary`, `team_game_log`, `head_to_head` | KPIs de equipo | sí |
| `player_season_batting`, `player_season_pitching`, `batting_game_log`, `pitching_game_log` | KPIs de jugador | sí |
| `country_season_summary`, `dominican_latest_games` | Jugadores dominicanos | sí |
| `league_daily_summary` | Tendencia de la liga | sí |

**Relaciones**, en una sola dirección y de uno a varios desde la dimensión:

| Desde (1) | Hacia (*) |
|---|---|
| `dim_date[date]` | `fact_game[official_date]`, `fact_team_game[official_date]`, `fact_batting_game[official_date]`, `fact_pitching_game[official_date]`, `team_game_log[official_date]`, `batting_game_log[official_date]`, `pitching_game_log[official_date]`, `league_daily_summary[game_date]` |
| `dim_team[team_id]` | `fact_team_game[team_id]`, `fact_batting_game[team_id]`, `fact_pitching_game[team_id]`, `team_season_summary[team_id]`, `team_game_log[team_id]`, `head_to_head[team_id]`, `player_season_batting[team_id]`, `player_season_pitching[team_id]` |
| `dim_player[player_id]` | `fact_batting_game[player_id]`, `fact_pitching_game[player_id]`, `player_season_batting[player_id]`, `player_season_pitching[player_id]`, `batting_game_log[player_id]`, `pitching_game_log[player_id]` |
| `dim_venue[venue_id]` | `fact_game[venue_id]` |

Agrega una tabla desconectada **`Opponent`** (`Opponent = SELECTCOLUMNS(dim_team, "opponent_id", dim_team[team_id], "opponent", dim_team[team_name])`) relacionada con `head_to_head[opponent_id]`, para que la página de enfrentamientos pueda elegir dos equipos.

Segmentadores en todas las páginas: `season` y `season_type`, con *Regular Season* por defecto.

## 3. Páginas

| # | Página | Visuales | Pregunta que responde |
|---|---|---|---|
| 1 | **Resumen de la liga** | Tarjetas de juegos, carreras promedio, HR y asistencia promedio; matriz de posiciones por división con V, D, PCT, JD, diferencial, racha y últimos 10; dispersión *diferencial de carreras contra victorias*; barras de *luck_wins* por equipo | ¿Quién es bueno y quién tiene suerte? |
| 2 | **Equipo** | Segmentador de equipo; tarjetas de récord, diferencial, victorias esperadas, suerte y racha; líneas de *win_pct_to_date* y *run_differential_to_date* por número de juego; casa y visita, juegos de una carrera y entradas extra; tabla de los últimos 10 juegos | ¿Cómo le va de verdad a este equipo? |
| 3 | **Jugador** | Buscador de jugador; tarjeta de perfil con equipo, posición, lado de bateo y de lanzar, edad y país de nacimiento; tarjetas de la línea de temporada (AVG/OBP/SLG/OPS o ERA/WHIP/FIP); línea *ops_last_15* contra *ops_season_to_date*; tabla de juegos; tabla por temporada | ¿Está este jugador en racha o en baja? |
| 4 | **Enfrentamientos** | Segmentadores de equipo y rival; tarjetas de juegos, V-D y carreras; tabla de cada encuentro desde `fact_game` con fecha, estadio, marcador y lanzador ganador | ¿Cuándo se enfrentaron y quién ganó? |
| 5 | **Líderes** | Top 10 calificados en OPS, HR y SB; top 10 calificados en ERA, SO y SV; filtro por liga | ¿Quién lidera la liga? |
| 6 | **Dominicanos en MLB** | Tarjetas de jugadores dominicanos, % de la liga y % de los HR; barras de *jugadores por país*; mejores bateadores y lanzadores dominicanos; tabla `dominican_latest_games`, "cómo les fue anoche" | ¿Cómo rinden los jugadores dominicanos? |
| 7 | **Salud de los datos** | Estado de la última ejecución por tarea (`metadata.pipeline_runs`) y controles de calidad (`quality.dq_results`) | ¿Puedo confiar en los números de hoy? |

## 4. Actualización

Programa la actualización del conjunto de datos en el servicio de Power BI después del job de Databricks, que corre a diario a las 06:07 hora de Santo Domingo, por ejemplo a las 07:30. En temporada baja el job corre solo los lunes.
