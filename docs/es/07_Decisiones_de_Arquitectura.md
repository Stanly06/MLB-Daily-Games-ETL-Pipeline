# Registro de Decisiones de Arquitectura

## MLB Performance Intelligence Platform

Cada registro indica la decisión, por qué se tomó y qué cuesta. Explican elecciones que, sin ellos, un revisor tendría que deducir leyendo el código.

---

### ADR-001. Organización en Unity Catalog: un catálogo y un esquema por capa

**Decisión:** catálogo `mlb_intelligence` con los esquemas `bronze`, `silver`, `gold`, `metadata` y `quality`; los archivos crudos y las exportaciones van en Volumes gobernados.
**Por qué:** aísla el proyecto, deja ver las capas Medallion en Catalog Explorer y permite dar permisos por capa. **Costo:** ninguno en Free Edition.

### ADR-002. Guardar cada respuesta de la API como archivo antes de leerla

**Decisión:** el extractor escribe cada respuesta como un sobre JSON con URL, parámetros, estado HTTP, hora y SHA-256 del contenido en el Volume `bronze.mlb_api_raw`; Auto Loader ingiere los archivos.
**Por qué:** el dato crudo se conserva siempre y se puede reprocesar sin volver a llamar a la API; el hash evita guardar dos veces un contenido idéntico; Auto Loader garantiza que cada archivo se lee una sola vez.
**Costo:** un paso más, de archivo a tabla.

### ADR-003. Guardar el contenido como texto en Bronze y leerlo en Silver con esquemas tipados

**Decisión:** `bronze.mlb_api_responses.payload` es texto; Silver lo lee con `from_json` y los esquemas de `src/shared/schemas.py`.
**Por qué:** un campo nuevo o cambiado en la API nunca rompe la ingesta; solo se declaran los campos que usa la plataforma.

### ADR-004. Procesamiento incremental con watermarks y MERGE idempotente

**Decisión:** Silver lee solo las filas de Bronze ingeridas después de su watermark (`metadata.watermarks`) y hace upserts con `MERGE` sobre las llaves naturales; las columnas nuevas de la fuente se agregan solas con evolución aditiva del esquema.
**Por qué:** la ejecución diaria procesa unos pocos juegos en vez de tres temporadas, y volver a ejecutar cualquier día nunca duplica datos. **Costo:** se mantiene el widget `full_refresh` para reconstruir desde Bronze.

### ADR-005. MERGE protegido para los juegos

**Decisión:** se omite la actualización de `silver.fact_game` cuando el juego guardado está completado y la fila que llega no lo está.
**Por qué:** la API puede devolver una entrada de pospuesto para un `game_pk` que después se completó en su fecha de reposición; sin esta protección se podría sobrescribir un marcador final.

### ADR-006. Gold se recalcula, no se combina

**Decisión:** las tablas Gold se reconstruyen desde Silver en cada ejecución con `replace_table`.
**Por qué:** son pequeñas, de miles de filas; recalcular mantiene cada KPI consistente con Silver y hace que un cambio de fórmula se aplique a toda la historia de una vez.

### ADR-007. Estadísticas de equipo desde la granularidad de juego

**Decisión:** los totales de bateo y pitcheo de los equipos se agregan desde `fact_batting_game` y `fact_pitching_game`, nunca desde las tablas de temporada por jugador.
**Por qué:** una fila de temporada por jugador asigna toda la temporada de un jugador cambiado a su último equipo; sumarla por equipo atribuiría mal entre 67 y 76 jugadores por temporada. En la granularidad de juego, cada línea lleva el equipo con el que jugó ese día. Resultado: el bateo por equipo es igual a las estadísticas oficiales de la MLB en las 90 temporadas de equipo.

### ADR-008. Tasas desde componentes sumados

**Decisión:** AVG, OBP, SLG, OPS, ERA, WHIP, K/9 y demás tasas de liga y de equipo se calculan con numeradores y denominadores sumados; las entradas se guardan como outs.
**Por qué:** un promedio de tasas pesa igual a un jugador con 10 PA que a uno con 600; los outs evitan la trampa decimal de `6.1 = 6⅓`.

### ADR-009. SQL seguro en modo ANSI

**Decisión:** las conversiones del texto de la API pasan por `pipeline.num()`, que devuelve NULL si el valor no es numérico; el acceso a arreglos usa `get()` y las divisiones usan `NULLIF`.
**Por qué:** Databricks serverless ejecuta SQL en modo ANSI, donde un solo valor malo hace fallar toda la consulta. Las pruebas locales corren con ANSI activado para detectarlo antes de desplegar.

### ADR-010. Variables con corte en el tiempo para el modelo

**Decisión:** cada variable previa al juego sale de juegos jugados antes de ese juego, con joins *as-of*; el factor del estadio usa solo temporadas anteriores, y la evaluación divide los datos por tiempo.
**Por qué:** evita la fuga de datos, así la precisión reportada es la que el modelo habría logrado en vivo.

### ADR-011. Plataforma web estática alimentada por una exportación

**Decisión:** el job exporta un JSON compacto a un Volume; GitHub Actions lo descarga, lo valida y publica una sola página HTML en GitHub Pages.
**Por qué:** el sitio público nunca se conecta a Databricks, así que no hay credenciales en el navegador; el hosting no cuesta nada y sigue en línea aunque el workspace esté detenido. **Costo:** los datos son tan recientes como la última ejecución.

### ADR-012. Código en Git y despliegue con CI

**Decisión:** los notebooks viven en un Git folder de Databricks; un workflow de GitHub Actions lo actualiza a `main` y vuelve a cargar las definiciones de los jobs desde el repositorio cada día.
**Por qué:** el repositorio es la única fuente de verdad y el gráfico del job se versiona como código.
