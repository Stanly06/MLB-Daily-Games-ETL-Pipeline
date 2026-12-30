# Calidad de Datos y Validación

## MLB Performance Intelligence Platform

Hay dos niveles de control: controles automáticos dentro de cada ejecución del job y validaciones puntuales contra cifras oficiales de la MLB que demuestran que los KPIs son correctos.

---

## 1. Controles automáticos: `src/quality/01_Data_Quality_Checks`

Los resultados se guardan por ejecución en `quality.dq_results`. Si falla un control **CRITICAL**, falla el job; la exportación web depende de él y no se ejecuta, así que la plataforma conserva los últimos datos buenos.

| ID | Control | Capa | Severidad |
|---|---|---|---|
| DQ-001 | Juego completado sin boxscore | Silver | CRITICAL |
| DQ-002 | `game_pk` duplicado en `fact_game` | Silver | CRITICAL |
| DQ-003 | Juego completado sin sus dos filas de equipo | Silver | CRITICAL |
| DQ-004 | Juego completado sin marcador o sin ganador | Silver | CRITICAL |
| DQ-005 | `(game_pk, player_id, team_id)` duplicado en bateo | Silver | CRITICAL |
| DQ-006 | `(game_pk, player_id, team_id)` duplicado en pitcheo | Silver | CRITICAL |
| DQ-007 | Línea de bateo inválida: H > AB, HR > H o AB > PA | Silver | CRITICAL |
| DQ-008 | Línea de pitcheo inválida: ER > R u outs negativos | Silver | CRITICAL |
| DQ-009 | Las carreras del equipo en el marcador no coinciden con la suma de las carreras de los jugadores en el boxscore | Silver | CRITICAL |
| DQ-010 | Las carreras del rival no coinciden con las carreras permitidas por los lanzadores | Silver | CRITICAL |
| DQ-011 | Jugador en los hechos sin perfil en `dim_player` | Silver | WARNING |
| DQ-012 | Equipo o estadio sin fila en su dimensión | Silver | WARNING |
| DQ-013 | Victorias, derrotas o carreras distintas a las posiciones oficiales de la MLB | Gold | CRITICAL |
| DQ-014 | Temporada de equipo cargada de forma incompleta, con menos juegos que las posiciones oficiales | Gold | WARNING |

**Última ejecución en producción, 28 de diciembre de 2026: 14 de 14 controles aprobados.** Temporadas 2024 a 2026 completas, hasta el último juego de la Serie Mundial del 28 de octubre de 2026:

| Medida | Valor |
|---|---|
| Juegos completados, todos con boxscore | 7,418 |
| Juegos en `fact_game`, incluidos los programados de 2027 | 9,852 |
| Líneas de bateo | 156,156 |
| Apariciones de lanzadores | 63,700 |
| Jugadores con estadísticas, todos con perfil | 2,077 |
| Carreras cuadradas por juego de equipo (DQ-009 y DQ-010) | 14,836 / 14,836 |
| Temporadas de equipo conciliadas con las posiciones oficiales (DQ-013) | 90 / 90 |

El workflow de publicación agrega un último filtro antes de cambiar la página: la exportación debe tener al menos 2,000 juegos, no tener más de 8 días de antigüedad y no tener ningún control CRITICAL fallido. En temporada baja, una exportación de hasta 28 días solo genera una advertencia y la página conserva los últimos datos buenos.

---

## 2. Validación contra cifras oficiales de la MLB

| Qué se comparó | Fuente de verdad | Resultado |
|---|---|---|
| Victorias, derrotas, carreras anotadas y permitidas por equipo, 2024–2026 | `/standings`, con DQ-013 en cada ejecución | 90 / 90 iguales |
| AVG, OBP, SLG, OPS y ERA de la liga, 2024 | Totales de liga publicados por la MLB | .243 / .312 / .399 / .711 / 4.08, iguales |
| Bateo por equipo (H, AB, HR, BB, SO, R, TB, SF, HBP), 2024–2026 | `/teams/stats?group=hitting` | 90 / 90 iguales |
| Pitcheo por equipo (outs, H, BB, SO, HR, HBP), 2024–2026 | `/teams/stats?group=pitching` | 90 / 90 iguales |
| Carreras limpias por equipo | `/teams/stats?group=pitching` | 46 temporadas de equipo con 1 a 4 ER más, ver la nota; diferencia máxima de ERA de 0.02 |

**Nota sobre las carreras limpias:** la MLB calcula la ERA de equipo con las carreras limpias *del equipo*. Si hay un error antes de que entre un relevista, una carrera puede ser limpia para el lanzador pero sucia para el equipo, así que la suma de las carreras limpias de los lanzadores puede ser un poco mayor. La plataforma usa esa suma, que es el único valor disponible en las líneas del boxscore, y lo indica en la página.

**Nota sobre las carreras por jugador:** la exportación web conserva las líneas de bateo con al menos una aparición al plato; un corredor emergente que anotó sin batear no aparece en esa tabla, 1 carrera en 2026. Las carreras de equipo y de liga salen de los hechos por equipo y están completas.

---

## 3. Pruebas antes de desplegar

| Prueba | Cómo |
|---|---|
| Pruebas unitarias del cliente de la API, las ventanas de fechas y el sobre | `python -m pytest tests/` |
| Pipeline completo en una laptop | `python tests/local_run.py --backfill 2024,2025,2026` ejecuta cada notebook sin cambios sobre Spark y Delta locales, en modo ANSI como Databricks serverless |
| Plataforma web | Se construye con `web/build.py` y se revisa en un navegador sin interfaz: las 9 páginas, en español e inglés, en escritorio, tableta y celular, sin errores en la consola |
