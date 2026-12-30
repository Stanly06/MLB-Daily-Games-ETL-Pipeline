# Preguntas de Negocio y Catálogo de KPIs

## MLB Performance Intelligence Platform

Cada KPI de esta página está implementado en una tabla o vista Gold; los nombres de columna van en `código`. Las columnas de granularidad `season` y `season_type` (`Regular Season` o `Postseason`) aplican a todos los KPIs de nivel temporada.

---

## 1. KPIs de equipo: `gold.team_season_summary`, `gold.team_game_log`

| ID | KPI | Definición o fórmula | Columnas |
|---|---|---|---|
| TEAM-001 | Récord | Victorias, derrotas y % de victorias = V / J, solo juegos completados | `wins`, `losses`, `win_pct` |
| TEAM-002 | Diferencial de carreras | Carreras anotadas − carreras permitidas | `run_differential` |
| TEAM-003 | Carreras por juego | CA / J y CP / J | `runs_scored_per_game`, `runs_allowed_per_game` |
| TEAM-004 | % de victorias pitagórico | CA^1.83 / (CA^1.83 + CP^1.83) | `pythagorean_win_pct` |
| TEAM-005 | Victorias esperadas | % pitagórico × J | `expected_wins` |
| TEAM-006 | Suerte | Victorias − victorias esperadas; positivo significa que ganó más de lo que sugiere su diferencial | `luck_wins` |
| TEAM-007 | Casa y visita | Récord en casa y de visita | `home_wins` … `away_losses` |
| TEAM-008 | Juegos cerrados | Récord en juegos de una carrera y en entradas extra | `one_run_wins` … `extra_inning_losses` |
| TEAM-009 | Palizas | Juegos ganados o perdidos por 5 carreras o más | `blowout_wins`, `blowout_losses` |
| TEAM-010 | Forma | Récord en los últimos 10 y racha actual, por ejemplo `W4` | `last_10_wins`, `last_10_losses`, `current_streak` |
| TEAM-011 | Rachas más largas | Racha ganadora y perdedora más larga de la temporada | `longest_win_streak`, `longest_losing_streak` |
| TEAM-012 | Trayectoria de la temporada | Récord, % de victorias, diferencial y últimos 10 acumulados juego a juego | `team_game_log.*_to_date`, `wins_last_10` |
| TEAM-013 | Asistencia promedio en casa | Promedio de asistencia de los juegos en casa completados | `avg_home_attendance` |

## 2. KPIs de enfrentamientos: `gold.head_to_head`

| ID | KPI | Definición | Columnas |
|---|---|---|---|
| H2H-001 | Récord directo | Victorias, derrotas y % de un equipo contra un rival | `wins`, `losses`, `win_pct` |
| H2H-002 | Carreras en el enfrentamiento | Carreras anotadas, permitidas y diferencial | `runs_scored`, `runs_allowed`, `run_differential` |
| H2H-003 | Encuentros | Cantidad de juegos, juegos en casa, primer y último encuentro | `games`, `home_games`, `first_meeting`, `last_meeting` |
| H2H-004 | Último resultado | Resultado y marcador del encuentro más reciente, por ejemplo `W 5-3` | `last_result` |

El récord directo histórico desde 2024 es la suma de todas las temporadas; en Power BI se obtiene al no filtrar la temporada.

## 3. KPIs de bateo: `gold.player_season_batting`

| ID | KPI | Fórmula | Columna |
|---|---|---|---|
| BAT-001 | Promedio de bateo | H / AB | `avg` |
| BAT-002 | Porcentaje de embasarse | (H + BB + HBP) / (AB + BB + HBP + SF) | `obp` |
| BAT-003 | Slugging | TB / AB | `slg` |
| BAT-004 | OPS | OBP + SLG | `ops` |
| BAT-005 | Poder aislado | SLG − AVG | `iso` |
| BAT-006 | BABIP | (H − HR) / (AB − SO − HR + SF) | `babip` |
| BAT-007 | Tasa de ponches y de bases por bolas | SO / PA y BB / PA en % | `k_pct`, `bb_pct` |
| BAT-008 | Estadísticas de conteo | G, PA, AB, R, H, 2B, 3B, HR, RBI, BB, SO, SB, CS | `games` … `cs` |
| BAT-009 | Calificación | PA ≥ 3.1 × juegos del equipo, en temporada regular | `is_qualified` |
| BAT-010 | Posición en la liga | Puesto en OPS y AVG entre calificados; en HR, RBI y SB entre todos | `ops_rank_qualified`, `avg_rank_qualified`, `hr_rank`, `rbi_rank`, `sb_rank` |

## 4. KPIs de pitcheo: `gold.player_season_pitching`

| ID | KPI | Fórmula | Columna |
|---|---|---|---|
| PIT-001 | ERA | 9 × ER / IP | `era` |
| PIT-002 | WHIP | (BB + H) / IP | `whip` |
| PIT-003 | Ponches por 9 | 9 × SO / IP | `k_per_9` |
| PIT-004 | Bases por bolas y jonrones por 9 | 9 × BB / IP, 9 × HR / IP | `bb_per_9`, `hr_per_9` |
| PIT-005 | K-BB % | (SO − BB) / bateadores enfrentados | `k_minus_bb_pct` |
| PIT-006 | FIP | (13·HR + 3·(BB + HBP) − 2·SO) / IP + cFIP; cFIP = ERA de la liga − FIP bruto de la liga en la temporada | `fip` |
| PIT-007 | Aperturas de calidad | Aperturas de al menos 6 IP (18 outs) con 3 ER o menos | `quality_starts` |
| PIT-008 | Rol | Abridor si GS ≥ G / 2; si no, relevista | `role` |
| PIT-009 | Calificación | IP ≥ 1.0 × juegos del equipo, en temporada regular | `is_qualified` |
| PIT-010 | Posición en la liga | Puesto en ERA entre calificados; en SO, W y SV entre todos | `era_rank_qualified`, `so_rank`, `w_rank`, `sv_rank` |

Las entradas se guardan como **outs**, en enteros exactos, y se convierten: IP = outs / 3. Se muestra `6.1` para 6⅓ entradas.

## 5. KPIs de forma: `gold.batting_game_log`, `gold.pitching_game_log`

| ID | KPI | Definición | Columna |
|---|---|---|---|
| FORM-001 | Forma al bate | AVG y OPS de los últimos 15 juegos del jugador | `avg_last_15`, `ops_last_15`, `hr_last_15` |
| FORM-002 | Línea acumulada | AVG, OPS y HR acumulados después de cada juego | `avg_season_to_date`, `ops_season_to_date`, `hr_season_to_date` |
| FORM-003 | Forma en el montículo | ERA y WHIP de las últimas 5 apariciones contra la ERA acumulada | `era_last_5`, `whip_last_5`, `era_season_to_date` |

Señal de racha en Power BI: `ops_last_15 − ops_season_to_date`.

## 6. Jugadores por país, con foco en los dominicanos: `gold.country_season_summary`, `gold.latest_game_day_lines`, vistas `gold.dominican_*`

| ID | KPI | Definición | Objeto |
|---|---|---|---|
| DR-001 | Jugadores dominicanos | Jugadores distintos con `birth_country = 'Dominican Republic'` que batearon o lanzaron | `country_season_summary.players` |
| DR-002 | Parte de la liga | Jugadores dominicanos / todos los jugadores, en % | `pct_of_players` |
| DR-003 | Parte de la producción | Porcentaje de los jonrones de la liga y de los ponches de los lanzadores | `pct_of_home_runs`, `pct_of_strikeouts` |
| DR-004 | Ranking de países | Puesto de cada país por cantidad de jugadores | `country_rank_by_players` |
| DR-005 | Mejores dominicanos | Bateadores y lanzadores dominicanos ordenados por OPS, HR, SO y SV con su posición en la liga | `dominican_batting_season`, `dominican_pitching_season` |
| DR-006 | Jornada más reciente | Línea de cada dominicano en la jornada más reciente | `dominican_latest_games` |
| DR-007 | Cualquier país | DR-001 a DR-006 para cualquier país de nacimiento, en el explorador de países de la web | `country_season_summary`, `latest_game_day_lines` |

## 7. Modelo de probabilidad de victoria: `gold.game_features`, `gold.game_predictions`, `gold.win_model_*`

| ID | Resultado | Definición | Objeto |
|---|---|---|---|
| ML-001 | Probabilidad de victoria del local | P(gana el local) según el modelo seleccionado; los próximos juegos se puntúan con los abridores probables | `game_predictions.home_win_prob` |
| ML-002 | Ganador pronosticado | Equipo con probabilidad de 50 % o más | `game_predictions.predicted_winner_id` |
| ML-003 | Precisión fuera de muestra | Porcentaje de juegos de la temporada de prueba en que ganó el equipo pronosticado, contra las líneas base | `win_model_metrics` |
| ML-004 | Log loss y Brier | Calidad de las probabilidades; más bajo es mejor | `win_model_metrics` |
| ML-005 | Calibración | Porcentaje de victorias pronosticado contra el real del favorito, por rango de probabilidad | `win_model_calibration` |
| ML-006 | Factores | Coeficientes estandarizados y los 3 factores principales de cada juego | `win_model_features`, `game_predictions.top_factors` |
| ML-007 | Comparación con el mercado (web) | Probabilidad implícita sin margen a partir de los momios americanos que escribe el usuario, ventaja = modelo − mercado y valor esperado por cada $100 | solo en la plataforma web |

Variables, local menos visitante: % de victorias, diferencial de carreras por juego, últimos 10, rendimiento en casa o de visita, FIP y K−BB% del abridor, ERA del bullpen y su carga de 3 días, días de descanso; además el factor del estadio con temporadas anteriores y la marca de postemporada.

## 8. Calendario

| ID | Resultado | Definición | Objeto |
|---|---|---|---|
| CAL-001 | Calendario de la temporada | Todos los juegos por fecha, con resultado o abridores probables y la elección del modelo | `fact_game`, juegos completados y por jugar |
| CAL-002 | Rivales | Juegos, juegos en casa y de visita y primera fecha contra cada rival, por equipo y temporada | plataforma web, a partir de `fact_game` |

## 9. Vista ejecutiva de la liga: exportación `team_batting`, `team_pitching`, `league_monthly` (página Liga de la web)

Se construye desde la granularidad de juego de Silver (`fact_batting_game`, `fact_pitching_game`, `fact_team_game`), así que un jugador cambiado cuenta para el equipo con el que jugó ese día. Las tablas de temporada por jugador asignan toda la temporada de un jugador cambiado a su último equipo y no se deben sumar por equipo. Solo juegos completados. La exportación lleva estadísticas de conteo; cada tasa se calcula con numeradores y denominadores sumados, nunca como promedio de tasas de equipos o jugadores.

| ID | KPI | Fórmula | Notas |
|---|---|---|---|
| LG-005 | Carreras y jonrones por juego de equipo | R ÷ juegos de equipo; HR ÷ juegos de equipo | Convención de la MLB: cada juego cuenta una vez por equipo; el valor por juego con ambos equipos se muestra como secundario |
| LG-006 | AVG, OBP, SLG y OPS de la liga | H ÷ AB; (H + BB + HBP) ÷ (AB + BB + HBP + SF); TB ÷ AB; OBP + SLG | Con totales de la liga. 2024 = .243 / .312 / .399 / .711, iguales a los publicados por la MLB |
| LG-007 | ERA y WHIP de la liga | 27 × ER ÷ outs; 3 × (BB + H) ÷ outs | IP = outs ÷ 3; se muestra `1450.2` para 1450⅔ |
| LG-008 | Cambio contra la temporada anterior | (actual − anterior) ÷ anterior | Solo para el mismo tipo de temporada; las estadísticas de conteo solo cuando ambas temporadas tienen una cantidad comparable de juegos, ± 2 % |
| LG-009 | Tendencia ofensiva mensual | R/J, HR/J, AVG, OBP, SLG, OPS, SO/J o BB/J por mes y liga del equipo al bate | Marzo se agrupa con abril y octubre con septiembre, en temporada regular |
| TEAM-014 | Ofensiva del equipo | J, R, R/J, HR, AVG, OBP, SLG, OPS, ISO = SLG − AVG | El bateo coincide con las estadísticas oficiales de equipo de la MLB en las 90 temporadas de equipo 2024–2026 |
| TEAM-015 | Pitcheo del equipo | ERA, WHIP, SO, K/9, BB/9, HR/9 = 27 × estadística ÷ outs | ER es la suma de las carreras limpias de los lanzadores; la ERA oficial de equipo usa carreras limpias de equipo, de 1 a 4 menos por temporada en algunos equipos, 0.03 de ERA como máximo |
| TEAM-016 | FIP del equipo | (13·HR + 3·(BB + HBP) − 2·SO) ÷ IP + cFIP | cFIP = ERA de la liga − FIP de la liga sin constante, por temporada y tipo, la misma constante de PIT-006; el FIP de la liga es igual a su ERA por construcción, por eso no se muestra como KPI de liga |

## 10. KPIs de liga y operación: `gold.league_daily_summary`, `metadata`, `quality`

| ID | KPI | Definición | Objeto |
|---|---|---|---|
| LG-001 | Juegos por día | Juegos programados, completados y pospuestos, y juegos de reposición jugados | `scheduled_games`, `completed_games`, `postponed_games`, `makeup_games` |
| LG-002 | Ambiente ofensivo | Carreras totales, promedio de carreras por juego completado y jonrones | `total_runs`, `avg_runs_per_game`, `home_runs` |
| LG-003 | Frecuencia de juegos cerrados | Juegos de entradas extra y de una carrera | `extra_inning_games`, `one_run_games` |
| LG-004 | Asistencia y ritmo | Asistencia promedio y duración del juego en minutos | `avg_attendance`, `avg_duration_minutes` |
| OPS-001 | Salud del pipeline | Estado, registros y duración por tarea y ejecución | `metadata.pipeline_runs` |
| OPS-002 | Calidad de datos | Resultado de cada control por ejecución, incluida la conciliación con las posiciones oficiales | `quality.dq_results` |

## 11. Páginas del dashboard (Power BI)

| Página | KPIs principales | Fuente Gold |
|---|---|---|
| Resumen de la liga | TEAM-001, 002, 006, LG-001 a 004 | `team_season_summary`, `league_daily_summary` |
| Equipo | TEAM-001 a 013 | `team_season_summary`, `team_game_log` |
| Jugador | BAT-*, PIT-*, FORM-* | `player_season_batting`, `player_season_pitching`, bitácoras por juego |
| Enfrentamientos | H2H-001 a 004 | `head_to_head`, `fact_game` |
| Países, dominicanos en MLB por defecto | DR-001 a 007 | `country_season_summary`, `latest_game_day_lines`, `dominican_*` |
| Pronósticos | ML-001 a 007 | `game_predictions`, `win_model_*` |
| Calendario | CAL-001, CAL-002 | `fact_game` |
| Salud de los datos | OPS-001, OPS-002 | `metadata.pipeline_runs`, `quality.dq_results` |
