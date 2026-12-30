# Guía Paso a Paso

## MLB Performance Intelligence Platform: de cero a una plataforma en vivo

Esta guía reconstruye todo el proyecto en el orden en que se ejecuta: probarlo en tu computadora, desplegarlo en Databricks, cargar la historia, automatizarlo y luego publicar la plataforma web y el reporte de Power BI. Cada paso dice **qué hacer**, **por qué** y **cómo comprobar que funcionó**.

<p align="center">
  <img src="../architecture/architecture_es.png" width="900" alt="Arquitectura: MLB Stats API, ingesta, Lakehouse en Databricks, plataforma web y Power BI"/>
</p>

| Fase | Pasos | Tiempo |
|---|---|---|
| A · Local | 1 a 3 | 20 min |
| B · Databricks | 4 a 8 | 30 min más 10 min de carga histórica |
| C · Publicación | 9 a 11 | 30 min |
| D · Operación y ampliación | 12 a 14 | según se necesite |

---

## Fase A · Ejecútalo primero en local

### Paso 1 · Descarga el código y las herramientas

```bash
git clone https://github.com/Stanly06/MLB-Daily-Games-ETL-Pipeline.git
cd MLB-Daily-Games-ETL-Pipeline
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install pyspark==3.5.3 delta-spark==3.2.1 requests pandas pytest scikit-learn
```

También necesitas **Java 11 o 17** para Spark local (`java -version`).

**Por qué:** probar en local es gratis y rápido; Databricks Free Edition tiene una cuota de uso diaria.

### Paso 2 · Mira la fuente

Abre estas URLs en el navegador. Son los seis endpoints que usa el pipeline, públicos y sin clave:

| Endpoint | Ejemplo |
|---|---|
| Calendario | `https://statsapi.mlb.com/api/v1/schedule?sportId=1&date=2025-09-28` |
| Boxscore | `https://statsapi.mlb.com/api/v1/game/{gamePk}/boxscore`, con un `gamePk` tomado del calendario |
| Jugador | `https://statsapi.mlb.com/api/v1/people/665742` |
| Equipos | `https://statsapi.mlb.com/api/v1/teams?sportId=1&season=2025` |
| Estadios | `https://statsapi.mlb.com/api/v1/venues?sportId=1` |
| Posiciones | `https://statsapi.mlb.com/api/v1/standings?leagueId=103,104&season=2025` |

**Por qué:** cada decisión de modelado parte de cómo se ve de verdad el JSON: juegos pospuestos que aparecen dos veces, jugadores con llave `"ID<playerId>"`, entradas lanzadas como `"6.1"`. Los hallazgos están en la [03 · Evaluación de Fuentes](03_Evaluacion_de_Fuentes.md).

### Paso 3 · Prueba y ejecuta todo el pipeline en tu máquina

```bash
pytest tests/                                                    # 8 pruebas unitarias de los helpers de la API
python tests/local_run.py --start 2025-09-26 --end 2025-09-28    # todo el pipeline con 3 días, unos 3 min
python tests/local_run.py --backfill 2025                        # opcional: una temporada completa
```

`tests/local_run.py` ejecuta **los mismos notebooks** que corren en Databricks, sobre Spark y Delta locales. Solo reemplaza `dbutils`, `display` y los nombres de Unity Catalog.

**Comprobación:** la ejecución termina con el resumen de calidad de datos y sin fallos `CRITICAL`.

---

## Fase B · Despliega en Databricks

### Paso 4 · Crea el workspace

1. Regístrate en **Databricks Free Edition**: serverless y sin tarjeta de crédito.
2. **Workspace → Create → Git folder** y pega la URL del repositorio.

**Por qué un Git folder:** el job ejecuta los notebooks desde esa carpeta, así que el código en Databricks siempre es el código de GitHub.

### Paso 5 · Crea el catálogo, los esquemas y las tablas de metadatos

Ejecuta una vez, en orden:

| Notebook | Crea |
|---|---|
| `src/setup/00_Create_Catalog_Schemas` | Catálogo `mlb_intelligence`; esquemas `bronze`, `silver`, `gold`, `metadata`, `quality`; Volumes para archivos crudos, checkpoints y exportaciones |
| `src/setup/01_Create_Metadata_Tables` | `metadata.pipeline_runs`, `extract_register`, `watermarks`; `quality.dq_results` |

**Comprobación:** el explorador **Catalog** muestra `mlb_intelligence` con los cinco esquemas.

### Paso 6 · Crea los jobs

Elige una opción:

| Opción | Cómo |
|---|---|
| **Notebook, la más fácil** | Ejecuta `src/setup/02_Deploy_Jobs`. Crea o actualiza el job de preparación y el job diario con tu propia sesión, y puede iniciar la carga histórica |
| **Asset Bundle, con la CLI** | `databricks bundle deploy -t prod`, que usa `databricks.yml` y `resources/mlb_jobs.yml` |
| **Interfaz** | **Jobs & Pipelines → Create → Job → ⋮ → Edit as JSON**, pega `resources/jobs/mlb_performance_daily.job.json` y ajusta las rutas de los notebooks |

**Comprobación:** **Jobs & Pipelines** muestra `mlb_performance_intelligence_daily` con 13 tareas.

### Paso 7 · Carga la historia

Job → **Run now with different parameters**:

| Parámetro | Valor |
|---|---|
| `mode` | `backfill` |
| `seasons` | `2024,2025,2026` |

Son unos 7,400 juegos y 7,400 boxscores, en unos 10 minutos. Las respuestas ya guardadas se omiten por su SHA-256, así que una segunda carga histórica casi no cuesta nada.

### Paso 8 · Verifica los números

```sql
-- todas las tareas de la última ejecución
SELECT task, status, records_processed, duration_seconds, message
FROM mlb_intelligence.metadata.pipeline_runs
ORDER BY started_at DESC LIMIT 20;

-- calidad de datos: todos los controles CRITICAL deben pasar
SELECT check_id, check_name, severity, status, failed_rows, details
FROM mlb_intelligence.quality.dq_results
WHERE checked_at = (SELECT max(checked_at) FROM mlb_intelligence.quality.dq_results);
```

**Comprobación:** DQ-013 muestra **90 / 90** temporadas de equipo iguales a las posiciones oficiales de la MLB en victorias, derrotas, carreras anotadas y permitidas. Los 14 controles se explican en [08 · Calidad y Validación](08_Calidad_y_Validacion.md).

---

## Fase C · Publica

### Paso 9 · Automatiza la ejecución diaria

El job diario está programado a las **06:07, hora de Santo Domingo**, cuando ya terminaron los juegos nocturnos de la costa oeste, con alertas por correo si falla o si dura más de una hora. En temporada baja, del 5 de noviembre al 14 de marzo, el script de despliegue lo cambia a **solo los lunes** para no pasar la cuota de Free Edition.

### Paso 10 · Construye la plataforma web

```bash
# la última tarea del job escribe /Volumes/mlb_intelligence/gold/exports/mlb_web_data.json
python web/build.py mlb_web_data.json        # -> web/dist/index.html, autocontenido
```

Abre `web/dist/index.html`: liga, equipos, jugadores, enfrentamientos, líderes, países, pronósticos, calendario y calidad, en español e inglés.

**Publicación continua**, con GitHub Actions en el repositorio del portafolio:

| Workflow | Horario, Santo Domingo | Tarea |
|---|---|---|
| `deploy-mlb-databricks.yml` | 05:31 | Actualiza el Git folder a `main` y los dos jobs ([`scripts/databricks_deploy.py`](../../scripts/databricks_deploy.py)) |
| `refresh-mlb-platform.yml` | 07:41 · 09:41 · 11:41 · 14:41 · 18:41 | Descarga la exportación, la valida (reciente, completa y sin fallos críticos de calidad) y reconstruye y publica solo si cambió |

Los secretos `DATABRICKS_HOST` y `DATABRICKS_TOKEN` viven en la configuración del repositorio, nunca en el código.

### Paso 11 · Conecta Power BI

Sigue la [guía de Power BI](../../powerbi/README.es.md): datos de conexión del SQL warehouse → **Get data → Azure Databricks** → **Import** → carga el esquema estrella de Gold → pega las medidas de [`measures.dax`](../../powerbi/measures.dax) → aplica el tema.

---

## Fase D · Opera y amplía

### Paso 12 · Operación diaria

No hay nada que hacer cuando todo está en verde. El [Manual de Operaciones](10_Manual_de_Operaciones.md) explica qué hacer cuando falla una tarea, cuando Databricks responde `RESOURCE_EXHAUSTED` o cuando vence un secreto de GitHub.

### Paso 13 · Agrega un KPI nuevo

1. Agrega la definición al [Catálogo de KPIs](02_Catalogo_de_KPIs.md): pregunta de negocio, fórmula y granularidad.
2. Calcúlalo en el notebook Gold que corresponda (`src/gold/0X_*`), leyendo solo de Silver.
3. Agrega un control de calidad si el número se puede conciliar (`src/quality/01_Data_Quality_Checks`).
4. Documenta la columna en el [Diccionario de Datos](05_Diccionario_de_Datos.md).
5. Ejecuta `tests/local_run.py` con algunos días y luego sube los cambios. El despliegue de las 05:31 los toma.
6. Si la plataforma web debe mostrarlo, agrégalo a `src/exports/01_Web_Platform_Export` y a `web/template.html`.

### Paso 14 · Agrega una temporada o recarga datos

| Necesidad | Parámetros |
|---|---|
| Historia de una temporada nueva | `mode=backfill`, `seasons=<año>` |
| Reconstruir Silver y Gold desde Bronze después de un cambio de esquema | `mode=backfill`, `full_refresh=true` |
| Solo un rango de fechas | `start_date`, `end_date` |

---

Siguiente: [13 · Hoja de Ruta y Mejoras](13_Hoja_de_Ruta.md).
