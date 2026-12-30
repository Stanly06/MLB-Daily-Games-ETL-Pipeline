<p align="center">
  <img src="assets/thumbnail_v1.png" width="900" alt="MLB Performance Intelligence Platform en Databricks"/>
</p>

<h1 align="center">⚾ MLB Performance Intelligence Platform</h1>

<p align="center">
  <a href="README.md">English</a> · <b>Español</b>
</p>

<p align="center">
  <b>MLB Stats API → Lakehouse en Databricks → modelo de probabilidad de victoria → plataforma web bilingüe y Power BI</b><br/>
  Todos los juegos de temporada regular y postemporada desde 2024, a nivel de juego, equipo y jugador, actualizados de forma automática.
</p>

<p align="center">
  <a href="https://stanly06.github.io/mlb-intelligence/"><img src="https://img.shields.io/badge/Plataforma_en_vivo-ES%20%7C%20EN-002D72?style=for-the-badge&logo=githubpages&logoColor=white" alt="Plataforma en vivo"/></a>
  <a href="docs/es/12_Guia_Paso_a_Paso.md"><img src="https://img.shields.io/badge/Gu%C3%ADa-paso_a_paso-D50032?style=for-the-badge&logo=readthedocs&logoColor=white" alt="Guía paso a paso"/></a>
  <a href="docs/es/README.md"><img src="https://img.shields.io/badge/Documentaci%C3%B3n-13_documentos-15803D?style=for-the-badge&logo=bookstack&logoColor=white" alt="Documentación"/></a>
  <a href="https://youtu.be/9-r3s-l7B14"><img src="https://img.shields.io/badge/Video-15_min-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="Video del proyecto"/></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Databricks-FF3621?style=flat-square&logo=databricks&logoColor=white" alt="Databricks"/>
  <img src="https://img.shields.io/badge/PySpark-E25A1C?style=flat-square&logo=apachespark&logoColor=white" alt="PySpark"/>
  <img src="https://img.shields.io/badge/Delta_Lake-00ADD4?style=flat-square" alt="Delta Lake"/>
  <img src="https://img.shields.io/badge/Unity_Catalog-6D28D9?style=flat-square" alt="Unity Catalog"/>
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn"/>
  <img src="https://img.shields.io/badge/MLflow-0194E2?style=flat-square&logo=mlflow&logoColor=white" alt="MLflow"/>
  <img src="https://img.shields.io/badge/Power_BI-F2C811?style=flat-square&logoColor=black" alt="Power BI"/>
  <img src="https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="GitHub Actions"/>
  <img src="https://img.shields.io/badge/Chart.js-FF6384?style=flat-square&logo=chartdotjs&logoColor=white" alt="Chart.js"/>
  <img src="https://img.shields.io/badge/REST_API-MLB_Stats-041E42?style=flat-square&logo=json&logoColor=white" alt="MLB Stats API"/>
</p>

## 🎬 Video del proyecto

<p align="center">
  <a href="https://youtu.be/9-r3s-l7B14"><img src="assets/video_thumbnail.jpg" width="640" alt="Ver en YouTube el recorrido de 15 minutos por el proyecto"/></a><br/>
  <sub>15 minutos en español, con capítulos: requerimientos de negocio, arquitectura, los notebooks de Databricks capa por capa, calidad de datos, el modelo de probabilidad de victoria, orquestación, CI/CD y un recorrido por la plataforma web.</sub>
</p>

<p align="center">
  <a href="#-problema-de-negocio">Problema</a> ·
  <a href="#-arquitectura">Arquitectura</a> ·
  <a href="#-resultados-validados">Resultados</a> ·
  <a href="#-modelo-de-probabilidad-de-victoria">Modelo</a> ·
  <a href="#-automatización">Automatización</a> ·
  <a href="#-estado-y-próximas-fechas">Estado</a> ·
  <a href="#-ejecútalo-tú-mismo">Ejecútalo</a> ·
  <a href="#-documentación">Documentación</a> ·
  <a href="#-hoja-de-ruta">Hoja de ruta</a>
</p>

---

## 📈 En cifras

| **7,418** juegos<br/><sub>temporadas 2024, 2025 y 2026 completas, regular y postemporada</sub> | **219,856** líneas de jugador<br/><sub>156,156 de bateo · 63,700 de pitcheo</sub> | **90 / 90** temporadas de equipo<br/><sub>conciliadas con las posiciones oficiales de la MLB</sub> | **56.1 %** de acierto<br/><sub>modelo de victoria en una temporada no vista (línea base 52.9 %)</sub> |
|:---:|:---:|:---:|:---:|
| **6** endpoints de la API<br/><sub>schedule · boxscore · people · teams · venues · standings</sub> | **13** tareas automáticas<br/><sub>Lakeflow Job a las 06:07, hora de Santo Domingo</sub> | **14** controles de calidad<br/><sub>un fallo crítico bloquea la publicación</sub> | **9** páginas web<br/><sub>en español e inglés, en GitHub Pages</sub> |

> **v2.** La primera versión ([`legacy/v1`](legacy/v1/)) solo cargaba el calendario de ayer en un resumen diario. La v2 agrega boxscores, jugadores, equipos, estadios y posiciones, una carga histórica, procesamiento incremental, 20 objetos de KPIs en Gold, controles de calidad con conciliación externa, un modelo de probabilidad de victoria, un modelo de Power BI y un explorador web.

## 🎯 Problema de negocio

Los datos oficiales del béisbol son públicos pero difíciles de usar: están repartidos en varios endpoints, las estadísticas de los jugadores solo existen juego por juego dentro de unos 2,500 boxscores por temporada, y la API tiene particularidades: los juegos pospuestos aparecen dos veces, hay juegos que terminan antes de tiempo y los anotadores corrigen boxscores días después. Responder algo tan simple como *¿Juan Soto está más caliente en sus últimos 15 juegos que en toda la temporada?* obliga a descargar y modelar miles de documentos JSON anidados.

Requerimientos completos: [Documento de Requerimientos de Negocio](docs/es/01_Requerimientos_de_Negocio.md) · [Catálogo de KPIs](docs/es/02_Catalogo_de_KPIs.md)

## ❓ Qué responde

| Área | Preguntas | Objetos Gold |
|---|---|---|
| **Equipos** | Récord, diferencial de carreras, rendimiento en casa y de visita y en juegos de una carrera, rachas, últimos 10; **victorias esperadas pitagóricas contra las reales, la "suerte"**; trayectoria juego a juego | `team_season_summary`, `team_game_log` |
| **Enfrentamientos** | Récord entre dos equipos en la temporada y en toda la historia cargada, cada encuentro con marcador y lanzador ganador | `head_to_head`, `fact_game` |
| **Jugadores** | AVG/OBP/SLG/OPS, ISO, BABIP, K%, BB%; ERA, WHIP, K/9, **FIP**, aperturas de calidad; puesto en la liga entre los calificados | `player_season_batting`, `player_season_pitching` |
| **Forma** | OPS de los últimos 15 juegos y ERA de las últimas 5 apariciones contra el acumulado de la temporada | `batting_game_log`, `pitching_game_log` |
| **Jugadores por país** | Jugadores por país de nacimiento, con foco en los dominicanos; su parte de los jonrones y ponches de la liga; mejores bateadores y lanzadores por país; líneas de anoche | `country_season_summary`, `latest_game_day_lines`, `dominican_*` |
| **Probabilidad de victoria (ML)** | Quién tiene más probabilidad de ganar cada próximo juego y por qué: abridores, forma, casa o visita, bullpen, descanso y estadio; qué tan preciso y calibrado es el modelo fuera de muestra | `game_features`, `game_predictions`, `win_model_*` |
| **Calendario** | Calendario completo por temporada, mes, liga y equipo, con resultados, abridores probables y la elección del modelo; los rivales de cada equipo | `fact_game`, incluidos los juegos por jugar |
| **Liga y operación** | Juegos, carreras, jonrones, asistencia y duración por día; bitácora de ejecución y resultados de calidad | `league_daily_summary`, `metadata.*`, `quality.dq_results` |

## 🏗️ Arquitectura

<p align="center">
  <img src="docs/architecture/architecture_es.png" width="100%" alt="Arquitectura: endpoints de la MLB Stats API, ingesta automática, Lakehouse en Databricks con Bronze, Silver, Gold, modelo y calidad, y publicación en la plataforma web y Power BI"/>
</p>

English version: [architecture_en.png](docs/architecture/architecture_en.png). Fuentes editables: [español](docs/architecture/architecture_es.drawio) e [inglés](docs/architecture/architecture_en.drawio); se abren en [diagrams.net](https://app.diagrams.net).

<details>
<summary><b>Flujo de datos por tabla</b> (Mermaid)</summary>

```mermaid
flowchart LR
    API[MLB Stats API<br/>schedule · boxscore · people<br/>teams · venues · standings] -->|extracción<br/>reintentos · dedup SHA-256| RAW[/Volume<br/>bronze.mlb_api_raw/]
    RAW -->|Auto Loader| B[(Bronze<br/>mlb_api_responses)]
    B --> S1[(Dimensiones Silver<br/>team · venue · player<br/>posiciones oficiales)]
    B --> S2[(Hechos Silver<br/>game · team_game)]
    B --> S3[(Hechos Silver<br/>batting · pitching<br/>game details)]
    S1 & S2 & S3 --> G[(Gold<br/>equipos · jugadores · H2H<br/>países · esquema estrella)]
    G --> ML[Modelo de<br/>probabilidad de victoria]
    G --> Q{{14 controles de calidad<br/>con conciliación de posiciones}}
    Q --> EXP[Exportación JSON]
    EXP --> WEB[Plataforma web]
    G --> PBI[Power BI]
```

</details>

| Capa | Objetos | Cómo se escribe |
|---|---|---|
| Aterrizaje | Volume `bronze.mlb_api_raw`: un sobre JSON por solicitud (`<endpoint>/<aaaa>/<mm>/`) | Solo inserción; las respuestas idénticas a la última extracción (SHA-256) no se guardan |
| Bronze | `bronze.mlb_api_responses`: contenido crudo y linaje (archivo, tamaño, horas, id de lote) | **Auto Loader**, `trigger(availableNow=True)` |
| Silver | `dim_team`, `dim_venue`, `dim_player`, `official_standings`, `fact_game`, `fact_team_game`, `fact_batting_game`, `fact_pitching_game`, `game_details` | Lectura tipada con `from_json`, **MERGE incremental** desde un watermark |
| Gold | 11 tablas de KPIs, 3 vistas de dominicanos, vistas del esquema estrella, `dim_date` | Se recalculan desde Silver en cada ejecución |
| Metadatos y calidad | `pipeline_runs`, `extract_register`, `watermarks`, `dq_results` | Cada tarea registrada; cada control guardado |

Detalle: [Modelo de Datos y Arquitectura](docs/es/04_Modelo_de_Datos.md) · [Evaluación de Fuentes](docs/es/03_Evaluacion_de_Fuentes.md)

### Decisiones de ingeniería

- **Juegos pospuestos:** aparecen dos veces en el calendario con el mismo `gamePk`. Gana la entrada completada, y el `MERGE` de Silver tiene una protección (`NOT (target.is_completed AND NOT source.is_completed)`) para que un juego completado nunca se sobrescriba.
- **Jugadores del boxscore:** vienen en un mapa con llave `"ID<playerId>"`. Se leen con un esquema tipado `map<string, struct>` y `explode(map_values())`, así que miles de juegos se procesan en paralelo sin UDFs de Python.
- **Entradas lanzadas:** se guardan como outs exactos (`"6.1"` = 19 outs) para evitar errores decimales en ERA, WHIP y FIP.
- **Correcciones de anotación:** el modo diario vuelve a revisar los boxscores de los últimos 3 días; las respuestas sin cambios se descartan por hash y las que cambiaron pasan por `MERGE`.
- **La granularidad de jugador por juego incluye el equipo:** un jugador apareció una vez con los dos equipos en el mismo juego; ver Resultados.
- **Juegos "si es necesario":** los juegos 6 y 7 de una serie que terminó antes siguen como programados en la API; los juegos no completados con fecha pasada se excluyen del calendario y de los pronósticos.
- **Código compartido** (`src/shared/`): cliente de la API, bitácora, MERGE, watermarks y esquemas `from_json` se escriben una vez y los importan todos los notebooks.

## ✅ Resultados validados

Ejecución en producción en Databricks del 28 de diciembre de 2026, con las temporadas 2024 a 2026 completas, hasta el último juego de la Serie Mundial, el 28 de octubre de 2026:

| Control | Resultado |
|---|---|
| Juegos cargados | 7,418 juegos completados, todos con boxscore (DQ-001); 2 cancelados por lluvia quedan fuera de los KPIs |
| Líneas de jugador | 156,156 de bateo · 63,700 de pitcheo · 2,077 jugadores con estadísticas, todos con perfil |
| Suma de las carreras de los jugadores = carreras del equipo, por juego (DQ-009) | 14,836 / 14,836 juegos de equipo |
| Carreras permitidas por los lanzadores = carreras del rival (DQ-010) | 14,836 / 14,836 |
| **V, D, carreras anotadas y permitidas contra las posiciones oficiales de la MLB (DQ-013)** | **90 / 90 temporadas de equipo, coincidencia exacta** |
| Controles de calidad | 14 de 14 aprobados |
| Nueva ejecución incremental diaria | respuestas sin cambios descartadas por hash; sin duplicados |

**Un caso real que detectaron los controles.** La primera carga completa falló en DQ-005, una fila duplicada de jugador por juego. La causa: el 26 de agosto de 2024 **Danny Jansen jugó con los dos equipos en el mismo juego**, un juego suspendido entre Blue Jays y Red Sox que se reanudó después de su cambio a Boston, la única vez que esto ha pasado en la historia de la MLB. La llave de jugador por juego pasó a ser `(game_pk, player_id, team_id)` y las tablas se reconstruyeron con `full_refresh`.

## 🤖 Modelo de probabilidad de victoria

[`src/gold/05_Gold_Game_Features`](src/gold/05_Gold_Game_Features.ipynb) construye una fila por juego con variables **con corte en el tiempo**: joins *as-of* en los que solo cuentan los juegos jugados antes del primer lanzamiento. [`src/ml/01_Win_Probability_Model`](src/ml/01_Win_Probability_Model.ipynb) entrena con 2024–2025 y evalúa con toda la temporada 2026, que el modelo nunca vio. Hay una versión explicada en español, con cada etapa y cada línea comentada y el mismo código: [`src/ml/01_Win_Probability_Model_Documentado_ES`](src/ml/01_Win_Probability_Model_Documentado_ES.ipynb).

| Modelo (temporada de prueba 2026, 2,469 juegos) | Precisión | Log loss | Brier |
|---|---|---|---|
| Siempre el local | 52.9 % | 0.692 | 0.249 |
| El equipo de mejor récord | 54.1 % | 0.697 | 0.252 |
| **Regresión logística, seleccionado** | **56.1 %** | **0.682** | **0.244** |
| Gradient boosting | 53.5 % | 0.692 | 0.249 |

Calibración en la temporada de prueba: cuando el modelo le dio al favorito entre 60 y 65 %, el favorito ganó el 63.9 % de las veces; de 55 a 60 %, el 55.7 %; de 65 a 70 %, el 66.7 %. El gradient boosting llegó a 64 % de acierto con los datos de entrenamiento pero a solo 53.5 % en la temporada de prueba, es decir, se sobreajustó; por eso la selección por log loss en la prueba se quedó con el modelo más simple. Los próximos juegos se puntúan con los abridores probables que anuncia la MLB. Son probabilidades, no certezas: los mejores modelos públicos de MLB aciertan entre 55 y 60 % de los ganadores.

Ficha completa: [Modelo de Probabilidad de Victoria](docs/es/09_Modelo_Probabilidad_Victoria.md).

## ⚙️ Automatización

[`resources/jobs/mlb_performance_daily.job.json`](resources/jobs/mlb_performance_daily.job.json) es un Lakeflow Job de 13 tareas dependientes que corre a diario a las **06:07, hora de Santo Domingo**, cuando ya terminaron los juegos nocturnos de la costa oeste, con aviso por correo si falla:

```
extract_mlb_api → bronze_ingest ─┬→ silver_dimensions ─────────────────┐
                                 └→ silver_games → silver_boxscores ───┼→ gold_team_metrics ───────────────────────┐
                                                                       └→ gold_player_metrics → gold_dominican_players ┴→ gold_semantic_layer → gold_game_features → ml_win_probability → data_quality → web_platform_export
```

**Despliegue continuo y publicación**, con GitHub Actions en el repositorio del portafolio y los secretos `DATABRICKS_HOST` y `DATABRICKS_TOKEN`:

| Workflow | Cuándo | Qué hace |
|---|---|---|
| `deploy-mlb-databricks.yml` | todos los días a las 05:31, hora de Santo Domingo | Actualiza el Git folder del workspace a la última versión de `main` y los dos jobs desde este repositorio ([`scripts/databricks_deploy.py`](scripts/databricks_deploy.py)); nunca inicia una carga histórica |
| `refresh-mlb-platform.yml` | 07:41 · 09:41 · 11:41 · 14:41 · 18:41, hora de Santo Domingo | Descarga la exportación de Gold, la valida (frescura, completitud y ningún fallo crítico de calidad), reconstruye la plataforma web y la publica si cambió |

Los parámetros del job llegan a cada notebook como widgets: `mode` (`daily` o `backfill`), `seasons`, `start_date` y `end_date`, `lookback_days`, `refresh_people`, `full_refresh`.

## 📅 Estado y próximas fechas

| Qué | Detalle |
|---|---|
| **Estado** | ✅ En producción. Temporada 2026 cerrada y cargada completa |
| **Última ejecución en producción** | 28 de diciembre de 2026: 14 de 14 controles aprobados |
| **Temporada baja** | Del 5 de noviembre al 14 de marzo el job corre solo los lunes, para no pasar la cuota de uso de Databricks Free Edition |
| **15 de marzo de 2027** | El job vuelve a correr todos los días |
| **24 de marzo de 2027** | Primer juego de la temporada regular 2027; el calendario de 2,430 juegos ya está cargado y puntuado por el modelo |
| **Pendiente antes del 24 de marzo** | Fijar la temporada de prueba del modelo en 2026 hasta que 2027 tenga suficientes juegos ([detalle](docs/es/13_Hoja_de_Ruta.md#2-pendientes-con-fecha)) |

Operación diaria y qué hacer si algo falla: [Manual de Operaciones](docs/es/10_Manual_de_Operaciones.md).

## 🚀 Ejecútalo tú mismo

> ¿Primera vez con el proyecto? Sigue la **[Guía Paso a Paso](docs/es/12_Guia_Paso_a_Paso.md)**: prueba local → Databricks → carga histórica → automatización → web y Power BI.

**Opción A: Databricks Asset Bundle, recomendada.** [`databricks.yml`](databricks.yml) y [`resources/mlb_jobs.yml`](resources/mlb_jobs.yml) despliegan los notebooks y los dos jobs con un comando:

```bash
databricks auth login --host https://<tu-workspace>.cloud.databricks.com
databricks bundle deploy -t prod                         # sube src/ y crea los jobs de preparación y diario
databricks bundle run mlb_setup -t prod                  # una vez: catálogo, esquemas, Volumes y tablas de metadatos
databricks bundle run mlb_daily -t prod --params mode=backfill   # carga histórica 2024-2026, unos 10 min
```

Después, el job diario corre en su horario, 06:07 hora de Santo Domingo, con alertas por correo si falla o si una ejecución dura más de una hora.

**Opción B: desde el workspace, sin la CLI.** Crea un Git folder con este repositorio y ejecuta [`src/setup/02_Deploy_Jobs`](src/setup/02_Deploy_Jobs.ipynb): crea o actualiza los dos jobs con la sesión del propio notebook, ejecuta la preparación e inicia la carga histórica 2024–2026.

**Opción C: a mano desde la interfaz.**
1. **Workspace → Create → Git folder** con este repositorio.
2. Ejecuta una vez `src/setup/00_Create_Catalog_Schemas` y `src/setup/01_Create_Metadata_Tables`.
3. **Jobs & Pipelines → Create → Job → ⋮ → Edit as JSON**, pega `resources/jobs/mlb_performance_daily.job.json` y ajusta las rutas de los notebooks a tu Git folder.
4. **Run now with different parameters** → `mode = backfill`.

Revisa `quality.dq_results` y `metadata.pipeline_runs` después de cada ejecución. Opcional: ejecuta `python web/build.py mlb_web_data.json` con la exportación de `/Volumes/mlb_intelligence/gold/exports/` para la plataforma web, y conecta Power BI con la [guía de Power BI](powerbi/README.es.md).

### Pruébalo en local, sin Databricks

```bash
pip install pyspark==3.5.3 delta-spark==3.2.1 requests pandas pytest
pytest tests/                                          # pruebas unitarias de los helpers de extracción
python tests/local_run.py --start 2025-09-26 --end 2025-09-28   # todo el pipeline con 3 días
python tests/local_run.py --backfill 2025                      # una temporada completa
```

`tests/local_run.py` ejecuta los notebooks sin cambios sobre Spark y Delta locales; solo reemplaza `dbutils`, `display` y los nombres de Unity Catalog.

## 📊 Dashboard

- **Power BI:** modelo, relaciones, 7 páginas de reporte y medidas DAX en [`powerbi/`](powerbi/README.es.md).
- **Plataforma web:** [`web/`](web/README.es.md) construye un explorador de una sola página desde la exportación de Gold, en español e inglés, con 9 páginas: liga, equipos con logos, perfiles de jugadores con foto, equipo actual y estadísticas completas de la temporada, enfrentamientos, líderes, jugadores por país de cualquier nacionalidad, pronósticos, calendario y calidad de datos. Si un sitio bloquea las imágenes externas, la página muestra la abreviatura del equipo o las iniciales del jugador.

## 📚 Documentación

Toda la documentación está en español en [`docs/es/`](docs/es/README.md) y en inglés en [`docs/`](docs/README.md).

| | Documentos |
|---|---|
| 🎯 **Negocio** | [01 · Requerimientos (BRD 2.1)](docs/es/01_Requerimientos_de_Negocio.md) · [02 · Catálogo de KPIs](docs/es/02_Catalogo_de_KPIs.md) · [11 · Historia del Proyecto](docs/es/11_Historia_del_Proyecto.md) |
| 🗃️ **Datos** | [03 · Evaluación de Fuentes](docs/es/03_Evaluacion_de_Fuentes.md) · [04 · Modelo de Datos](docs/es/04_Modelo_de_Datos.md) · [05 · Diccionario de Datos](docs/es/05_Diccionario_de_Datos.md) |
| 🛠️ **Ingeniería** | [06 · Pipeline y Notebooks](docs/es/06_Pipeline_y_Notebooks.md) · [07 · Decisiones de Arquitectura](docs/es/07_Decisiones_de_Arquitectura.md) · [10 · Manual de Operaciones](docs/es/10_Manual_de_Operaciones.md) |
| ✅ **Calidad y ML** | [08 · Calidad y Validación](docs/es/08_Calidad_y_Validacion.md) · [09 · Modelo de Probabilidad de Victoria](docs/es/09_Modelo_Probabilidad_Victoria.md) |
| 🚀 **Práctica** | [12 · Guía Paso a Paso](docs/es/12_Guia_Paso_a_Paso.md) · [13 · Hoja de Ruta y Mejoras](docs/es/13_Hoja_de_Ruta.md) · [Diagramas de arquitectura](docs/architecture/) |

## 🧭 Hoja de ruta

Próximas versiones, ordenadas por valor y esfuerzo ([hoja de ruta completa](docs/es/13_Hoja_de_Ruta.md)):

| Versión | Enfoque |
|---|---|
| **v2.4 · Eficiencia** | Gold incremental, reentrenamiento semanal del modelo, pruebas de CI en los pull requests, alertas de cambios en el esquema de la API |
| **v2.5 · Experiencia** | Exportación web más liviana cargada por página, página de salud del pipeline, revisión de accesibilidad, resumen diario de resultados |
| **v3.0 · Conocimiento** | Estado de plantillas y transacciones, modelo de victoria con alineaciones y bullpen, proyecciones de jugadores, monitoreo de la calibración |

## 🗂️ Estructura del repositorio

```
├── src/
│   ├── shared/        config.py · mlb_api.py · pipeline.py · schemas.py
│   ├── setup/         00_Create_Catalog_Schemas · 01_Create_Metadata_Tables · 02_Deploy_Jobs
│   ├── bronze/        01_MLB_API_Extract · 02_MLB_API_Bronze
│   ├── silver/        01_Silver_Dimensions · 02_Silver_Games · 03_Silver_Boxscores
│   ├── gold/          01_Team_Metrics · 02_Player_Metrics · 03_Dominican_Players · 04_Semantic_Layer · 05_Game_Features
│   ├── ml/            01_Win_Probability_Model · 01_Win_Probability_Model_Documentado_ES (explicado en español)
│   ├── quality/       01_Data_Quality_Checks
│   └── exports/       01_Web_Platform_Export
├── databricks.yml     Asset Bundle: despliega notebooks y jobs
├── resources/         mlb_jobs.yml (jobs del bundle) · jobs/mlb_performance_daily.job.json (para importar en la interfaz)
├── docs/              13 documentos en inglés · es/ los mismos en español · architecture/ (draw.io y PNG, ES/EN)
├── powerbi/           guía de construcción (ES/EN) · measures.dax · tema
├── web/               template.html · build.py · README (ES/EN)
├── scripts/           databricks_deploy.py (CI: actualizar el Git folder y los jobs) · generate_architecture_diagram.py
├── tests/             local_run.py · test_mlb_api.py
└── legacy/v1/         pipeline original de resumen diario
```

## ⚖️ Fuente de datos y licencia

Datos de la [MLB Stats API](https://statsapi.mlb.com), © MLB Advanced Media, L.P. El logo de la MLB en el diagrama de arquitectura es © MLB y solo identifica la fuente de datos. Uso en un proyecto de portafolio no comercial; sin afiliación ni respaldo de la MLB.

---

**Stanly Fernández** · [LinkedIn](https://www.linkedin.com/in/stanly-fernandez-data/) · [Portafolio](https://stanly06.github.io/) · [GitHub](https://github.com/Stanly06)
